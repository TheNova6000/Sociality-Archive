"""EX14, looked at AFTER the result (not a prediction): is highdim's fall caused by the path measure? Same small copies as P6 (a third of the training sets, 40 trees), three forest seeds.   after14.py"""
import json, numpy as np
from sklearn.ensemble import ExtraTreesRegressor
Z = dict(np.load('results/ex/kaggle-ex14-table.npz')); at = np.r_[0, np.cumsum(Z['rows'])]; col = Z['columns'].tolist(); S = [s.split('|') for s in Z['sets']]; F, ar = Z['F'], Z['ar']; drop = [c for c, n in enumerate(col) if 'path' in n]; k0 = np.round(np.exp(F[:, 0].astype(float))).astype(int)
for f in ('highdim', 'rings'):
    H = [i for i, s in enumerate(S) if s[0] == 'T' and s[1] == f]; W = {}
    for seed in (0, 1, 2):
        r = np.random.default_rng(seed + 1); I = [i for i, s in enumerate(S) if s[0] == 'T' and s[1] != f and r.random() < 1 / 3]; q = np.concatenate([np.arange(at[i], at[i + 1]) for i in I]); w = np.concatenate([np.full(Z['rows'][i], 1 / Z['rows'][i]) for i in I])
        for v, c in (('with', list(range(len(col)))), ('without', [c for c in range(len(col)) if c not in drop])):
            m = ExtraTreesRegressor(40, min_samples_leaf=5, max_features=.4, n_jobs=2, random_state=seed).fit(F[q][:, c], ar[q], sample_weight=w); b = [at[i] + int(np.argmax(m.predict(F[at[i]:at[i + 1]][:, c]))) for i in H]; W.setdefault(v, []).append([float(ar[x]) for x in b]); W.setdefault(v + ' one', []).append(sum(k0[x] == 1 and k0[at[i] + int(np.argmax(ar[at[i]:at[i + 1]]))] > 1 for x, i in zip(b, H)))
    d = np.mean(W['with'], 0) - np.mean(W['without'], 0); g = np.random.default_rng(0); print(f, 'with %.3f without %.3f' % (np.mean(W['with']), np.mean(W['without'])), 'difference %.3f (%.3f to %.3f)' % (d.mean(), *np.quantile(d[g.integers(0, len(d), (4000, len(d)))].mean(1), [.025, .975])), '| one instead of several, by seed: with', W['with one'], 'without', W['without one'], flush=True)
