"""LOOP-NEWS step 2: draw the articles to label. No method runs, no similarity is computed.   fresh_pool.py
English articles about Telangana (the main project's own rule `relevant`, as in the 555 and the 379), published from 2026-12-22 12:00 UTC (end of the 379's window) to the last collection on 2026-12-24, in time order. Written to results/news-fresh/pool.json (stays on the laptop)."""
import json, sqlite3, sys
from pathlib import Path
MAIN = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(MAIN / 'pipeline' / f) for f in ('process', 'collect')]
import clean
db = sqlite3.connect(f"file:{(MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row
used = {r['url'] for f in (MAIN / 'pipeline/labels').glob('events-*.json') for r in json.loads(f.read_text('utf-8'))}
rows = [r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles')]) if not r['reason'] and r['relevant'] and r['published'] and r['published'] >= '2026-12-22T12:00' and r['url'] not in used]
english = [r for r in rows if sum(ord(c) > 0x900 for c in r['title']) < 3]; english.sort(key=lambda r: r['published'])
out = Path(__file__).resolve().parents[2] / 'results/news-fresh/pool.json'; assert not out.exists(), 'the pool is already drawn'
out.write_text(json.dumps([dict(n=i, url=r['url'], source=r['source'], published=r['published'], title=r['title'], excerpt=r['excerpt'] or '') for i, r in enumerate(english)], ensure_ascii=False, indent=1), encoding='utf-8'); print(len(rows), 'articles,', len(english), 'in English', english[0]['published'], english[-1]['published'])
