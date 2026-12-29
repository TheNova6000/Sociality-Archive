"""look83 by the bar of card C47: 98.3% intervals, better on two of three sets, for MIX - BASE, RULE - OWN, RULE - BASE.   recount83.py <look83.json>"""
import json, sys, numpy as np
J = json.load(open(sys.argv[1])); S = J['sets']; A = J['methods']; assert J['scale'] >= 1 and [S[s]['true'] for s in ('old', 'mid', 'fresh')] == [211, 158, 276], 'NOT VALID'
def table(e, m, p): c = np.zeros((m, p.max() + 1)); np.add.at(c, (e, p), 1); return (c * (c - 1) / 2).sum(1), np.triu(c @ c.T, 1)
P = {s: (lambda e: (e.max() + 1, np.bincount(e) * (np.bincount(e) - 1) / 2, {a: table(e, e.max() + 1, np.array(S[s][a]['groups'])) for a in A}))(np.array(S[s]['y'])) for s in S}
def count(s, a, w): m, z, T = P[s]; t = T[a]; r = (w * t[0]).sum(); return np.array([r, r + w @ t[1] @ w, (w * z).sum()])
f = lambda c: 2 * c[0] / max(c[1] + c[2], 1e-9); one = {s: np.ones(P[s][0]) for s in S}; at = {a: sum(count(s, a, one[s]) for s in S) for a in A}; g = np.random.default_rng(0); B = {a: [] for a in A}
for _ in range(10000):
    w = {s: np.bincount(g.integers(0, P[s][0], P[s][0]), minlength=P[s][0]).astype(float) for s in S}
    for a in A: B[a].append(f(sum(count(s, a, w[s]) for s in S)))
for a in A: c = at[a]; print('  %-5s P %.3f R %.3f F1 %.3f |' % (a, c[0] / c[1], c[0] / c[2], f(c)), *(f"{s} {f(count(s, a, one[s])):.3f} (cut {S[s][a]['cut']}, best {S[s][a]['best']:.3f})" for s in S))
ok = []
for a, b in (('MIX', 'BASE'), ('RULE', 'OWN'), ('RULE', 'BASE')): q = np.quantile(np.array(B[a]) - np.array(B[b]), [.0083, .9917]); n = sum(f(count(s, a, one[s])) > f(count(s, b, one[s])) for s in S); print(f'  {a} - {b}: {f(at[a]) - f(at[b]):+.3f} ({q[0]:+.3f} to {q[1]:+.3f}), better on {n} of 3'); ok += [f'{a} over {b}'] if q[0] > 0 and n >= 2 else []
print('PASSED:', ok or 'none')
