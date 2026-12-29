"""Research for EX9: every split own-strict keeps on the 32 sets, false or true by HDBSCAN-1%'s answer where that is right, else by own-strict's best match. Uses labels: for understanding only.   trace8.py"""
import json, numpy as np
import ground as G, left as L
five = [r for r in json.load(open('results/ex/kaggle-ex5.json'))['records'] if r['part'] == 1 and r['has_labels']]; six = {r['name']: r for r in json.load(open('results/ex/kaggle-ex6.json'))['records']}
for s in five:
    r = six[s['name']]; good = [m for m in ('hdbscan-1pc', 'gmm-bic', 'kmeans-sil', 'own-ground', 'eac') if r['ar'][m] >= .95]
    if not good: continue
    y = np.array(r['labels'][good[0]]); E = np.array(s['tree']); o = np.full((len(E), 2, 3 + s['d']), np.nan); o[s['edge']] = np.array(s['sides']); bars = {(q if q == 'line' else int(q)): v for q, v in s['bars'].items()}; ok = G.keep(o, bars, True); E = L.repaired(E, ok, {e: tuple(int(v) for v in o[e, :, 0]) for e in np.flatnonzero(ok)}); w = E[:, 2]; idx = [e for e in np.argsort(w, kind='stable') if ok[e]]; rows = []
    for e, (a, b) in zip(idx, L.sides(E, ok)):
        ga, gb = np.bincount(y[a]).argmax(), np.bincount(y[b]).argmax(); false = ga == gb and (y[a] == ga).mean() > .9 and (y[b] == gb).mean() > .9
        rows.append((false, len(a), len(b), round(float(np.nanmin(o[e, :, 2])), 2), [round(1 / v, 2) for v in o[e, :, 1]], [round(float((bars[int(np.clip(round(1 / t), 1, s['d']))]['r0'] - p[int(np.clip(round(1 / t), 1, s['d'])) - 1]) * g ** .5), 1) if round(1 / t) > 1 else None for g, t, c, *p in o[e]]))
    f = [(q[1], q[2], q[3], [float(v) for v in q[4]]) for q in rows if q[0]]; t = [q[1:] for q in rows if not q[0]]; print(s['name'], 'n', s['n'], 'by', good[0], '| FALSE', len(f), f[:6], '| TRUE', len(t), 'c', sorted(q[2] for q in t)[:6])
