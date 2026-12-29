"""EX28, after the verdict: why the recipe misses. Describes only, from the saved groups.   after28.py"""
import json, numpy as np
J = json.load(open('results/ex28/kaggle-gvc.json')); y, h = np.array(J['y']), np.array(J['h']) / 24; i, j = np.triu_indices(len(y), 1); s = y[i] == y[j]; d = abs(h[i] - h[j]); G = {k: (lambda g: g[i] == g[j])(np.array(v)) for k, v in J['groups'].items()}
for a, b in ((0, 0), (1, 1), (2, 2), (3, 7), (8, 9999)): m = s & (d >= a) & (d <= b); print(f'true pairs {a} to {b} days apart {int(m.sum()):4} |', ' '.join(f'{k} {int((G[k] & m).sum())}' for k in ('RECIPE', 'LIVE', 'NO TIME', 'FULL', 'HDBSCAN')))
f = lambda p, m: (lambda r: (r / max((p & m).sum(), 1), r / (s & m).sum(), 2 * r / ((p & m).sum() + (s & m).sum())))((p & s & m).sum()); print('articles from', np.datetime64(int(h.min()), 'D'), 'to', np.datetime64(int(h.max()), 'D'))
for k in ('RECIPE', 'LIVE', 'NO TIME', 'FULL', 'HDBSCAN'): print(k, 'pairs at most 2 days apart: P %.3f R %.3f F1 %.3f' % f(G[k], d <= 2))
for c, g in J['cuts'].items():
    if float(c) < .32: p = (lambda g: g[i] == g[j])(np.array(g)); print('cut', c, 'P %.3f R %.3f F1 %.3f' % f(p, d >= 0))
