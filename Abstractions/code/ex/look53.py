"""Card C33, open question: do the 'full' mixtures already in our list get stuck from their usual start?   look53.py
Practice sets with several groups, up to 15 features, design seed 7777. Usual start against the best fit of five starts (as 'tied' in answers3.py). AR at the true number, best AR over all numbers, and the rise of the whole list. Explains, claims nothing."""
import time, numpy as np, worlds, worlds3, answers as Q, answers2 as Q2, answers3 as A3
from sklearn.cluster import KMeans; from sklearn.metrics import adjusted_rand_score as ar; from sklearn.mixture import GaussianMixture; from scipy.cluster.hierarchy import fcluster, linkage
def full(X, ks):
    n, d = X.shape; U, l, _ = np.linalg.svd(X - X.mean(0), full_matrices=False); q = l > 1e-6 * l[0]; W = U[:, q] * np.sqrt(n); T = [linkage(Z, 'ward') for Z in (X, W, U[:, q] * np.sqrt(l[q]))]; out = {}
    for k in ks:
        best = None
        for y in [KMeans(k, n_init=1, random_state=0).fit_predict(Z) for Z in (X, W)] + [fcluster(t, k, 'maxclust') - 1 for t in T]:
            c = np.bincount(y, minlength=k)
            if c.min() < 2: continue
            M = np.array([X[y == g].mean(0) for g in range(k)]); V = np.array([np.linalg.inv((X[y == g] - M[g]).T @ (X[y == g] - M[g]) / c[g] + 1e-2 * np.eye(d)) for g in range(k)])
            try: g = GaussianMixture(k, reg_covar=1e-4, max_iter=60, random_state=0, weights_init=c / n, means_init=M, precisions_init=(V + V.transpose(0, 2, 1)) / 2).fit(X)
            except (ValueError, np.linalg.LinAlgError): continue
            if best is None or g.lower_bound_ > best.lower_bound_: best = g
        if best is not None: out[k] = best
    return out
R = []
for W, f in [(worlds, f) for f in ('gauss', 'warp', 'tails', 'dense')] + [(worlds3, f) for f in worlds3.TABLES]:
    got = 0
    for i in range(12):
        X, y = W.make(f, np.random.default_rng([7777, i, 60 + worlds3.TABLES.index(f) if W is worlds3 else W.FAMILIES.index(f)])); X = Q.scaled(X); t = y > 0; k = len(set(y[t]))
        if k < 2 or k > 20 or X.shape[1] > 15 or len(X) > 1500 or got == 4: continue
        got += 1; P = Q2.propose(X)[0]; P = {a: P[c] for c, v in Q2.TWINS.items() for a in v}; ks = [q for q in Q.grid(len(X)) if q <= 20]; z = time.time(); N = {q: g.predict(X) for q, g in full(X, ks).items()}; z = time.time() - z; s = lambda p: ar(y[t], p[t])
        old = {q: s(P[f'full {q}']) for q in ks if f'full {q}' in P}; new = {q: s(p) for q, p in N.items()}; b = max(s(p) for p in P.values()); R.append((f, old.get(k, 0), new.get(k, 0), max(old.values()), max(new.values()), b, max(b, max(new.values())), z))
    v = np.array([r[1:] for r in R if r[0] == f])
    if len(v): print(f'{f:8s} {len(v)} true number: usual {v[:, 0].mean():.3f} five starts {v[:, 1].mean():.3f} | best number: {v[:, 2].mean():.3f} {v[:, 3].mean():.3f} | whole list: {v[:, 4].mean():.3f} {v[:, 5].mean():.3f} | {v[:, 6].mean():.1f} s', flush=True)
v = np.array([r[1:] for r in R]); g = np.random.default_rng(0); ci = lambda d: '%+.3f (%+.3f to %+.3f)' % (d.mean(), *np.quantile(d[g.integers(0, len(d), (4000, len(d)))].mean(1), [.025, .975])); print('ALL', len(v), '| true number', ci(v[:, 1] - v[:, 0]), '| best number', ci(v[:, 3] - v[:, 2]), '| whole list', ci(v[:, 5] - v[:, 4]))
