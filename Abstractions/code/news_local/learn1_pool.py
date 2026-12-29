"""LEARNING set: every English article published 2026-12-24 07:13:30 to 14:00 UTC, all papers, all subjects. For learning rules only, never for a claim (it lies just before the test window). No method runs, nothing is sorted by likeness.   learn1_pool.py"""
import json, re, sys
import news_prepare as N, clean
A = N.CODE.parent; R = [r for r in clean.clean(json.loads((A / 'results/news-server/articles-2026-12-24.json').read_text('utf-8'))) if not r['reason'] and r['published'] and '2026-12-24T07:13:30' < r['published'] < '2026-12-24T14:00' and sum(ord(c) > 0x900 for c in r['title']) < 3]; R.sort(key=lambda r: r['published']); d = A / 'results/news-learn1'; d.mkdir(exist_ok=True); p = d / 'pool.json'
if not p.exists(): p.write_text(json.dumps([dict(n=i, url=r['url'], source=r['source'], published=r['published'], title=r['title'], excerpt=r['excerpt'] or '') for i, r in enumerate(R)], ensure_ascii=False), encoding='utf-8'); print(len(R), 'articles')
a, b = map(int, sys.argv[1:3])
for r in json.loads(p.read_text('utf-8'))[a:b]: print(r['n'], ' '.join(r['title'].split())[:92], sep='|')
