# -*- coding: utf-8 -*-
"""Собирает data/data.json для сайта из Excel-файлов НеПокера.

Запуск (из папки site):   python build_data.py
Источники:
  2026/<турнир>/*.xlsx            - таблицы турниров (лист 'Главная')
  Данные/Рейтинг ЦИФЕРБЛАТ.xlsx   - очки рейтинга по событиям (из очков восстанавливаются места)
  Данные/Непокер в Циферблате.xlsx - лист 'Итоги' (призёры, чтобы привязать столбцы рейтинга)

Новый турнир: добавить запись в TOURNAMENTS и запустить скрипт ещё раз.
Места восстанавливаются по формуле рейтинга: очки = sqrt(N*K)/sqrt(место), т.е. место = (макс.очки / очки)^2.
"""
from live_tournaments import merge_completed
from tournament_db import load_archive
from history_db import save_history
from rating_audit import annotate_workbook_events, build_rating_audit
import openpyxl, glob, json, os, re, sys, statistics as st
st_mean = st.mean
from openpyxl.utils import column_index_from_string as ci

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
RATING = os.path.join(ROOT, 'Данные', 'Рейтинг ЦИФЕРБЛАТ.xlsx')
HIST = os.path.join(ROOT, 'Данные', 'Непокер в Циферблате.xlsx')

# final_col  - столбец с итогом отборочных (без базового бонуса)
# base       - базовый бонус финалиста
# trophy     - множители 'охотничьих трофеев' по числу посещённых дней; price_col - столбец с ценой головы
TOURNAMENTS = [
    dict(id='Q2', folder='Январь 2026 Q2', title='Миссис Дейзи Дак Q-2', short='Q-2', final_col='O', base=3000, ref='Миссис Дейзи Дак Q2'),
    dict(id='K2', folder='Январь-февраль 2026 К2', title='Мистер Дональд Дак К-2', short='К-2', final_col='AF', base=3000, ref='Дональд Дак К2',
         flag='Нестандартные правила: кредит и «сделка с дьяволом» — стек сравним с другими только приблизительно', nonstandard=True),
    dict(id='A2', folder='Апрель А2', title='Сезон охоты А-2', short='А-2', final_col='W', base=3000, ref='Сезон Охоты А2',
         trophy={1: .5, 2: 1, 3: 1.5, 4: 2}, price_col='Y'),
    dict(id='34', folder='Апрель-Май 2026 34', title='Вэлью Бет 3/4', short='3-4', final_col='AE', base=3000, ref='Вэлью Бет 3/4',
         flag='Отдельная валюта: финальные фишки выдаются за место в каждом дне', nonstandard=True),
    dict(id='35', folder='Июнь-июль 2026 35', title='Билли Джонсон 3-5', short='3-5', final_col='I', base=3000, ref='Билли Джонсон 3-5',
         flag='Только 2 отборочных дня, в таблице нет стартового стека дня', nonstandard=True),
    dict(id='36', folder='Июль-август 2026 36', title='Джимми Саммерфилд 3-6', short='3-6', final_col=None, base=3000, ref='Джимми Саммерфилд 3-6', date='02.08.2026',
         flag='В таблице нет данных (файл — копия 6-7): есть только места из рейтинга', use_table=False),
    dict(id='67', folder='Август 2026 67', title='Six Seven 6-7', short='6-7', final_col=None, rules='top8', base=2000, ref='Six Seven 6-7', date='22.08.2026',
         flag='Особая квалификация: в финал проходят топ-8 каждого дня. Стек посчитан по правилам (лучший день + 2000 за каждый день участия + 2000 за финал; остальные игроки — 2000). «25-й финалист» не определялся', nonstandard=True),
    dict(id='37', folder='Август-Сентябрь 2026 3-7', title='Джо Хашем 3-7', short='3-7', final_col='AE', base=3800, ref='Джо Хашем 3-7'),
    dict(id='38', folder='Сентябрь-Октябрь 2026 38', title='Джонатан Томайо 3-8', short='3-8', final_col='U', base=3800, ref='Джонатан Томайо 3-8',
         trophy={1: 1, 2: 1.5, 3: 2}, price_col='W',
         note='Цены голов в Excel и на сайте турнира расходятся: Богдан А 6125 (Excel) / 6725 (сайт), Артём SUB 1765 / 2365. Взяты данные Excel.'),
]
# если одного человека в разных файлах пишут по-разному: 'как в Excel' -> 'как в рейтинге'
# False: в базу попадают все игроки 2025 года; True: только те, кто есть в финалах 2026
ONLY_2026_PLAYERS_FOR_2025 = False
ALIASES = {'Egrinderolls': 'Егор АА 11', 'Влад Сам': 'Coach krotovski',
           'Матвей МС': 'Матвей Пригожий', 'Саша Немощь': 'Немощь',
           'Андрей М': 'муся',
           'Саша Воргун': 'Саша Ворчун'}  # имя исправлено источником в той же строке дня 3-9

FIELDS = {'участие': 'part', 'старт': 'start', 'добор': 'add', 'цена': 'price', 'выход': 'exit', 'итог': 'itog',
          'выигрыш': 'win', 'кредит': 'credit', 'сделка': 'deal', 'фишки для финала': 'finchips',
          'дилерство': 'dealer', 'участие фф': 'ff'}
SKIP_NAMES = {'количество', 'пропустили', 'новые', 'на один раз', 'имя', 'итого', 'всего'}


def num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def load_rating():
    ws = openpyxl.load_workbook(RATING, data_only=True)['Рейтинг Игроков']
    events = {}
    e = 1
    while True:
        col = e + 2
        h = ws.cell(1, col).value
        if h is None or not str(h).isdigit(): break
        pts = {ws.cell(r, 2).value: ws.cell(r, col).value for r in range(2, ws.max_row + 1)
               if ws.cell(r, 2).value and isinstance(ws.cell(r, col).value, (int, float))}
        if pts:
            mx = max(pts.values())
            events[e] = {n: dict(pts=p, place=round(mx * mx / (p * p))) for n, p in pts.items()}
        e += 1
    return events


def load_labels():
    ws = openpyxl.load_workbook(HIST, data_only=True)['Итоги']
    res = {}
    for c in range(9, ws.max_column + 1):
        nm = ws.cell(2, c).value
        if not nm: continue
        pod = {}
        for r in range(3, ws.max_row + 1):
            v = ws.cell(r, c).value
            if isinstance(v, str) and v.strip() != '+':
                pod.setdefault(v.strip().upper(), []).append(ws.cell(r, 2).value)
        res[str(nm).strip()] = pod
    return res


def podium_for(labels, ref):
    r = ref.lower()
    for k, v in labels.items():
        if r in k.lower() or k.lower() in r:
            return v
    return {}


def parse_days(ws):
    starts = [(c.column, str(c.value)) for c in ws[4] if c.value and str(c.value).startswith(('День', 'Финал'))]
    days, final_date = [], None
    for i, (col, label) in enumerate(starts):
        if label.startswith('Финал'):
            final_date = label.replace('Финал', '').strip(); continue
        end = starts[i + 1][0] if i + 1 < len(starts) else ws.max_column + 1
        hdr = {}
        for c in range(col, end):
            h = ws.cell(5, c).value
            if h and str(h).strip().lower() in FIELDS:
                hdr.setdefault(FIELDS[str(h).strip().lower()], c)
        m = re.match(r'День\s+(\d+)\s+([\d.]+)', label)
        days.append(dict(n=int(m.group(1)), date=m.group(2).rstrip('.'), cols=hdr))
    return days, final_date


def parse_players(ws, cfg, days, finalists):
    fin_col = ci(cfg['final_col']) if cfg['final_col'] else None
    price_col = ci(cfg['price_col']) if cfg.get('price_col') else None
    out = {}
    for r in range(6, ws.max_row + 1):
        name = ws.cell(r, 2).value
        if not name: continue
        name = str(name).strip()
        if name.lower() in SKIP_NAMES: continue
        name = ALIASES.get(name, name)
        if not (isinstance(ws.cell(r, 1).value, (int, float)) or name in finalists): continue
        if name in out: continue
        rec = dict(days=[], visited=0)
        for d in days:
            g = lambda k: num(ws.cell(r, d['cols'][k]).value) if k in d['cols'] else None
            part, st_, add, ex = g('part'), g('start'), g('add'), g('exit')
            played = bool(part) or bool(st_)
            rec['visited'] += played
            rec['days'].append(dict(n=d['n'], played=played, addon=(bool(add) if add is not None else None) if played else None,
                                    exit=ex if played else None, itog=g('itog') if played else None, price=g('price') if played else None))
        rec['raw'] = num(ws.cell(r, fin_col).value) if fin_col else None
        rec['price'] = num(ws.cell(r, price_col).value) if price_col else None
        out[name] = rec
    return out



def parse_hunt(ws, players, finalists):
    """Таблица нокаутов справа от основной (есть у А-2 и 3-8): имена, суммы выбитых голов, количество."""
    hdr = 6
    cs = next((c for c in range(1, ws.max_column + 1) if ws.cell(hdr, c).value == 'Сумма'), None)
    if not cs: return None
    nc = max((c for c in range(1, cs) if ws.cell(hdr, c).value == 'Имя'), default=None)
    if not nc or nc < 10: return None
    hunters = []
    for r in range(hdr + 1, ws.max_row + 1):
        nm = ws.cell(r, nc).value
        if not nm: break
        nm = ALIASES.get(str(nm).strip(), str(nm).strip())
        kos = [v for v in (num(ws.cell(r, c).value) for c in range(nc + 1, cs)) if v]
        if not kos: continue
        hunters.append(dict(name=nm, kos=kos, count=len(kos), sum=sum(kos), avg=round(sum(kos) / len(kos)), best=max(kos), finalist=nm in finalists))
    hunters.sort(key=lambda h: (-h['count'], -h['sum']))
    busts_col = next((c.column for c in ws[5] if c.value and str(c.value).strip().lower().startswith('выбыван')), None)
    busts = []
    if busts_col:
        for nm, p in players.items():
            pass
    bounty = []
    for nm, p in players.items():
        vals = [d['price'] for d in p['days'] if d.get('price')] + ([p['price']] if p.get('price') else [])
        if vals: bounty.append(dict(name=nm, price=max(vals), finalist=nm in finalists))
    bounty.sort(key=lambda x: -x['price'])
    return dict(hunters=hunters, bounty=bounty[:10], total_ko=sum(h['count'] for h in hunters), total_sum=sum(h['sum'] for h in hunters), busts_col=busts_col)


def top8_stacks(players, nd, base):
    """Правила 6-7: в финал проходят топ-8 каждого дня (дубли заменяются следующим), стек = лучший день +
    2000 за каждый день участия + 2000 за финал; остальные начинают с base."""
    q = {}
    for d in range(nd):
        ranked = sorted([((p['days'][d]['itog'] or 0), n) for n, p in players.items() if p['days'][d]['played']], key=lambda x: -x[0])
        picked = 0
        for rank, (v, n) in enumerate(ranked):
            if picked >= 8: break
            if n in q:
                if rank < 8: q[n] = max(q[n], v)
                continue
            q[n] = v; picked += 1
    return {n: v + 2000 * players[n]['visited'] + 2000 for n, v in q.items()}


def rank_desc(values):
    """спортивный ранг: 1 = максимум; одинаковые значения делят место"""
    srt = sorted(values, reverse=True)
    return [srt.index(v) + 1 for v in values]


def spearman(a, b):
    n = len(a)
    if n < 4: return None
    ra, rb = rank_desc([-x for x in a]), rank_desc([-x for x in b])
    ma, mb = sum(ra) / n, sum(rb) / n
    den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** .5
    return None if den == 0 else sum((x - ma) * (y - mb) for x, y in zip(ra, rb)) / den


# ---------- финалы 2025 года: восстановлены вручную по картинкам таблиц из чата клуба ----------
F25META = {
    'JJ': ('JJ25', 'JJ', 2100), 'DnD': ('DD25', 'D&D', 2100), 'KK': ('KK25', 'КК', 2100), 'AA': ('AA25', 'АА', 3100),
    'TuzVesny': ('TV25', 'Туз Весны 25', None), 'LR': ('LR25', '2-3', 2000), 'Avto': ('AV25', '4-2', 2000),
    'FilAivi': ('FA25', '5-2', 2000), 'Dv26': ('D625', '2-6', 2000), 'Beer': ('BR25', '2-7', 2600),
    'Mario': ('MR25', '2-8', 2100), 'Banany': ('BN25', '2-9', 2000), 'Doyl': ('DB25', '10-2', 2000),
    'J2': ('J225', 'J-2', 2000), 'Sat2025': ('ST25', 'Сателлит', None), 'FF2025': ('FF25', 'ФФ-2025', None), 'TuzOseni': ('TO26', 'Туз Осени', None),
    'TuzVesny26': ('TV26', 'Туз Весны 26', None), 'TuzLeta26': ('TL26', 'Туз Лета', None),
}
ALIAS25 = {'Богдан Анц': 'Богдан А', 'Богдан Анциферов': 'Богдан А', 'Саша Тяж': 'Саша Тяжелов', 'Асхат': 'grooveman',
           'Асхат Суханбердин': 'grooveman', 'Руфат Макиато': 'Руф', 'Владибир': 'Владимир Vladeebeer',
           'Владимир Vladecbeer': 'Владимир Vladeebeer', 'Jane': 'Jane 007', 'Jane2007': 'Jane 007'}


def build_2025(notes, keep=None):
    out = []
    for f in sorted(glob.glob(os.path.join(HERE, 'finals2025', '*.txt'))):
        key = os.path.splitext(os.path.basename(f))[0]
        if key not in F25META: continue
        tid, short, base = F25META[key]
        meta, sec, stacks, places = {}, None, [], []
        for line in open(f, encoding='utf-8').read().splitlines():
            if line == '[stacks]': sec = 's'; continue
            if line == '[places]': sec = 'p'; continue
            if sec is None and '=' in line:
                k, v = line.split('=', 1); meta[k] = v
            elif sec == 's' and line.strip():
                nm, val = line.rsplit(' ', 1); stacks.append((nm.strip(), int(val)))
            elif sec == 'p' and line.strip():
                places.append(line.strip())
        norm = lambda n: ALIAS25.get(n, ALIASES.get(n, n))
        st = {}
        for nm, v in stacks: st.setdefault(norm(nm), v)
        pl_raw = [norm(n) for n in places]
        pl, seen = [], set()
        for n in pl_raw:                      # один человек под разными написаниями -> оставляем лучшее место
            if n in seen:
                notes.append(f"{meta.get('title', key)}: «{n}» указан в списке дважды — оставлено лучшее место.")
                continue
            seen.add(n); pl.append(n)
        has = bool(st)
        if has:
            # В списке итогов за игроками финала идут все остальные из общей таблицы, отсортированные по стеку
            # (они финал не играли). Хвост = максимальный суффикс с невозрастающими стеками из таблицы.
            vals = [st.get(n) for n in pl]
            k = len(vals) - 1
            while k > 0 and vals[k - 1] is not None and vals[k] is not None and vals[k - 1] >= vals[k]: k -= 1
            nplay = max(k, 1)
            skipped = pl[nplay:]
            newc = [n for n in pl[:nplay] if n not in st]
            if skipped: notes.append(f"{meta['title']}: в финале сыграли {nplay} игроков; ещё {len(skipped)} из общей таблицы стоят в конце списка результатов без игры и исключены.")
            if newc: notes.append(f"{meta['title']}: {len(newc)} игроков пришли сразу в финал со стартовым стеком {base}.")
            pl = pl[:nplay]
        rows = []
        for i, n in enumerate(pl, 1):
            rows.append(dict(name=n, place=i, points=None, visits=None, stack=(st.get(n, base) if has else None), days=[]))
        t = dict(nonstandard=False, id=tid, title=meta.get('title', key), short=short, year=int(meta.get('final', '.2025').split('.')[-1]), final_date=meta.get('final'),
                 flag=None, base=base, stack_available=has, days=[], finalists=len(rows), rating_event=None, rows=rows, src=meta.get('src'))
        if meta.get('oneday'): t['flag'] = 'Однодневный турнир: все стартуют с равным стеком, доступны только места.'
        if meta.get('partial'): t['flag'] = (t['flag'] or '') + ' Опубликованы только места 1–6 из 20 участников.'
        if has:
            ranks = rank_desc([r['stack'] for r in rows])
            tot = sum(max(r['stack'], 0) for r in rows) or 1
            for r, k in zip(rows, ranks):
                r['stack_rank'] = k; r['delta'] = k - r['place']; r['stack_share'] = max(r['stack'], 0) / tot
            lead = min(rows, key=lambda r: r['stack_rank'])
            t['chip_leader'] = dict(name=lead['name'], place=lead['place'])
            t['winner'] = dict(name=rows[0]['name'], stack_rank=rows[0]['stack_rank'])
            t['corr'] = spearman([-r['stack'] for r in rows], [r['place'] for r in rows])
            t['top3_stack_avg_place'] = st_mean(r['place'] for r in rows if r['stack_rank'] <= 3)
        # реальные места и размер поля сохраняем, но показываем только игроков, которые есть в 2026 году
        t['top'] = [dict(name=r['name'], place=r['place'], stack_rank=r.get('stack_rank')) for r in rows[:3]]
        t['field'] = len(rows)
        if keep is not None:
            t['rows'] = [r for r in rows if r['name'] in keep]
            t['hidden'] = len(rows) - len(t['rows'])
        out.append(t)
    return out


# ---------- межсезонки (тренировочные игры без вылета): Excel-архив + текущая серия с сайта ----------
MONTHS = ['', 'январь', 'февраль', 'март', 'апрель', 'май', 'июнь', 'июль', 'август', 'сентябрь', 'октябрь', 'ноябрь', 'декабрь']


def _norm_name(n):
    n = str(n).strip()
    return ALIAS25.get(n, ALIASES.get(n, n))


def _series_title(dates):
    a, z = dates[0], dates[-1]
    if (a.year, a.month) == (z.year, z.month):
        return f'Межсезонка, {MONTHS[a.month]} {a.year}'
    return f'Межсезонка, {MONTHS[a.month]}–{MONTHS[z.month]} {z.year}'


def parse_interseasons():
    wb = openpyxl.load_workbook(HIST, data_only=True)
    series = []
    for sh in ('Архив', 'Межсезонка'):
        ws = wb[sh]
        starts = [r for r in range(1, ws.max_row + 1) if ws.cell(r, 2).value == 'Дата:']
        for si, r in enumerate(starts):
            end = starts[si + 1] - 3 if si + 1 < len(starts) else ws.max_row
            dates, c = [], 3
            while hasattr(ws.cell(r, c).value, 'year'):
                dates.append((c, ws.cell(r, c).value)); c += 4
            if len(dates) < 2: continue
            days = [dict(n=i + 1, date=dt.strftime('%d.%m.%Y'), players=[]) for i, (_, dt) in enumerate(dates)]
            rr = r + 2
            while rr <= end and ws.cell(rr, 2).value and str(ws.cell(rr, 2).value).strip() not in ('Итого', 'Сумма'):
                nm = _norm_name(ws.cell(rr, 2).value)
                for i, (c0, _) in enumerate(dates):
                    en, ex, out, win = [num(ws.cell(rr, c0 + k).value) for k in range(4)]
                    if not en: continue
                    if win is None: win = (out or 0) - en - (ex or 0)
                    days[i]['players'].append(dict(name=nm, entry=en, extra=ex or 0, exit=out or 0, win=win))
                rr += 1
            series.append(dict(id='IS' + dates[0][1].strftime('%y%m'), title=_series_title([d for _, d in dates]), year=dates[0][1].year,
                               start=dates[0][1].strftime('%Y-%m-%d'), days=days, source='Excel «Непокер в Циферблате»', status='завершена'))
    return series


def load_current_inter():
    p = os.path.join(HERE, 'interseason', 'current.json')
    if not os.path.exists(p): return None, None
    with open(p, encoding='utf-8') as fh:
        return parse_current_inter(json.load(fh))


def parse_current_inter(cur, normalize=_norm_name):
    if not cur:
        return None, None
    days = []
    for k in sorted(cur['days'], key=int):
        rows = [dict(name=normalize(x['name']), entry=x.get('entry', 0), extra=x.get('extra', 0), exit=x.get('exit', 0), win=x.get('win', 0)) for x in cur['days'][k]]
        if rows:
            days.append(dict(n=int(k), date=cur['dates'].get(k, ''), players=rows))
    if not days: return None, cur
    planned = len(cur.get('dates', {}))
    first = cur['dates'].get('1', '01.01.1970').split('.')
    s = dict(id='IS' + first[2][2:] + first[1], title='Межсезонка, октябрь 2026' if first[1] == '10' else 'Межсезонка (текущая)', year=int(first[2]),
             start=f'{first[2]}-{first[1]}-{first[0]}', days=days, planned_days=planned, source=f"сайт результатов, {cur.get('fetched', '')}",
             status='завершена' if planned and len(days) == planned else 'идёт',
             hunting=[dict(name=normalize(h['name']), value=h['value']) for h in cur.get('hunting', [])])
    return s, cur


def build_interseason(result, pl, archive=None, current=None, normalize=_norm_name, rating_source=None,
                      apply_rating=True):
    series = [dict(s) for s in archive] if archive is not None else parse_interseasons()
    cur_series, cur = current if current is not None else load_current_inter()
    if cur_series:
        series = [s for s in series if s['id'] != cur_series['id']] + [cur_series]
    series.sort(key=lambda s: s['start'])
    alltime = {}
    for s in series:
        tot = {}
        for d in s['days']:
            for p in d['players']:
                t = tot.setdefault(p['name'], dict(name=p['name'], days=0, win=0, best=-10**9, extra=0, wins_days=0, per_day={}))
                t['days'] += 1; t['win'] += p['win']; t['best'] = max(t['best'], p['win']); t['extra'] += p['extra']; t['wins_days'] += p['win'] > 0
                t['per_day'][d['n']] = p['win']
        s['standings'] = sorted(tot.values(), key=lambda t: -t['win'])
        s['players_total'] = len(tot)
        for t in tot.values():
            a = alltime.setdefault(t['name'], dict(name=t['name'], series=0, days=0, win=0, best=-10**9, pos_days=0, series_wins=0))
            a['series'] += 1; a['days'] += t['days']; a['win'] += t['win']; a['best'] = max(a['best'], t['best']); a['pos_days'] += t['wins_days']
        if s['status'] == 'завершена' and s['standings']: alltime[s['standings'][0]['name']]['series_wins'] += 1
    result['interseason'] = dict(series=series, alltime=sorted(alltime.values(), key=lambda a: -a['win']))
    # рейтинг: добавки после дней текущей межсезонки (сайт даёт прирост рейтинга, считаем нарастающим итогом)
    rating_source = rating_source or cur
    if apply_rating and rating_source and rating_source.get('rating_add'):
        base = {normalize(x['name']): x['rating'] for x in rating_source.get('rating_before', [])}
        step = {}
        last_event = max(map(int, result['events']), default=0)
        for k in sorted(rating_source['rating_add'], key=int):
            e = last_event + int(k)
            result['events'][str(e)] = dict(label=f'Межсезонка · день {k}', kind='inter', tid=None)
            for x in rating_source['rating_add'][k]:
                nm = normalize(x['name'])
                base[nm] = base.get(nm, 0) + x['addition']
                step.setdefault(nm, []).append((e, x['addition'], base[nm]))
        order = sorted(base, key=lambda n: -base[n])
        rank = {n: i + 1 for i, n in enumerate(order)}
        for n, p in pl.items():
            if n in step and p.get('series') is not None:
                for e, add, rt in step[n]:
                    p['series'].append(dict(e=e, delta=add, rating=rt, rank=None))
            if n in base:
                p['rating_now'] = base[n]; p['rating_rank'] = rank[n]
                if p.get('series'): p['series'][-1]['rank'] = rank[n]
        result['checks'].append(dict(level='info', text='Рейтинг учитывает межсезонку: прирост рейтинга после каждого дня взят с сайта результатов (fetch_site.py) и добавляется нарастающим итогом.'))
    if cur_series:
        result['checks'].append(dict(level='info', text=f"Текущая межсезонка загружена с сайта результатов ({cur_series['source']}): дней с данными {len(cur_series['days'])} из {cur_series.get('planned_days', '?')}."))


def build_attendance(result):
    """Посещаемость: матрица «игрок × событие» с листа «Итоги» (отметка в ячейке = пришёл)."""
    wb = openpyxl.load_workbook(HIST, data_only=True)
    ws = wb['Итоги']
    last = max(c for c in range(9, ws.max_column + 1) if ws.cell(2, c).value)
    people = []
    for r in range(3, ws.max_row + 1):
        nm = ws.cell(r, 2).value
        if nm: people.append((r, _norm_name(nm)))
    events, year = [], None
    for c in range(9, last + 1):
        year = ws.cell(1, c).value or year
        name = re.sub(r'\s+', ' ', str(ws.cell(2, c).value)).strip()
        if 'Дейзи' in name: year = 2026     # в шапке листа нет отметки 2026 года: он начинается с Q-2
        name = re.sub(r'(20\d\d)2$', lambda m: m.group(1), name)
        low = name.lower()
        kind = 'inter' if 'межсезо' in low else ('oneday' if re.search(r'(^|\s)(туз|туза)\s|сателлит|финал финалист|однодневн|руки бога|^турнир циферблат', low) else 'tourn')
        who = {nm for r, nm in people if ws.cell(r, c).value not in (None, '')}
        events.append(dict(name=name, year=int(year), kind=kind, who=who))
    seen, per = set(), {}
    for e in events:
        e['new'] = len(e['who'] - seen); seen |= e['who']
        e['n'] = len(e['who'])
        for nm in e['who']: per.setdefault(nm, []).append(events.index(e))
    visits = {}
    for r, nm in people:
        v = ws.cell(r, 4).value
        if isinstance(v, (int, float)): visits[nm] = visits.get(nm, 0) + int(v)
    top = sorted(visits.items(), key=lambda x: -x[1])[:15]
    years = {}
    for e in events:
        y = years.setdefault(e['year'], dict(events=0, sum=0, new=0, uniq=set()))
        y['events'] += 1; y['sum'] += e['n']; y['new'] += e['new']; y['uniq'] |= e['who']
    # граница таблицы: дата финала последнего внесённого турнира (дальше события берутся из результатов)
    lastname = events[-1]['name'].lower()
    cut = next((t['final_date'] for t in result['tournaments'] if t['title'].lower() in lastname or lastname in t['title'].lower()), None)
    result['attendance_core'] = dict(
        events=[dict(name=e['name'], year=e['year'], kind=e['kind'], n=e['n'], new=e['new']) for e in events],
        years={str(y): dict(events=v['events'], sum=v['sum'], new=v['new'], uniq=sorted(v['uniq'])) for y, v in years.items()},
        top=[dict(name=n, visits=v, events=len(per.get(n, []))) for n, v in top],
        pc={n: len(v) for n, v in per.items()}, cutoff=cut)
    attendance_extras(result)


def attendance_extras(result):
    """Достраивает посещаемость по опубликованным составам игровых дней и финалов."""
    import datetime as _d
    core = result.get('attendance_core')
    if not core: return
    pd = lambda s: _d.datetime.strptime(s.strip(), '%d.%m.%Y')
    cut = pd(core['cutoff']) if core.get('cutoff') else None
    extra = []
    if cut:
        for t in result['tournaments']:
            if t.get('final_date') and pd(t['final_date']) > cut and t.get('rows'):
                if t.get('live_schedule'):
                    continue
                one = not t.get('days') and not t.get('stack_available')
                extra.append((pd(t['final_date']), dict(id=t['id'], name=t['title'], kind='oneday' if one else 'tourn', who={r['name'] for r in t['rows']})))
        completed = {(t['short'], t['year']): t for t in result['tournaments']}
        for card in result.get('live_tournaments', {}).values():
            if not card['schedule']:
                continue  # Published one-day results are already covered by the final archive.
            final = completed.get((card['short'], card['year']), card)
            dates = [pd(day['date']) for day in card['schedule'].values() if day.get('players')]
            who = {p['name'] for day in card['schedule'].values() for p in day.get('players', [])}
            if final.get('rows'):
                dates.append(pd(final['final_date']))
                who.update(r['name'] for r in final['rows'])
            if dates and min(dates) > cut:
                extra.append((min(dates), dict(id=final['id'], name=final['title'], kind='tourn', who=who)))
        for s in result.get('interseason', {}).get('series', []):
            if s['days'] and pd(s['days'][0]['date']) > cut:
                who = {_norm_name(p['name']) for d in s['days'] for p in d['players']}
                extra.append((pd(s['days'][0]['date']), dict(id=s['id'], name=s['title'], kind='inter', who=who)))
    extra.sort(key=lambda x: x[0])
    seen = set(core['pc']); pc = dict(core['pc'])
    years = {y: dict(events=v['events'], sum=v['sum'], new=v['new'], uniq=set(v['uniq'])) for y, v in core['years'].items()}
    events = [dict(e) for e in core['events']]
    recent = {}
    for d, e in extra:
        n_new = len(e['who'] - seen); seen |= e['who']
        item = dict(id=e['id'], name=e['name'], kind=e['kind'], date=d.strftime('%d.%m.%Y'))
        for nm in sorted(e['who']):
            pc[nm] = pc.get(nm, 0) + 1
            recent.setdefault(nm, []).append(item)
        y = years.setdefault(str(d.year), dict(events=0, sum=0, new=0, uniq=set()))
        y['events'] += 1; y['sum'] += len(e['who']); y['new'] += n_new; y['uniq'] |= e['who']
        events.append(dict(name=e['name'], year=d.year, kind=e['kind'], n=len(e['who']), new=n_new, extra=True))
    dist = [sum(1 for v in pc.values() if lo <= v <= hi) for lo, hi in ((1, 1), (2, 5), (6, 20), (21, 999))]
    result['attendance'] = dict(
        events=events,
        years={y: dict(events=v['events'], avg=round(v['sum'] / v['events'], 1), new=v['new'], uniq=len(v['uniq'])) for y, v in years.items()},
        top=core['top'], dist=dist, total=len(pc),
        last_core=core['events'][-1]['name'], extra_n=len(extra), recent=recent)


def data_checks(result, events, pl, current=None, normalize=_norm_name):
    """Автоматические проверки после сборки: добавляются в result['checks'] и считаются в result['checks_summary']."""
    import difflib
    ch = result['checks']
    names = set(pl)
    # похожие ники среди игроков базы (возможные дубли)
    pool = sorted(names)
    seen = set()
    for n in pool:
        for m in difflib.get_close_matches(n, pool, 3, 0.88):
            if m != n and (m, n) not in seen and n.split()[0] == m.split()[0]:
                seen.add((n, m)); ch.append(dict(level='warn', text=f'Похожие ники в базе: «{n}» и «{m}» — один человек? Если да, добавьте пару в ALIASES.'))
    # межсезонка: игроки без финалов в базе
    it = result.get('interseason', {})
    cur = next((s for s in it.get('series', []) if s.get('status') == 'идёт'), None)
    if cur:
        new = sorted({p['name'] for d in cur['days'] for p in d['players']} - names)
        if new:
            ch.append(dict(level='info', text=f"В текущей межсезонке {len(new)} игроков без финалов в базе: " + ', '.join(new[:12]) + ('…' if len(new) > 12 else '')))
    # рейтинг: совпадение с рейтингом сайта результатов
    _, cj = current if current is not None else load_current_inter()
    if cj:
        bad = []
        for x in cj.get('rating_before', []):
            n = normalize(x['name'])
            if n in pl and pl[n].get('series'):
                base = [z for z in pl[n]['series'] if result['events'].get(str(z['e']), {}).get('kind') != 'inter']
                if base and base[-1]['rating'] != x['rating']: bad.append(f"{n}: у нас {base[-1]['rating']}, на сайте {x['rating']}")
        if bad:
            ch.append(dict(level='warn', text=f'Рейтинг до межсезонки расходится с сайтом результатов у {len(bad)} игроков: ' + '; '.join(bad[:4]) + ('…' if len(bad) > 4 else '')))
        else:
            ch.append(dict(level='info', text='Рейтинг до межсезонки совпадает с рейтингом на сайте результатов.'))
    # турниры без стеков
    nost = [t['short'] for t in result['tournaments'] if not t.get('stack_available')]
    if nost: ch.append(dict(level='info', text='Нет данных о финальных стеках: ' + ', '.join(nost) + '. В метриках стека эти турниры не участвуют.'))
    result['checks_summary'] = dict(warn=sum(1 for c in ch if c['level'] == 'warn'), info=sum(1 for c in ch if c['level'] == 'info'))
    for c in ch:
        print(('[!] ' if c['level'] == 'warn' else '[i] ') + c['text'][:170], file=sys.stderr)


def empty_player(name):
    return dict(name=name, finals=0, wins=0, podiums=0, table=0, places=[], deltas=[], list=[],
                avg_place=None, sd_place=None, avg_delta=None)


def mark_estimated_stacks(result):
    quality = set(result.get('quality', []))
    for t in result['tournaments']:
        for row in t['rows']:
            if f"{t['title']}: финалист «{row['name']}» не найден в таблице, стек = только базовый бонус" in quality:
                row['stack_estimated'] = True


def build_player_stats(result):
    pl = {}
    for t in result['tournaments']:
        comparable_stack = not any(row.get('stack_estimated') for row in t['rows'])
        for r in t['rows']:
            p = pl.setdefault(r['name'], empty_player(r['name']))
            p['finals'] += 1; p['places'].append(r['place'])
            p['wins'] += r['place'] == 1; p['podiums'] += r['place'] <= 3; p['table'] += r['place'] <= 9
            if r.get('delta') is not None and comparable_stack:
                p['deltas'].append(r['delta'])
            p['list'].append(dict(t=t['id'], short=t['short'], place=r['place'], stack_rank=r.get('stack_rank'), delta=r.get('delta'),
                                  stack=r['stack'], visits=r['visits'], of=t['finalists']))
    for p in pl.values():
        p['avg_place'] = st.mean(p['places'])
        p['sd_place'] = st.pstdev(p['places']) if len(p['places']) > 1 else None
        p['avg_delta'] = st.mean(p['deltas']) if p['deltas'] else None
    return pl


def workbook_rating_history(events, limit):
    running = {}
    histories = {}
    for event, rows in sorted(events.items()):
        day = {_norm_name(name): row['pts'] for name, row in rows.items()}
        if len(day) != len(rows):
            raise ValueError(f'Повторяющийся алиас в рейтинговом событии {event}.')
        for name, points in day.items():
            running.setdefault(name, []).append(points)
        totals = {name: sum(sorted(values, reverse=True)[:limit]) for name, values in running.items()}
        order = sorted(totals, key=lambda name: (-totals[name], name))
        ranks = {name: i for i, name in enumerate(order, 1)}
        for name, points in day.items():
            histories.setdefault(name, []).append(
                dict(e=event, pts=points, rating=totals[name], rank=ranks[name]))
    order = sorted(running, key=lambda name: (-histories[name][-1]['rating'], name))
    return {name: dict(series=histories[name], rating_now=histories[name][-1]['rating'], rating_rank=i)
            for i, name in enumerate(order, 1)}


def main():
    events = load_rating()
    labels = load_labels()
    result = dict(tournaments=[], players={}, quality=[], generated_from=os.path.basename(RATING), events={})
    for cfg in TOURNAMENTS:
        f = glob.glob(os.path.join(ROOT, '2026', cfg['folder'], '*.xlsx'))
        if not f:
            result['quality'].append(f"{cfg['title']}: файл не найден"); continue
        ws = openpyxl.load_workbook(f[0], data_only=True)['Главная']
        days, final_date = parse_days(ws)
        final_date = final_date or cfg.get('date')
        pod = podium_for(labels, cfg['ref'])
        first = (pod.get('ПЕРВОЕ') or pod.get('ПЕРВЫЙ') or [None])[0]
        second = (pod.get('ВТОРОЕ') or pod.get('ВТОРОЙ') or [None])[0]
        fin_event = None
        for e, ev in events.items():
            if first and ev.get(first, {}).get('place') == 1 and max(v['pts'] for v in ev.values()) > 200:
                if second is None or ev.get(second, {}).get('place') == 2:
                    fin_event = e
        if fin_event is None:
            result['quality'].append(f"{cfg['title']}: не найден столбец рейтинга для финала"); continue
        fin = events[fin_event]
        day_events = [fin_event - len(days) + i for i in range(len(days))]
        players = parse_players(ws, cfg, days, set(fin)) if cfg.get('use_table', True) else {}
        t8 = top8_stacks(players, len(days), cfg['base']) if cfg.get('rules') == 'top8' else None
        trophy = cfg.get('trophy')
        rows = []
        for name, ev in fin.items():
            p = players.get(name)
            if p is None and not cfg.get('use_table', True):
                p = dict(days=[dict(n=d['n'], played=False, addon=None, exit=None, itog=None, price=None) for d in days], visited=None, raw=None, price=None)
            elif p is None:
                result['quality'].append(f"{cfg['title']}: финалист «{name}» не найден в таблице, стек = только базовый бонус")
                p = dict(days=[dict(n=d['n'], played=False, addon=None, exit=None, itog=None, price=None) for d in days], visited=0, raw=None, price=None)
            have_stack = cfg['final_col'] is not None or t8 is not None
            stack = None
            if have_stack:
                tro = 0
                if trophy and p['price']:
                    tro = p['price'] * trophy.get(p['visited'], 0)
                stack = cfg['base'] + (p['raw'] or 0) + tro
                if t8 is not None: stack = t8.get(name, cfg['base'])
            dd = []
            for d, e in zip(p['days'], day_events):
                dev = events.get(e, {})
                dp = None
                ref = dev.get(name)
                if ref: dp = ref['place']
                dd.append(dict(n=d['n'], played=d['played'], addon=d['addon'], exit=d['exit'], itog=d['itog'], price=d['price'], place=dp))
            rows.append(dict(name=name, place=ev['place'], points=ev['pts'], visits=p['visited'], stack=stack, days=dd))
        rows.sort(key=lambda r: r['place'])
        if any(r['stack'] is not None for r in rows):
            ranks = rank_desc([r['stack'] for r in rows])
            tot = sum(r['stack'] for r in rows)
            for r, k in zip(rows, ranks):
                r['stack_rank'] = k
                r['delta'] = k - r['place']          # >0: итог лучше, чем по стеку
                r['stack_share'] = r['stack'] / tot
        # данные о днях
        dsum = []
        for d, e in zip(days, day_events):
            played = [(n, pl) for n, pl in players.items() if pl['days'][d['n'] - 1]['played']]
            adds = [pl['days'][d['n'] - 1]['addon'] for n, pl in played if pl['days'][d['n'] - 1]['addon'] is not None]
            dsum.append(dict(n=d['n'], date=d['date'], players=len(played) or len(events.get(e, {})),
                             addon_rate=(sum(adds) / len(adds)) if adds else None, event=e))
        t = dict(nonstandard=bool(cfg.get('nonstandard')), id=cfg['id'], title=cfg['title'], short=cfg['short'], final_date=final_date, flag=cfg.get('flag'),
                 base=cfg['base'], stack_available=any(r['stack'] is not None for r in rows),
                 days=dsum, finalists=len(rows), rating_event=fin_event, rows=rows)
        hunt = parse_hunt(ws, players, set(fin)) if cfg.get('use_table', True) else None
        if hunt:
            if hunt.pop('busts_col', None):
                bc = next(c.column for c in ws[5] if c.value and str(c.value).strip().lower().startswith('выбыван'))
                hunt['busts'] = sorted([dict(name=ALIASES.get(str(ws.cell(r, 2).value).strip(), str(ws.cell(r, 2).value).strip()), n=int(ws.cell(r, bc).value)) for r in range(6, ws.max_row + 1) if ws.cell(r, 2).value and isinstance(ws.cell(r, bc).value, (int, float)) and ws.cell(r, bc).value > 0], key=lambda x: -x['n'])[:10]
            t['hunt'] = hunt
        if cfg.get('note'): t['note'] = cfg['note']
        # метрики турнира
        if t['stack_available']:
            lead = min(rows, key=lambda r: r['stack_rank'])
            t['chip_leader'] = dict(name=lead['name'], place=lead['place'])
            t['winner'] = dict(name=rows[0]['name'], stack_rank=rows[0]['stack_rank'])
            t['corr'] = spearman([-r['stack'] for r in rows], [r['place'] for r in rows])
            t['top3_stack_avg_place'] = st.mean(r['place'] for r in rows if r['stack_rank'] <= 3)
        result['tournaments'].append(t)
        for d in dsum: result['events'][str(d['event'])] = dict(label=f"{cfg['short']} · день {d['n']}", kind='day', tid=cfg['id'])
        result['events'][str(fin_event)] = dict(label=f"{cfg['short']} · финал", kind='final', tid=cfg['id'])
        print(f"{cfg['short']:>4}  финал: событие {fin_event:>2}, финалистов {len(rows):>2}, дней {len(days)}, победитель {rows[0]['name']}", file=sys.stderr)


    notes25 = []
    keep26 = {r['name'] for t_ in result['tournaments'] for r in t_['rows']}
    result['tournaments'].extend(build_2025(notes25, keep26 if ONLY_2026_PLAYERS_FOR_2025 else None))
    for t_ in result['tournaments']: t_.setdefault('year', 2026)
    result['tournaments'].sort(key=lambda t_: tuple(reversed([int(x) for x in t_['final_date'].strip('. ').split('.')])))
    result['notes25'] = notes25

    saved = os.path.join(HERE, 'data', 'data.json')
    if os.path.exists(saved):
        with open(saved, encoding='utf-8') as fh:
            result['live_tournaments'] = load_archive(json.load(fh).get('live_tournaments'))
    else:
        result['live_tournaments'] = load_archive()
    merge_completed(result)
    mark_estimated_stacks(result)
    pl = build_player_stats(result)

    # --- рейтинг: история по событиям (лучшие RATING_TOP результатов, как в формуле Excel) ---
    RATING_TOP = 12
    annotate_workbook_events(result['events'], events)
    result['rating_top'] = RATING_TOP
    for n, metadata in workbook_rating_history(events, RATING_TOP).items():
        pl.setdefault(n, empty_player(n)).update(metadata)
    # --- паспорт из листа 'Итоги' (без дней рождения и контактов) ---
    wsi = openpyxl.load_workbook(HIST, data_only=True)['Итоги']
    passport = {}
    for r in range(3, wsi.max_row + 1):
        nm = wsi.cell(r, 2).value
        if not nm: continue
        nm = ALIASES.get(str(nm).strip(), str(nm).strip())
        first = wsi.cell(r, 5).value
        passport[nm] = dict(visits=wsi.cell(r, 4).value if isinstance(wsi.cell(r, 4).value, (int, float)) else None,
                            first=first.strftime('%Y-%m-%d') if hasattr(first, 'strftime') else None,
                            hand=str(wsi.cell(r, 7).value) if wsi.cell(r, 7).value not in (None, '') else None,
                            motto=str(wsi.cell(r, 8).value) if wsi.cell(r, 8).value not in (None, '') else None)
    for n, p in pl.items():
        p['passport'] = passport.get(n)

    # --- проверки качества данных ---
    checks = []
    for q in result['quality']:
        checks.append(dict(level='warn', text=q))
    rated = set(n for e in events.values() for n in e)
    for cfg in TOURNAMENTS:
        t = next((x for x in result['tournaments'] if x['id'] == cfg['id']), None)
        if not t: continue
        if cfg.get('flag'): checks.append(dict(level='info', tid=cfg['id'], text=f"{cfg['title']}: {cfg['flag']}"))
        if cfg.get('note'): checks.append(dict(level='warn', tid=cfg['id'], text=f"{cfg['title']}: {cfg['note']}"))
        f = glob.glob(os.path.join(ROOT, '2026', cfg['folder'], '*.xlsx'))
        if f and cfg.get('use_table', True):
            wsx = openpyxl.load_workbook(f[0], data_only=True)['Главная']
            dd, _ = parse_days(wsx)
            pp = parse_players(wsx, cfg, dd, set())
            fin = {r['name'] for r in t['rows']}
            odd = [n for n, p in pp.items() if p['visited'] and n not in rated and n not in fin]
            if odd:
                import difflib
                parts = []
                for n in odd:
                    cand = difflib.get_close_matches(n, list(rated), 1, 0.6)
                    parts.append(n + (f' (похоже на «{cand[0]}»)' if cand else ''))
                checks.append(dict(level='warn', tid=cfg['id'], text=f"{cfg['title']}: в таблице есть игроки, которых нет в рейтинге: " + ', '.join(parts) + '. Возможно, это другое написание ника — добавьте в ALIASES.'))
    checks.append(dict(level='info', text=f'Рейтинг считается как сумма {RATING_TOP} лучших результатов (как в формуле Excel); места в финалах восстановлены по очкам: место = (макс. очки / очки)².'))
    checks.append(dict(level='info', text='Финалы 2025 года восстановлены вручную по картинкам таблиц из чата клуба и по истории сайта результатов (Дойль Брансон, Тощий Джек); возможны опечатки. Для однодневных турниров (Туз Весны, Сателлит, Финал финалистов) есть только места.'))
    for q_ in result.get('notes25', []): checks.append(dict(level='info', text=q_))
    result['checks'] = checks
    result['players'] = pl
    npath = os.path.join(HERE, 'names.json')
    result['display'] = json.load(open(npath, encoding='utf-8')) if os.path.exists(npath) else {}
    current = load_current_inter()
    build_interseason(result, pl, current=current)
    build_rating_audit(result, current[1], _norm_name)
    build_attendance(result)
    data_checks(result, events, pl)
    import datetime as _dt
    result['generated'] = _dt.datetime.now().strftime('%d.%m.%Y %H:%M')
    os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
    save_history(result, {**ALIASES, **ALIAS25}, current_inter=current[1])
    with open(os.path.join(HERE, 'data', 'data.json'), 'w', encoding='utf-8') as fh:
        json.dump(result, fh, ensure_ascii=False)
    with open(os.path.join(HERE, 'data', 'data.js'), 'w', encoding='utf-8') as fh:
        fh.write('window.NEPOKER = ' + json.dumps(result, ensure_ascii=False) + ';')
    print('Готово:', len(result['tournaments']), 'турниров,', len(pl), 'игроков; замечаний:', len(result['quality']), file=sys.stderr)
    for q in result['quality']: print(' -', q, file=sys.stderr)


if __name__ == '__main__':
    main()
