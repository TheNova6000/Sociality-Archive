"""EX15 against its thresholds and predictions, written before any result.   recount15.py <ex15.json> <ex15-table.npz>
ar = two steps, old = EX14's judge on the same sets. Every choice is looked up again in the table."""
import json, sys, numpy as np
J = json.load(open(sys.argv[1])); Z = dict(np.load(sys.argv[2])); at = np.r_[0, np.cumsum(Z['rows'])]; T = {(s.split('|')[0], s.split('|')[1], int(s.split('|')[2])): i for i, s in enumerate(Z['sets'])}; R = J['records']; bad = 0; g = np.random.default_rng(0)
for r in R:
    i = T[r['part'], r['name'], r['i']]; N = Z['names'][at[i]:at[i + 1]].tolist(); a = Z['ar'][at[i]:at[i + 1]]; bad += abs(a[N.index(r['chosen'])] - r['ar']) > 1e-4 or abs(a[N.index(r['old_chosen'])] - r['old']) > 1e-4 or abs(a.max() - r['best']) > 1e-4 or ((r['several'] < r['cutoff']) != (r['chosen'] == 'one') and len(N) > 1)
print('sets', len(T), 'choices', len(R), 'different', bad, 'errors', len(J['errors']))
def ci(v): v = np.array(v, float); return '%.3f (%.3f to %.3f)' % (v.mean(), *np.quantile(v[g.integers(0, len(v), (4000, len(v)))].mean(1), [.025, .975]))
def low(v): v = np.array(v, float); return np.quantile(v[np.random.default_rng(1).integers(0, len(v), (4000, len(v)))].mean(1), .025)
m = lambda v, k='ar': float(np.mean([r[k] for r in v])); D = lambda v: [r['ar'] - r['old'] for r in v]; one = lambda r: r['k'][0] == 1
L = [r for r in R if r['how'] == 'left out']; N = [r for r in R if r['how'] == 'new family']; E = [r for r in R if r['part'] == 'E']; fam = sorted({r['name'] for r in L}); print('\nfamily: two steps, old judge, difference (95%), HDBSCAN, best | several called one: new, old | one split: new, old | cut-off')
def line(t, v): s, o = [r for r in v if not one(r)], [r for r in v if one(r)]; print(f"{t:10s} {len(v):4d} {m(v):.3f} {m(v, 'old'):.3f} {ci(D(v))} {m(v, 'hdb'):.3f} {m(v, 'best'):.3f} | {sum(r['groups'] == 1 for r in s)} {sum(r['old_groups'] == 1 for r in s)} of {len(s)} | {sum(r['groups'] > 1 for r in o)} {sum(r['old_groups'] > 1 for r in o)} of {len(o)} | {np.mean([r['cutoff'] for r in v]):.2f}")
for f in fam: line(f, [r for r in L if r['name'] == f])
line('LEFT OUT', L)
for f in sorted({r['name'] for r in N}): line(f, [r for r in N if r['name'] == f])
line('NEW', N); print('order of the first question, left out: AUC', end=' ')
from sklearn.metrics import roc_auc_score
print('%.3f' % roc_auc_score([not one(r) for r in L], [r['several'] for r in L]), '| new %.3f' % roc_auc_score([not one(r) for r in N], [r['several'] for r in N]))
fd = {f: np.mean(D([r for r in L if r['name'] == f])) for f in fam}; w = min(fd, key=fd.get); A = [np.mean(D(L)) >= .01 and low(D(L)) > 0, np.mean(D(N)) >= 0, sum(r['groups'] == 1 for r in E) >= 33, fd[w] >= -.03]; print('\nSTEP: left out +.01 and interval above 0', A[0], '| new families not lower', A[1], f"| empty right {sum(r['groups'] == 1 for r in E)} of {len(E)}", A[2], f'| worst family {w} {fd[w]:+.3f}', A[3], '->', 'PASSED' if all(A) else 'NOT PASSED')
fm = {f: m([r for r in L if r['name'] == f]) for f in fam}; q = min(fm, key=fm.get); B = [m(L) >= .8, m(L) - m(L, 'hdb') >= .1, fm[q] >= .6]; print('COMPONENT: .80', B[0], '| +.10 over HDBSCAN', B[1], f'| lowest family {q} {fm[q]:.3f}', B[2], '->', 'PASSED' if all(B) else 'NOT PASSED')
for p, t in (('B', '32 sets'), ('R', '9 real sets')):
    v = [r for r in R if r['part'] == p]; print(f"\n{t}: two steps {ci([r['ar'] for r in v])}, solved {sum(r['ar'] >= .95 for r in v)} | old {m(v, 'old'):.3f}, solved {sum(r['old'] >= .95 for r in v)} | difference {ci(D(v))} | HDBSCAN {m(v, 'hdb'):.3f}"); print('  changed:', [(r['name'], r['old_groups'], round(r['old'], 2), '->', r['groups'], round(r['ar'], 2)) for r in v if abs(r['ar'] - r['old']) > .005])
print('\nfirst question, most used', [(c, round(v, 3)) for v, c in J['gate_important'][:14]], '| dip of distances is number', [c for _, c in J['gate_important']].index('dip of distances') + 1, '| cut-off, all ten', J['cutoff'])
