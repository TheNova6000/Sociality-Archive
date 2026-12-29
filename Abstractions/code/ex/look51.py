"""Card C36, a look on EX14's made-up sets only (no benchmark or real set is read): Bay's lab's re-ranker in our judge.   look51.py
A = our judge (each answer alone, predicts AR). B = same forest, target AR minus the best AR of the set. C = Bay's shape: A makes a shortlist of 12, a second forest compares two answers of one set at a time, most wins is picked.
The second forest learns only from shortlists made by a judge that had not seen that family. Six families left out in turn, a third of the training sets, 40 trees, two seeds. Explains, claims nothing."""
import sys, time, numpy as np
from sklearn.ensemble import ExtraTreesRegressor
Z = dict(np.load('results/ex/kaggle-ex14-table.npz')); at = np.r_[0, np.cumsum(Z['rows'])]; S = [s.split('|') for s in Z['sets']]; F, ar = Z['F'], Z['ar']; T = [i for i, s in enumerate(S) if s[0] == 'T']; col = Z['columns'].tolist(); about = [col.index(c) for c in ('log n', 'log d', 'dimension', 'best sil', 'best dunn', 'best dip', 'best agree', 'third longest edge', 'density spread', 'best path')]; M = 12; t0 = time.time()
rows = lambda I: np.concatenate([np.arange(at[i], at[i + 1]) for i in I]); per = lambda I: np.concatenate([np.full(Z['rows'][i], 1 / Z['rows'][i]) for i in I]); best = np.concatenate([np.full(Z['rows'][i], ar[at[i]:at[i + 1]].max()) for i in range(len(S))])
def fit(X, y, w, s): return ExtraTreesRegressor(40, min_samples_leaf=5, max_features=.4, n_jobs=2, random_state=s).fit(X, y, sample_weight=w)
def short(p): u = np.unique(np.round(p, 6), return_index=True)[1]; return u[np.argsort(-p[u])][:M]          # the M best different answers
def pairs(i, j, p): a, b = [v.ravel() for v in np.meshgrid(j, j, indexing='ij')]; k = a != b; a, b = a[k], b[k]; X = F[at[i]:at[i + 1]]; return a, b, np.c_[X[a] - X[b], p[a] - p[b], np.maximum(p[a], p[b]), X[a][:, about]]
R = []
for seed in (0, 1):
    for f in ('rings', 'curves', 'boxes', 'scene', 'warp', 'gauss'):
        r = np.random.default_rng(seed + 1); I = [i for i in T if S[i][1] != f and r.random() < 1 / 3]; q, w = rows(I), per(I); A, B = fit(F[q], ar[q], w, seed), fit(F[q], (ar - best)[q], w, seed); fam = sorted({S[i][1] for i in I}); X, y, W = [], [], []
        for part in (fam[::3], fam[1::3], fam[2::3]):
            J = [i for i in I if S[i][1] not in part]; m = fit(F[rows(J)], ar[rows(J)], per(J), seed)
            for i in [i for i in I if S[i][1] in part]:
                p = m.predict(F[at[i]:at[i + 1]]); a, b, x = pairs(i, short(p), p)
                if len(a): v = ar[at[i]:at[i + 1]]; X.append(x); y.append(v[a] - v[b]); W.append(np.full(len(a), 1 / len(a)))
        C = fit(np.concatenate(X), np.concatenate(y), np.concatenate(W), seed)
        for i in [i for i in T if S[i][1] == f]:
            v = ar[at[i]:at[i + 1]]; p = A.predict(F[at[i]:at[i + 1]]); j = short(p); a, b, x = pairs(i, j, p); c = j[0]
            if len(a): d = C.predict(x); g = np.bincount(a, d, len(v)); c = j[np.argmax(g[j])]
            R.append((seed, f, i, v[np.argmax(p)], v[np.argmax(B.predict(F[at[i]:at[i + 1]]))], v[c], v[j].max(), v.max()))
        print(seed, f, f'{time.time() - t0:.0f} s', flush=True)
fam = np.array([r[1] for r in R]); sd = np.array([r[0] for r in R]); V = np.array([r[3:] for r in R]); fs = list(dict.fromkeys(fam)); print('mean AR | all | seed 0, seed 1 |', ' '.join(fs))
for h, n in enumerate(('A each answer alone', 'B loss against the best', 'C compare in pairs', 'best of the 12, labels', 'best of all, labels')): print(f'{n:24s} {V[:, h].mean():.3f} | {V[sd == 0, h].mean():.3f} {V[sd == 1, h].mean():.3f} |', ' '.join(f'{V[fam == f, h].mean():.3f}' for f in fs))
g = np.random.default_rng(0)
for h, n in ((1, 'B - A'), (2, 'C - A')): d = (V[sd == 0, h] - V[sd == 0, 0] + V[sd == 1, h] - V[sd == 1, 0]) / 2; b = [d[g.integers(0, len(d), len(d))].mean() for _ in range(2000)]; print(n, f'{d.mean():+.4f}, 95% {np.percentile(b, 2.5):+.4f} to {np.percentile(b, 97.5):+.4f}')
