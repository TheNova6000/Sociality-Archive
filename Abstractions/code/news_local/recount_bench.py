"""Reads any bench of methods on our three labelled sets by one rule (docs/methods-from-papers.md).   recount_bench.py <result.json> <name of the method to beat>
Pairwise F1 over the sets together, each with the setting chosen on the other two. Events drawn again 10,000 times within each set. With m methods the interval is 1 - .05 / m. A method passes if its interval lies above 0 and it is better on two of three sets: then it is a candidate for the next clean test."""
import json, sys, numpy as np
J = json.load(open(sys.argv[1])); S = J['sets']; base = sys.argv[2]; A = J['methods']; m0 = [a for a in A if a != base]
if J['scale'] < 1 or [S[s]['true'] for s in ('old', 'mid', 'fresh')] != [211, 158, 276]: raise SystemExit('NOT VALID, no score shown')
def table(e, m, p): c = np.zeros((m, p.max() + 1)); np.add.at(c, (e, p), 1); return (c * (c - 1) / 2).sum(1), np.triu(c @ c.T, 1)
P = {}
for s, r in S.items(): e = np.array(r['y']); m = e.max() + 1; z = np.bincount(e); P[s] = m, z * (z - 1) / 2, {a: table(e, m, np.unique(r[a]['groups'], return_inverse=True)[1]) for a in A}
def count(s, a, w): m, z, T = P[s]; t = T[a]; r = (w * t[0]).sum(); return np.array([r, r + w @ t[1] @ w, (w * z).sum()])
f = lambda c: 2 * c[0] / max(c[1] + c[2], 1e-9); one = {s: np.ones(P[s][0]) for s in S}; g = np.random.default_rng(0); B = {a: [] for a in A}
for _ in range(10000):
    w = {s: np.bincount(g.integers(0, P[s][0], P[s][0]), minlength=P[s][0]).astype(float) for s in S}
    for a in A: B[a].append(f(sum(count(s, a, w[s]) for s in S)))
q = .025 / len(m0); at = {a: sum(count(s, a, one[s]) for s in S) for a in A}; ok = []; print(f'{len(m0)} methods against {base}; interval {1 - 2 * q:.1%}')
for a in sorted(A, key=lambda a: -f(at[a])):
    c = at[a]; v = np.array(B[a]) - np.array(B[base]); lo, hi = np.quantile(v, [q, 1 - q]); n = sum(f(count(s, a, one[s])) > f(count(s, base, one[s])) for s in S); print('  %-13s P %.3f R %.3f F1 %.3f | %+.3f (%+.3f to %+.3f) better on %d |' % (a, c[0] / c[1], c[0] / c[2], f(c), f(c) - f(at[base]), lo, hi, n), ' '.join(f"{s} {f(count(s, a, one[s])):.3f} (cut {S[s][a]['cut']}, best {S[s][a]['best']:.3f})" for s in S))
    if a != base and lo > 0 and n >= 2: ok.append(a)
print('\nPASSED, candidates for the next clean test:', ok or 'none')
