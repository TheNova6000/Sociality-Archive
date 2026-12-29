"""Idea I50, a look on EX14's made-up sets only (no benchmark or real set is read): start from HDBSCAN 1%, let the judge replace it only when it scores its own pick higher by a margin.   look50.py
Small copies of the judge (a third of the training sets, 40 trees); six families left out in turn. Explains, claims nothing."""
import json, numpy as np
from sklearn.ensemble import ExtraTreesRegressor
Z = dict(np.load('results/ex/kaggle-ex14-table.npz')); at = np.r_[0, np.cumsum(Z['rows'])]; S = [s.split('|') for s in Z['sets']]; F, ar, hdb = Z['F'], Z['ar'], Z['hdb']; T = [i for i, s in enumerate(S) if s[0] == 'T']; k = np.round(np.exp(F[:, 0].astype(float))).astype(int); isH = Z['columns'].tolist().index('is hdbscan'); R = []
for f in ('rings', 'curves', 'boxes', 'scene', 'warp', 'gauss'):
    r = np.random.default_rng(1); I = [i for i in T if S[i][1] != f and r.random() < 1 / 3]; q = np.concatenate([np.arange(at[i], at[i + 1]) for i in I]); w = np.concatenate([np.full(Z['rows'][i], 1 / Z['rows'][i]) for i in I]); m = ExtraTreesRegressor(40, min_samples_leaf=5, max_features=.4, n_jobs=2, random_state=0).fit(F[q], ar[q], sample_weight=w)
    for i in [i for i in T if S[i][1] == f]:
        a = ar[at[i]:at[i + 1]]; p = m.predict(F[at[i]:at[i + 1]]); same = np.flatnonzero(np.abs(a - hdb[i]) < 1e-6)          # HDBSCAN 1% has the same AR as this row; among equals prefer a row named hdbscan
        N = Z['names'][at[i]:at[i + 1]]; h = next((j for j in same if N[j] == 'hdbscan 0.01'), same[0]); j = int(np.argmax(p)); R.append((f, p[j], p[h], a[j], a[h], a.max()))
fam = np.array([r[0] for r in R]); pj, ph, aj, ah, top = np.array([r[1:] for r in R]).T; fs = list(dict.fromkeys(fam)); print('margin: mean AR all |', ' '.join(fs), '| kept HDBSCAN')
for b in (0, .02, .05, .1, .15, .2, .3, 9): v = np.where(pj > ph + b, aj, ah); print(f'{b:5.2f}: {v.mean():.3f} |', ' '.join(f'{v[fam == f].mean():.3f}' for f in fs), f'| {np.mean(pj <= ph + b):.2f}')
print('best of the two each time, with labels: %.3f' % np.maximum(aj, ah).mean(), '| HDBSCAN better by more than .1 on', int((ah > aj + .1).sum()), 'of', len(R), '; worse by more than .1 on', int((aj > ah + .1).sum()))
bad = ah > aj + .1; print('where HDBSCAN was better: judge gave its own pick %.2f and HDBSCAN %.2f; elsewhere %.2f and %.2f' % (pj[bad].mean(), ph[bad].mean(), pj[~bad].mean(), ph[~bad].mean()), '| by family', {f: int((bad & (fam == f)).sum()) for f in fs})
