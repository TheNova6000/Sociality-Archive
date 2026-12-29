"""Card C33, 4d: the five starts of the 'full' mixtures made faster.   look54.py
slow = 60 rounds from each start (look53). fast = 8 rounds from each start, only the best goes on to 60; at most 12 groups; at most 1,500 points to fit. Fresh practice sets (seed 7778). Best AR of the whole list with each, and seconds."""
import time, numpy as np, worlds, worlds3, answers as Q, answers2 as Q2
from sklearn.cluster import KMeans; from sklearn.metrics import adjusted_rand_score as ar; from sklearn.mixture import GaussianMixture; from scipy.cluster.hierarchy import fcluster, linkage
def full(X, ks, first=8):
    n, d = X.shape; U, l, _ = np.linalg.svd(X - X.mean(0), full_matrices=False); q = l > 1e-6 * l[0]; W = U[:, q] * np.sqrt(n); T = [linkage(Z, 'ward') for Z in (X, W, U[:, q] * np.sqrt(l[q]))]; out = {}
    def go(k, w, M, V, it): return GaussianMixture(k, reg_covar=1e-4, max_iter=it, random_state=0, weights_init=w, means_init=M, precisions_init=(V + V.transpose(0, 2, 1)) / 2).fit(X)
    for k in ks:
        best = None
        for y in [KMeans(k, n_init=1, random_state=0).fit_predict(Z) for Z in (X, W)] + [fcluster(t, k, 'maxclust') - 1 for t in T]:
            c = np.bincount(y, minlength=k)
            if c.min() < 2: continue
            M = np.array([X[y == g].mean(0) for g in range(k)]); V = np.array([np.linalg.inv((X[y == g] - M[g]).T @ (X[y == g] - M[g]) / c[g] + 1e-2 * np.eye(d)) for g in range(k)])
            try: g = go(k, c / n, M, V, first)
            except (ValueError, np.linalg.LinAlgError): continue
            if best is None or g.lower_bound_ > best.lower_bound_: best = g
        if best is None: continue
        if first < 60 and not best.converged_:
            try: best = go(k, best.weights_ / best.weights_.sum(), best.means_, best.precisions_, 60)
            except (ValueError, np.linalg.LinAlgError): pass
        out[k] = best
    return out
if __name__ == '__main__':
    R = []
    for W, f in [(worlds, f) for f in ('gauss', 'warp', 'tails', 'dense')] + [(worlds3, f) for f in worlds3.TABLES]:
        got = 0
        for i in range(12):
            X, y = W.make(f, np.random.default_rng([7778, i, 60 + worlds3.TABLES.index(f) if W is worlds3 else W.FAMILIES.index(f)])); X = Q.scaled(X); t = y > 0; k = len(set(y[t])); n = len(X)
            if k < 2 or X.shape[1] > 15 or n > 2000 or got == 4: continue
            got += 1; b = max(ar(y[t], p[t]) for p in Q2.propose(X)[0].values()); s = np.sort(np.random.default_rng(0).choice(n, min(n, 1500), replace=False)); ks = Q.grid(n); z = time.time(); A = full(X, [q for q in ks if q <= 20], 60); z1 = time.time(); B = full(X[s], [q for q in ks if q <= 12]); z2 = time.time(); m = lambda D: max(b, max(ar(y[t], g.predict(X)[t]) for g in D.values())); R.append((f, b, m(A), m(B), z1 - z, z2 - z1))
        v = np.array([r[1:] for r in R if r[0] == f])
        if len(v): print(f'{f:8s} {len(v)} list now {v[:, 0].mean():.3f} slow {v[:, 1].mean():.3f} fast {v[:, 2].mean():.3f} | {v[:, 3].mean():.1f} s, {v[:, 4].mean():.1f} s', flush=True)
    v = np.array([r[1:] for r in R]); g = np.random.default_rng(0); ci = lambda d: '%+.4f (%+.4f to %+.4f)' % (d.mean(), *np.quantile(d[g.integers(0, len(d), (4000, len(d)))].mean(1), [.025, .975])); print('ALL', len(v), 'rise: slow', ci(v[:, 1] - v[:, 0]), '| fast', ci(v[:, 2] - v[:, 0]), '| s', v[:, 3].mean().round(1), v[:, 4].mean().round(1))
