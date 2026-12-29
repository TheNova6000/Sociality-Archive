"""EX8 a second way: the sides of each kept split by breaking the split edge and all longer ones (equal ones stay) and collecting what hangs together; sizes are compared with those noted in the EX5 run; picks and scores from the plain labels.   recount8.py"""
import json, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
V = 'results/ex/'; Q = json.load(open(V + 'ex8.json')); five = {(r['name'], r['seed']): r for r in json.load(open(V + 'kaggle-ex5.json'))['records'] if r['part'] == 1}; six = {(r['name'], r['seed']): r for r in json.load(open(V + 'kaggle-ex6.json'))['records']}; bad = near = split = 0; miss = {}; n3 = {h: 0 for h in Q[0]['pick']}
for q in Q:
    s, r = five[q['name'], q['seed']], six[q['name'], q['seed']]; T = np.array(s['tree']); n = len(T) + 1; y = np.array(s['out']['own-strict']['labels']); kept = [e for e in range(n - 1) if y[int(T[e, 0])] != y[int(T[e, 1])]]; S = []; at = np.argsort(np.argsort(T[:, 2], kind='stable'))
    for e in kept:                                                    # kept splits = tree edges between two own-strict groups
        F = T[(T[:, 2] <= T[e, 2]) & (np.arange(n - 1) != e)]; lab = cc(coo_matrix((np.ones(len(F)), (F[:, 0].astype(int), F[:, 1].astype(int))), shape=(n, n)), directed=False)[1]; S.append([np.flatnonzero(lab == lab[int(v)]) for v in T[e, :2]]); near = max(near, max(abs(a - b) for a, b in zip(sorted(map(len, S[-1])), sorted(x[0] for x in s['sides'][s['edge'].index(e)])))); split += 1
    f = {}
    for m in q['left']:
        z = np.array(r['labels'][m]); joined = 0
        for a, b in S: joined += any((z[a] == g).sum() >= len(a) / 2 and np.bincount(z[a]).argmax() == g and (z[b] == g).sum() >= len(b) / 2 and np.bincount(z[b]).argmax() == g for g in set(z))
        f[m] = joined / len(S) if S else 0.
    d = {m: (round(f[m], 3), round(q['left'][m], 3)) for m in f if abs(f[m] - q['left'][m]) > 1e-9}; bad += bool(d) + (len(S) != q['splits']); d and print('left differs', q['name'], q['seed'], 'ties at a kept edge', sum((T[:, 2] == T[e, 2]).sum() > 1 for e in kept), 'splits', len(S), q['splits'], d)
    for h in q['pick']:
        pool = [m for m in f if (m != 'eac' or h[-1] == '5') and max(r['labels'][m]) > 0]; w = None
        if max(r['labels']['own-ground']) > 0: c = pool if h[:4] == 'dunn' else [m for m in pool if f[m] <= min(f[x] for x in pool) + 1e-12] if h[:6] == 'reject' else [m for m in pool if f[m] <= .5] or pool; w = sorted(c, key=lambda m: -r['dunn'][m])[0]
        bad += w != q['pick'][h]; w != q['pick'][h] and print('pick differs', q['name'], q['seed'], h, w, q['pick'][h], {m: r['dunn'].get(m) for m in pool}); n3[h] += q['sets'] and w is not None and r['ar'][w] >= .95
    if q['sets'] and q['pick']['dunn4'] and max(r['ar'][m] for m in f) >= .95 > r['ar'][q['pick']['dunn4']]: miss[q['name']] = {m[:6]: round(r['ar'][m], 3) for m in f}
print('differences', bad, '| solved', n3); print('right answer there, dunn4 picks another (or none, if not listed):', miss)
print('kept splits', split, '| largest difference of a side from the noted size', near)
