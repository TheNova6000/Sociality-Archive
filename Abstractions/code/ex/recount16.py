"""EX16 against its threshold, written before any result.   recount16.py <ex16.json> <ex16-table.npz> <ex15-table.npz>
shapes = judge that practised on shapes only, both = shapes and tables, same = both kinds but no more sets than shapes. Every choice is looked up again in the tables."""
import json, sys, numpy as np
J = json.load(open(sys.argv[1])); R = J['records']; T = {}; bad = 0
for f in sys.argv[2:4]:
    Z = np.load(f); Z = {k: Z[k] for k in ('rows', 'sets', 'names', 'ar')}; at = np.r_[0, np.cumsum(Z['rows'])]
    for i, s in enumerate(Z['sets']): p, n, no = s.split('|')[:3]; T[p, n, int(no)] = dict(zip(Z['names'][at[i]:at[i + 1]].tolist(), Z['ar'][at[i]:at[i + 1]].tolist()))
for r in R:
    a = T[r['part'], r['name'], r['i']]; bad += abs(max(a.values()) - r['best']) > 1e-4 or any(abs(a[r[h + '_chosen']] - r[h]) > 1e-4 for h in ('shapes', 'both', 'same') if h in r)
print('choices', len(R), 'different', bad, 'errors', len(J['errors']), 'base judge', 'two steps' if J['two'] else 'one forest')
m = lambda v, h: float(np.mean([r[h] for r in v]))
def ci(v, a, b): d = np.array([r[a] - r[b] for r in v]); q = d[np.random.default_rng(0).integers(0, len(d), (4000, len(d)))].mean(1); return d.mean(), *np.quantile(q, [.025, .975])
show = lambda c: '%+.3f (%+.3f to %+.3f)' % c
def line(t, v):
    s = [r for r in v if r['k'][0] > 1]; o = [r for r in v if r['k'][0] == 1]
    print(f"{t:14s} {len(v):4d} shapes {m(v, 'shapes'):.3f} both {m(v, 'both'):.3f} {show(ci(v, 'both', 'shapes'))}" + (f" same {m(v, 'same'):.3f} {show(ci(v, 'same', 'shapes'))}" if 'same' in v[0] else '') + f" | silhouette {m(v, 'sil'):.3f} HDBSCAN {m(v, 'hdb'):.3f} best {m(v, 'best'):.3f} | called one wrongly {sum(r['shapes_groups'] == 1 for r in s)} -> {sum(r['both_groups'] == 1 for r in s)} of {len(s)}, one split {sum(r['shapes_groups'] > 1 for r in o)} -> {sum(r['both_groups'] > 1 for r in o)} of {len(o)}")
A = [r for r in R if r['how'] == 'table left out']; B = [r for r in R if r['how'] == 'shape left out']; O = [r for r in R if r['how'] == 'other']
for t, V in (('TABLES', A), ('SHAPES', B)):
    for f in dict.fromkeys(r['name'] for r in V): line(f, [r for r in V if r['name'] == f])
    line(t, V)
for t, V in (('32 sets', [r for r in O if r['part'] == 'B']), ('9 real sets', [r for r in O if r['part'] == 'R']), ('empty', [r for r in O if r['part'] == 'E']), ('new shapes', [r for r in O if r['part'] == 'T'])):
    if V: line(t, V)
a, b = ci(A, 'both', 'shapes'), ci(B, 'both', 'shapes'); ok = [a[0] >= .02, a[1] > 0, b[0] >= -.01]
print('\nTHRESHOLD: unseen tables +.02', ok[0], '| interval above 0', ok[1], '| unseen shapes not more than .01 lower', ok[2], '->', 'PASSED' if all(ok) else 'NOT PASSED')
