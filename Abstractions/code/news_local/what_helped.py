"""What made the gain of the recipe over the live app? Reads saved results only, runs no method.   what_helped.py
Part 1: look81's table of all settings on the 555 (used for choosing, so its best values flatter). Part 2: the pairs won and lost in EX27, fresh 563, by hours apart and by event size."""
import json, numpy as np
J = json.load(open('results/look81/kaggle-look81.json')); W = J['whole']; f = lambda v: 'P %.3f R %.3f F1 %.3f' % tuple(v)
print('555, letters of headline and excerpt\n  LIVE one by one, 72 h, .38      ', f(J['live']))
for w in (0, 24, 48, 96):
    for m in ('average', 'complete'):
        K = {c: W[f'letters {w} {m} {c:.3f}'] for c in np.round(np.arange(.10, .62, .02), 2)}; b = max(K, key=lambda c: K[c][2]); print(f'  whole window, {m:8} fade {w or "none":>4}: at .38 {f(K[.38])} | at .24 {f(K[.24])} | best {b:.2f} {f(K[b])}')
J = json.load(open('results/ex27/kaggle-ex27.json')); R = sorted(json.load(open('results/news-fresh/pool.json', encoding='utf8')), key=lambda r: r['published']); from datetime import datetime
h = np.array([datetime.fromisoformat(r['published']).timestamp() / 3600 for r in R]); y = np.array(J['labels']['strict']); i, j = np.triu_indices(len(y), 1); s = y[i] == y[j]; L, F = ((lambda g: g[i] == g[j])(np.array(J['groups'][k])) for k in ('LIVE', 'FROZEN'))
def line(t, m): print(f'  {t:24} true {int((s & m).sum()):4} | found by LIVE {int((s & L & m).sum()):4} by recipe {int((s & F & m).sum()):4} | wrong joins LIVE {int((~s & L & m).sum()):4} recipe {int((~s & F & m).sum()):4}')
gap = abs(h[i] - h[j]); size = np.bincount(y)[y[i]]
print('fresh 563, EX27'); line('all', gap >= 0); print('  won by the recipe', int((s & F & ~L).sum()), 'lost', int((s & L & ~F).sum()))
for a, b in ((0, 6), (6, 12), (12, 24), (24, 99)): line(f'{a} to {b} hours apart', (gap >= a) & (gap < b))
for a, b in ((2, 2), (3, 4), (5, 99)): q = s & (size >= a) & (size <= b); print(f'  events of {a} to {b} articles: true {int(q.sum())} LIVE {int((q & L).sum())} recipe {int((q & F).sum())}')
