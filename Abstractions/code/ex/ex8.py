"""EX8: the judge "is anything left to split?" on the saved answers of EX5 and EX6. No new clustering.   ex8.py   (writes results/ex/ex8.json)"""
import json
import numpy as np
from sklearn.metrics import adjusted_rand_score as ar
from scipy.stats import binomtest
import battery as A, ground as G, left as L, mass as S
F = ('hdbscan-1pc', 'gmm-bic', 'kmeans-sil', 'own-ground'); V = 'results/ex/'
five = {(r['name'], r['seed']): r for r in json.load(open(V + 'kaggle-ex5.json'))['records'] if r['part'] == 1}; R = json.load(open(V + 'kaggle-ex6.json'))['records']; out = []
for r in R:
    s = five[r['name'], r['seed']]; E = np.array(s['tree']); o = np.full((len(E), 2, 3 + r['d']), np.nan)
    if s['edge']: o[s['edge']] = np.array(s['sides'])
    ok = G.keep(o, {(q if q == 'line' else int(q)): v for q, v in s['bars'].items()}, True); y = S.split_at(E, ok); same = ar(y, s['out']['own-strict']['labels']); E = L.repaired(E, ok, {e: tuple(int(v) for v in o[e, :, 0]) for e in np.flatnonzero(ok)}); sp = L.sides(E, ok); assert all(min(map(len, q)) >= max(5, r['n'] // 100) for q in sp)
    P = {m: np.array(r['labels'][m]) for m in (*F, 'eac')}; f = {m: L.left(y, sp) for m, y in P.items()}; pick = {}
    for tag, pool in (('4', F), ('5', (*F, 'eac'))):
        c = [m for m in pool if r['k'][m] > 1]; d = lambda q: max(q, key=lambda m: r['dunn'][m])
        for h in ('dunn', 'reject', 'half'): pick[h + tag] = None if r['k']['own-ground'] == 1 else d(c) if h == 'dunn' else L.judge({m: P[m] for m in c}, sp, r['dunn']) if h == 'reject' else d([m for m in c if f[m] <= .5] or c)
    out.append(dict(name=r['name'], seed=r['seed'], same=same, splits=len(sp), left=f, pick=pick, ar=r['ar'], dunn=r['dunn'], sets=bool(r['has_labels'])))
json.dump(out, open(V + 'ex8.json', 'w')); B = [r for r in out if r['sets']]; ok = lambda r, h: bool(r['pick'][h]) and r['ar'][r['pick'][h]] >= .95
print('rebuilt groups equal the saved ones', sum(r['same'] > .9999 for r in out), 'of', len(out)); print('always-H', sum(r['ar'][F[0]] >= .95 for r in B))
for h in ('dunn4', 'reject4', 'half4', 'dunn5', 'reject5', 'half5'):
    v = {r['name'] for r in B if ok(r, h)}; w = {r['name'] for r in B if ok(r, 'dunn' + h[-1])}; a = {r['name'] for r in B if r['ar'][F[0]] >= .95}
    print(f"{h:8s} {A.wilson(len(v), len(B))} mean AR {np.mean([r['ar'][r['pick'][h]] if r['pick'][h] else 0 for r in B]):.2f} | against dunn +{sorted(v - w)} -{sorted(w - v)} | against always-H +{len(v - a)} -{len(a - v)} p={binomtest(len(v - a), max(len(v ^ a), 1)).pvalue:.2f} | empty {sum(r['pick'][h] is not None for r in out if not r['sets'])}/{sum(not r['sets'] for r in out)}")
print('where the picks differ, or a right answer was there and not picked')
for r in B:
    if len({r['pick'][h] for h in r['pick']}) > 1 or (max(r['ar'][m] for m in F) >= .95 and not ok(r, 'reject4')): print(r['name'], r['splits'], {m[:7]: (round(r['ar'][m], 2), round(r['left'][m], 2), round(r['dunn'].get(m, -1), 3)) for m in (*F, 'eac')}, {h: (p or 'none')[:7] for h, p in r['pick'].items()})
