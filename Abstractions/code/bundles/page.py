"""The timeline page of look111: per day the bundles, new or again, with their articles. Also: do bundles follow time, which was never used? (described after the run)"""
import html, json, sys, numpy as np
from collections import Counter
from datetime import datetime
sys.path.insert(0, '../pipeline/process'); from bundles import words
E = json.load(open('../data/events.json', encoding='utf8'))['events']; E.sort(key=lambda e: -len(e['articles'])); R = json.load(open('results/look111/kaggle-look111.json')); g = np.random.default_rng(2); q = html.escape
H = ['<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Trial timeline</title><style>body{font:16px/1.5 system-ui,sans-serif;color:#111827;background:#fff;max-width:860px;margin:2rem auto;padding:0 1rem}h2{margin:3rem 0 .2rem}h3{margin:1.4rem 0 .3rem;border-bottom:1px solid #cfe5f7}.b{background:#eef7fd;border-radius:8px;padding:.6rem .9rem;margin:.5rem 0}.again{background:#fff;border:1px solid #cfe5f7}b.n{color:#0b5c94}summary{cursor:pointer}small{color:#4b5563}li{margin:.15rem 0}</style><h1>Trial timeline</h1><p>Five largest events. Bundles were found from the words of the titles alone; dates and labels were not used. A bundle is shown by its most typical title. Mistakes are left in: they are what we want to see.</p>']
for e in range(5):
    A = E[e]['articles']; y = np.array([r for r in R if r['arm'] == 'NEW' and r['event'] == e and not r['copy']][0]['rungs'][-1]); t = np.array([datetime.fromisoformat(a['published']).timestamp() / 3600 for a in A]); T = [set(words(a['title'])) for a in A]; name = {}
    for b in set(y): I = np.flatnonzero(y == b); c = Counter(w for i in I for w in T[i]); name[b] = A[max(I, key=lambda i: sum(c[w] for w in T[i]) / len(T[i]) ** .5)]['title']
    d = lambda y: np.mean([abs(t[i] - t[j]) for i in range(len(y)) for j in range(i) if y[i] == y[j]]) if len(set(y)) > 1 else np.nan
    if len(set(y)) > 1: r = d(y); print(e, f'hours apart inside a bundle {r:.0f}, by lot {np.mean([d(g.permutation(y)) for _ in range(200)]):.0f}, p {(1 + sum(d(g.permutation(y)) <= r for _ in range(499))) / 500:.3f}')
    H.append(f"<h2>{q(E[e]['title'])}</h2><p>{len(A)} articles, <b>{len(set(y))} bundle{'s' if len(set(y)) > 1 else ': nothing could be separated'}</b></p>"); seen = set()
    for day in sorted({a['published'][:10] for a in A}):
        D = [i for i in range(len(A)) if A[i]['published'][:10] == day]; H.append(f"<h3>{datetime.fromisoformat(day):%a %d %b} <small>{len(D)} articles</small></h3>")
        for b in sorted({y[i] for i in D}, key=lambda b: (b in seen, -sum(y[i] == b for i in D))): I = [i for i in D if y[i] == b]; H.append(f"<div class='b{' again' if b in seen else ''}'><b class=n>{'again' if b in seen else 'NEW'}</b> {q(name[b])}<details><summary><small>{len(I)} article{'s' if len(I) > 1 else ''}</small></summary><ul>" + ''.join(f"<li>{q(A[i]['title'])} <small>{q(A[i]['source'])}</small></li>" for i in I) + '</ul></details></div>')
        seen |= {y[i] for i in D}
open('results/look111/timeline.html', 'w', encoding='utf8').write('\n'.join(H))
