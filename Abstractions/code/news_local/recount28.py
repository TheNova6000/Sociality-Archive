"""EX28 by the bar of card C50.   recount28.py <gvc.json>     Incidents are drawn again 5,000 times. BAR: RECIPE minus LIVE, 95% interval above 0, AND recipe's F1 above SAME DAY and NO TIME."""
import json, sys, numpy as np
J = json.load(open(sys.argv[1])); assert J['scale'] >= 1, 'made-up data'; y = np.array(J['y']); m = y.max() + 1; assert len(y) == 510 and m == 241; G = {k: np.array(v) for k, v in J['groups'].items()}
def table(p): c = np.zeros((m, p.max() + 1)); np.add.at(c, (y, p), 1); return (c * (c - 1) / 2).sum(1), np.triu(c @ c.T, 1)
z = np.bincount(y) * (np.bincount(y) - 1) / 2; T = {k: table(p) for k, p in G.items()}; rng = np.random.default_rng(28); W = np.array([np.bincount(rng.integers(0, m, m), minlength=m) for _ in range(5000)], float)
def f(k, w): r = w @ T[k][0]; j = r + ((w @ T[k][1]) * w).sum(1); t = w @ z; return r / np.maximum(j, 1e-9), r / t, 2 * r / (j + t)
def cubed(p): a, b = y[:, None] == y[None], p[:, None] == p[None]; q = a & b; P, R = (q.sum(1) / b.sum(1)).mean(), (q.sum(1) / a.sum(1)).mean(); return P, R, 2 * P * R / (P + R)
one = np.ones((1, m)); at = {k: [float(v[0]) for v in f(k, one)] for k in G}; B = {k: f(k, W)[2] for k in G}; told = {'KMEANS TOLD', 'AVERAGE TOLD'}
for r, k in enumerate(sorted(G, key=lambda k: -at[k][2]), 1): q = np.quantile(B[k], [.025, .975]); b = cubed(G[k]); print('%2d %-13s P %.3f R %.3f F1 %.3f (%.2f to %.2f) | B-Cubed P %.3f R %.3f F1 %.3f | groups %d %s' % (r, k, *at[k], *q, *b, G[k].max() + 1, 'told the number' if k in told else 'whole body' if k == 'FULL' else ''))
for k in ('LIVE', 'SAME DAY', 'NO TIME', 'FULL', 'HDBSCAN', 'AVERAGE SIL', 'KMEANS SIL', 'LOUVAIN', 'KMEANS TOLD', 'AVERAGE TOLD'): q = np.quantile(B['RECIPE'] - B[k], [.025, .975]); print('  RECIPE - %-13s %+.3f (%+.3f to %+.3f)' % (k, at['RECIPE'][2] - at[k][2], *q))
c = {}; keep = T
for k, p in J['cuts'].items(): T = {'x': table(np.array(p))}; c[k] = float(f('x', one)[2][0])
T = keep; b = max(c, key=c.get); print('best cut seen with the labels', b, round(c[b], 3)); print('BAR:', 'PASSED' if np.quantile(B['RECIPE'] - B['LIVE'], .025) > 0 and at['RECIPE'][2] > max(at['SAME DAY'][2], at['NO TIME'][2]) else 'NOT PASSED')
