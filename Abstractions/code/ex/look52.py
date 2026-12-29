"""Card C36, a look on EX14's made-up sets only: why does a short list of 12 lose .078 even with a perfect choice?   look52.py
The judge of look51 (40 trees, a third of the training sets, six families left out, seed 0). Lists: the M best; at most c answers with (nearly) the same number of groups; at most c per kind of method; both. Best answer in the list, with labels. Explains, claims nothing."""
import time, numpy as np
from sklearn.ensemble import ExtraTreesRegressor
Z = np.load('results/ex/kaggle-ex14-table.npz'); Z = {k: Z[k] for k in Z.files}; at = np.r_[0, np.cumsum(Z['rows'])]; S = [s.split('|') for s in Z['sets']]; F, ar, names = Z['F'], Z['ar'], Z['names']; T = [i for i, s in enumerate(S) if s[0] == 'T']; t0 = time.time()
rows = lambda I: np.concatenate([np.arange(at[i], at[i + 1]) for i in I])
def pick(o, keys, M, c):
    """The best M answers, but never more than c with the same key."""
    n, out = {}, []
    for j in o:
        if all(n.get(q[j], 0) < c for q in keys):
            out.append(j)
            for q in keys: n[q[j]] = n.get(q[j], 0) + 1
            if len(out) == M: break
    return out
R, same, kinds = {}, [], []
for f in ('rings', 'curves', 'boxes', 'scene', 'warp', 'gauss'):
    r = np.random.default_rng(1); I = [i for i in T if S[i][1] != f and r.random() < 1 / 3]; q = rows(I); m = ExtraTreesRegressor(40, min_samples_leaf=5, max_features=.4, n_jobs=2, random_state=0).fit(F[q], ar[q], sample_weight=np.concatenate([np.full(Z['rows'][i], 1 / Z['rows'][i]) for i in I]))
    for i in [i for i in T if S[i][1] == f]:
        v = ar[at[i]:at[i + 1]]; p = m.predict(F[at[i]:at[i + 1]]); u = np.unique(np.round(p, 6), return_index=True)[1]; o = u[np.argsort(-p[u])]; k = np.round(np.exp(F[at[i]:at[i + 1], 0])).astype(int); g = [('k', min(x, 16 + (x - 16) // 4)) for x in k]; h = [('m', a.split()[0]) for a in names[at[i]:at[i + 1]]]
        L = {f'top {M}': o[:M] for M in (1, 6, 12, 24, 48)}
        for M in (12, 24): L[f'{M}, 2 per number'] = pick(o, [g], M, 2); L[f'{M}, 1 per number'] = pick(o, [g], M, 1); L[f'{M}, 2 per method'] = pick(o, [h], M, 2); L[f'{M}, 1 per number and method'] = pick(o, [[(a, b) for a, b in zip(g, h)]], M, 1)
        L['all'] = np.arange(len(v)); [R.setdefault(a, []).append((f, v[list(j)].max())) for a, j in L.items()]; same.append(len({k[j] for j in o[:12]})); kinds.append(len({h[j] for j in o[:12]}))
    print(f, f'{time.time() - t0:.0f} s', flush=True)
fs = list(dict.fromkeys(a for a, _ in R['all'])); print('best answer in the list, with labels | mean |', ' '.join(fs))
for a, v in R.items(): print(f'{a:28s} {np.mean([x for _, x in v]):.3f} |', ' '.join(f'{np.mean([x for g, x in v if g == f]):.3f}' for f in fs))
print('in the 12 best: different numbers of groups, median', np.median(same), '| kinds of method, median', np.median(kinds))
