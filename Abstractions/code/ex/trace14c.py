"""EX14, error E61: which measures tell one group from several, family by family? AUC (1 or 0 = perfect, .5 = nothing). Looking only.   trace14c.py"""
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import roc_auc_score as auc
Z = dict(np.load('results/ex/kaggle-ex14-table.npz')); at = np.r_[0, np.cumsum(Z['rows'])]; col = Z['columns'].tolist(); S = [s.split('|') for s in Z['sets']]; F, ar, names = Z['F'], Z['ar'], Z['names']; T = [i for i, s in enumerate(S) if s[0] == 'T']; fam = np.array([S[i][1] for i in T]); X, N = [], None
for i in T:
    a, b = at[i], at[i + 1]; o = names[a:b].tolist().index('one'); two = F[a:b][np.round(np.exp(F[a:b, 0].astype(float))) == 2]; rest = np.delete(F[a:b], o, 0); v, N = [], []
    for q in ('left1', 'left2', 'dens', 'log n', 'log d', 'dimension', 'third longest edge', 'density spread', 'best sil', 'best dunn', 'best dip', 'best agree', 'best path', 'agree_fam'): v.append(F[a + o, col.index(q)]); N.append(q)
    for q in ('gap_min', 'dip_min', 'hon', 'cross', 'silmin', 'agree_fam', 'path', 'bicf'): v += [np.nanmax(rest[:, col.index(q)]), np.nanmax(two[:, col.index(q)]) if len(two) else np.nan]; N += ['max ' + q, 'max2 ' + q]
    X.append(v)
X = np.nan_to_num(np.array(X, float), nan=-9); y = np.array([ar[at[i] + names[at[i]:at[i + 1]].tolist().index('one')] < .5 for i in T]); fs = sorted(set(fam)); print('%-20s' % 'several = high' + ' '.join(f'{f[:6]:>6s}' for f in fs) + '    all')
A = {n: [auc(y[fam == f], X[fam == f, c]) for f in fs] + [auc(y, X[:, c])] for c, n in enumerate(N)}
for n in sorted(A, key=lambda n: -abs(A[n][-1] - .5)): print(f'{n:20s}' + ' '.join(f'{v:6.2f}' for v in A[n]))
p = np.zeros(len(y))
for f in fs: m = ExtraTreesClassifier(400, min_samples_leaf=3, class_weight='balanced', n_jobs=2, random_state=0).fit(X[fam != f], y[fam != f]); p[fam == f] = m.predict_proba(X[fam == f])[:, 1]
print('%-20s' % 'all, family left out' + ' '.join('%6.2f' % auc(y[fam == f], p[fam == f]) for f in fs) + ' %6.2f' % auc(y, p)); print('at .5: several called one', {f: int(((p < .5) & y & (fam == f)).sum()) for f in fs}, int(((p < .5) & y).sum()), '| one called several', {f: int(((p >= .5) & ~y & (fam == f)).sum()) for f in fs}, int(((p >= .5) & ~y).sum()))
