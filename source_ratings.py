"""Published seasonal totals, kept separately from event point ledgers."""
import json
import sqlite3
from contextlib import closing
from math import floor, sqrt

from tournament_db import DB


def load_seasons(path=DB):
    with closing(sqlite3.connect(path)) as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='source_rating_seasons'").fetchone():
            return {}
        return {year: json.loads(payload) for year, payload in db.execute(
            'SELECT year, payload FROM source_rating_seasons')}


def save_seasons(seasons, path=DB):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS source_rating_seasons (year TEXT PRIMARY KEY, payload TEXT NOT NULL)')
        for year, season in seasons.items():
            payload = json.dumps(season, ensure_ascii=False)
            db.execute('''INSERT INTO source_rating_seasons VALUES (?, ?)
                ON CONFLICT(year) DO UPDATE SET payload=excluded.payload WHERE payload<>excluded.payload''',
                       (year, payload))


def apply_seasons(result, page, normalize, empty_player):
    seasons = load_seasons()
    for year, raw in page.get('rating_seasons', {}).items():
        season = dict(rows=[dict(r, name=normalize(r['name'])) for r in raw['rows']],
                      honorary=[dict(r, name=normalize(r['name'])) for r in raw['honorary']],
                      source=page['source'])
        names = [r['name'] for r in season['rows'] + season['honorary']]
        if len(set(names)) != len(names):
            raise ValueError(f'Рейтинг {year}: алиасы объединяют несколько строк источника.')
        old = seasons.get(year, {})
        season['fetched'] = old.get('fetched') if {
            k: v for k, v in old.items() if k != 'fetched'
        } == season else page['fetched']
        seasons[year] = season
    result['rating_seasons'] = seasons
    official = seasons.get('2026')
    if not official:
        return None
    pl = result['players']
    totals = {r['name']: r['rating'] for r in official['rows']}
    final = next((t for t in result['tournaments'] if t['short'] == '3-9' and t['year'] == 2026), None)
    if final:
        final['rows'] = [dict(row) for row in final['rows']]
        event = max(map(int, result['events']), default=0) + 1
        result['events'][str(event)] = dict(label='3-9 · финал', date=final['final_date'],
            kind='final', tid=final['id'], source_url=page['source'], rating_rule=dict(k=3800, n=final['finalists']))
        final['rating_event'] = event
        for row in final['rows']:
            player = pl.setdefault(row['name'], empty_player(row['name']))
            points = floor(sqrt(final['finalists'] * 3800 / row['place']) + 0.5)
            known = [r['pts'] for r in player.get('series', []) if r.get('pts', 0) > 0]
            expected = sum(sorted([*known, points], reverse=True)[:result['rating_top']])
            record = dict(e=event, rating=totals.get(row['name'], player.get('rating_now', 0)), rank=None)
            if expected == totals.get(row['name']):
                record['pts'] = points
                record['delta'] = record['rating'] - player.get('rating_now', 0)
                row['points'] = points
            else:
                record['snapshot'] = True
            player.setdefault('series', []).append(record)
    snapshot_event = max(map(int, result['events']), default=0) + 1
    snapshot_used = False
    for row in official['rows']:
        player = pl.setdefault(row['name'], empty_player(row['name']))
        series = player.setdefault('series', [])
        if not series or series[-1]['rating'] != row['rating']:
            series.append(dict(e=snapshot_event, rating=row['rating'], rank=None, snapshot=True))
            snapshot_used = True
    if snapshot_used:
        result['events'][str(snapshot_event)] = dict(label='Опубликованный снимок рейтинга 2026',
            kind='snapshot', tid=None, date=official['fetched'].split()[0], source_url=official['source'])
    for name, player in pl.items():
        player['rating_now'] = totals.get(name)
        player['rating_rank'] = None
    for rank, row in enumerate(official['rows'], 1):
        player = pl.setdefault(row['name'], empty_player(row['name']))
        player.update(rating_now=row['rating'], rating_rank=rank)
        if player.get('series') and player['series'][-1]['rating'] == row['rating']:
            player['series'][-1]['rank'] = rank
    for year, season in seasons.items():
        for row in season['rows'] + season['honorary']:
            pl.setdefault(row['name'], empty_player(row['name']))
    return dict(fetched=official['fetched'], label='Рейтинг 2026 · опубликованный итог',
                url=official['source'], rating_before=official['rows'], rating_add={})
