"""Explicit adapter for the December 2026 source layout."""
import re


def parse_seasons(arrays, js):
    seasons = {}
    for key, rows in arrays.items():
        match = re.fullmatch(r'rating(20\d{2})Data', key)
        if not match:
            continue
        if not rows:
            raise ValueError(f'{key}: источник содержит пустой рейтинг.')
        numeric, honorary = [], []
        seen = set()
        for row in rows:
            name = row.get('name')
            if not isinstance(name, str) or not name.strip() or name in seen:
                raise ValueError(f'{key}: некорректное или повторяющееся имя.')
            seen.add(name)
            if row.get('rating') == '👑':
                honorary.append(dict(name=name, label='Почётная строка'))
                continue
            if type(row.get('rating')) in (int, float):
                numeric.append(dict(name=name, rating=row['rating']))
            elif all(type(row.get(k)) in (int, float) for k in ('prev', 'add', 'visits')):
                numeric.append(dict(name=name, rating=row['prev'] + row['add'],
                                    before=row['prev'], addition=row['add'], visits=row['visits']))
            else:
                raise ValueError(f'{key}: не распознаны очки игрока «{name}».')
        seasons[match[1]] = dict(rows=sorted(numeric, key=lambda r: -r['rating']), honorary=honorary)
    declared = set(re.findall(r'(?:const|let|var)\s+(rating20\d{2}Data)\s*=', js))
    if declared - arrays.keys():
        raise ValueError('Не удалось прочитать рейтинговые блоки источника.')
    return seasons


def parse_sandy_final(arrays, js):
    if 'sandysResultsData' not in js:
        return None
    rows = arrays.get('sandysResultsData', [])
    function = re.search(r'function fillSandysResultsTable\(\)\s*\{(.*?)function fillRating', js, re.S)
    limits = re.findall(r'realPosition\s*>=\s*4\s*&&\s*realPosition\s*<=\s*(\d+)',
                        function.group(1) if function else '')
    if len(limits) != 1 or len(rows) < int(limits[0]):
        raise ValueError('Состав финала Сэнди Данлоп не распознан.')
    count = int(limits[0])
    if any(not isinstance(row.get('name'), str) for row in rows):
        raise ValueError('В протоколе Сэнди Данлоп есть строки без имени.')
    return dict(code='3-9', year=2026, date='28.11.2026', count=count,
                rows=[dict(name=row['name'], place=i) for i, row in enumerate(rows[:count], 1)],
                participants=len(rows))
