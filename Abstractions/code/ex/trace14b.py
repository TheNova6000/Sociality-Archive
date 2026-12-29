"""EX14, error E61: why 'one group' instead of several? Looking only, after the result; no score is claimed from it.   trace14b.py
Small copies of the judge (a third of the training sets, 40 trees), the four worst families left out in turn."""
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor
Z = dict(np.load('results/ex/kaggle-ex14-table.npz')); at = np.r_[0, np.cumsum(Z['rows'])]; col = Z['columns'].tolist(); S = [s.split('|') for s in Z['sets']]; F, ar, names = Z['F'], Z['ar'], Z['names']; print(len(col), col)
one = np.array([at[i] + names[at[i]:at[i + 1]].tolist().index('one') for i in range(len(S))]); T = [i for i, s in enumerate(S) if s[0] == 'T']; truth = ar[one] > .5; print('one-group sets among the made-up ones: %.2f' % truth[T].mean())
V = [c for c in range(len(col)) if np.ptp(F[one[T]][:, c]) > 1e-9]; print('measures that differ from set to set on the "one" answer:', len(V), [col[c] for c in V])
rows = []
for f in ('rings', 'boxes', 'highdim', 'curves'):
    r = np.random.default_rng(1); I = [i for i in T if S[i][1] != f and r.random() < 1 / 3]; q = np.concatenate([np.arange(at[i], at[i + 1]) for i in I]); w = np.concatenate([np.full(Z['rows'][i], 1 / Z['rows'][i]) for i in I])
    m = ExtraTreesRegressor(40, min_samples_leaf=5, max_features=.4, n_jobs=2, random_state=0).fit(F[q], ar[q], sample_weight=w)
    for i in [i for i in T if S[i][1] == f]:
        p = m.predict(F[at[i]:at[i + 1]]); o = one[i] - at[i]; t = ar[at[i]:at[i + 1]]; pp = p.copy(); pp[o] = -1; j = int(np.argmax(pp)); g = int(np.argmax(t)); rows.append((f, truth[i], p[o], p[j], t[j], p[g], t[g]))
R = np.array([r[1:] for r in rows], float); fam = np.array([r[0] for r in rows]); y, po, pj, tj, pg, tg = R.T
for f in ('rings', 'boxes', 'highdim', 'curves', 'all'):
    a = (fam == f) | (f == 'all'); s, miss, cut = a & (y == 0), a & (y == 0) & (po > pj), a & (y == 1) & (po <= pj)
    print(f"\n{f}: several {s.sum()}, called one {miss.sum()} | one {(a & (y == 1)).sum()}, cut {cut.sum()}"); print('   on the missed: score given to "one" %.2f, to the best other %.2f (that one is really worth %.2f); the right answer got %.2f and is worth %.2f' % tuple(np.mean(v[miss]) for v in (po, pj, tj, pg, tg)))
print('\nis the score of "one" honest? score band: sets, share that really are one group')
for lo, hi in ((0, .1), (.1, .3), (.3, .5), (.5, .7), (.7, .9), (.9, 1.01)): a = (po >= lo) & (po < hi); print(f'  {lo:.1f} to {hi:.1f}: {a.sum():4d}', '%.2f' % y[a].mean() if a.any() else '')
print('AR if "one" is handled: as now %.3f | by an oracle for one-or-several %.3f' % (np.where(po > pj, y, tj).mean(), np.where(y == 1, 1, tj).mean()))
for b in (0, .1, .2, .3): print(f'   "one" needs {b:.1f} more than the best other: {np.where(po > pj + b, y, tj).mean():.3f}, missed {((y == 0) & (po > pj + b)).sum()}, cut {((y == 1) & (po <= pj + b)).sum()}')
