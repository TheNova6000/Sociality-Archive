"""look82 read by rules fixed before the run (card C46).   recount82.py <look82.json>
Pairwise F1 over the three sets together, each judged by a cut (and rule) from the other two. Events drawn again 5,000 times within each set, the same draw for all. Three questions, so each interval is 98.3%."""
import json, sys, numpy as np
J = json.load(open(sys.argv[1])); S = J['sets']; A = ('BASE', 'FIXED', 'PUBLIC', 'OWN', 'BOTH')
if J['scale'] < 1 or [S[s]['true'] for s in ('old', 'mid', 'fresh')] != [211, 158, 276]: raise SystemExit('NOT VALID, no score shown')
def table(e, m, p): c = np.zeros((m, p.max() + 1)); np.add.at(c, (e, p), 1); return (c * (c - 1) / 2).sum(1), np.triu(c @ c.T, 1)
g = np.random.default_rng(0); P = {}
for s, r in S.items(): e = np.array(r['y']); m = e.max() + 1; z = np.bincount(e); P[s] = m, z * (z - 1) / 2, {a: table(e, m, np.array(r[a]['groups'])) for a in A}
def count(s, a, w): m, z, T = P[s]; t = T[a]; r = (w * t[0]).sum(); return np.array([r, r + w @ t[1] @ w, (w * z).sum()])
f = lambda c: 2 * c[0] / max(c[1] + c[2], 1e-9); one = {s: np.ones(P[s][0]) for s in S}; at = {a: sum(count(s, a, one[s]) for s in S) for a in A}
print('public pairs', J['hlgd']['pairs'], '| on HLGD\'s own test: F1 %.3f, average precision %.3f (paper: time alone .585, trained model with time .828, people .900)' % (J['hlgd']['hlgd_test_f1'], J['hlgd']['hlgd_test_ap'])); print('weights', dict(zip(('letters', 'words', 'numbers', 'no numbers', 'different', 'days', 'letters x words', 'days to 4'), J['hlgd']['weights'])))
for a in A: c = at[a]; print('  %-7s P %.3f R %.3f F1 %.3f |' % (a, c[0] / c[1], c[0] / c[2], f(c)), *(f"{s} {f(count(s, a, one[s])):.3f}" + (f" (cut {S[s][a]['cut']}, order {S[s][a]['ap']:.3f}, best cut {S[s][a]['best']:.3f})" if a != 'FIXED' else '') for s in S))
B = {a: [] for a in A}
for _ in range(5000):
    w = {s: np.bincount(g.integers(0, P[s][0], P[s][0]), minlength=P[s][0]).astype(float) for s in S}
    for a in A: B[a].append(f(sum(count(s, a, w[s]) for s in S)))
def d(a, b): v = np.array(B[a]) - np.array(B[b]); n = sum(f(count(s, a, one[s])) > f(count(s, b, one[s])) for s in S); q = np.quantile(v, [.0083, .9917]); print(f'  {a} - {b}: {f(at[a]) - f(at[b]):+.3f} ({q[0]:+.3f} to {q[1]:+.3f}), better on {n} of 3 sets'); return q[0] > 0 and n >= 2
r = [d('PUBLIC', 'BASE'), d('OWN', 'BASE'), d('BOTH', 'OWN')]; d('BOTH', 'BASE'); print('\nU1 public headlines alone beat the recipe:', bool(r[0]), '| U2 a rule from our own labels beats it:', bool(r[1]), '| U3 public headlines add to our labels:', bool(r[2]), '->', 'a new candidate for the next clean test' if any(r) else 'the recipe of EX27 stays')
