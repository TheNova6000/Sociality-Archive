"""Four more kinds of answers for tables (cards C33, C34). They see no labels.   Self-check, times and a first look: answers3.py [sets per kind of table]
tied: Gaussian mixture, one shape shared by all groups; five starts, the best fit is kept (after Scrucca & Raftery, arXiv 1507.07114: hierarchical starts on transformed data). weights: SHARK (arXiv 2508.07952): k-means where a column counts by 1 / its spread inside the groups; the same as pooled scaling repeated until nothing changes.
kernel: kernel PCA (rbf, gamma 1/d, max(k-1, 2) directions), then Ward (arXiv 2604.22099). torque, torcos: Torque's tree (torque.py), straight and cosine distance."""
import numpy as np, warnings
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.cluster import KMeans, kmeans_plusplus
from sklearn.decomposition import KernelPCA
from sklearn.mixture import GaussianMixture
import torque
KINDS = ('tied', 'weights', 'kernel', 'torque', 'torcos')
warnings.filterwarnings('ignore')

def weighted(X, k, starts=3, rounds=100):
    """Lowest cost of a few starts. A column's inside spread is not let below 1/1000 of its whole spread: a column of few values could otherwise take all the weight."""
    n, d = X.shape; low = 1e-3 * ((X - X.mean(0)) ** 2).sum(0) + 1e-12; best = (np.inf, None, None)
    for s in range(starts):
        w = np.full(d, 1 / d); C = kmeans_plusplus(X, k, random_state=s)[0]; y = None
        for _ in range(rounds):
            A, B = X * np.sqrt(w), C * np.sqrt(w); z = ((B ** 2).sum(1) - 2 * A @ B.T).argmin(1)
            if y is not None and (z == y).all(): break
            y = z; c = np.bincount(y, minlength=k); M = np.zeros_like(C); np.add.at(M, y, X); C = np.where(c[:, None] > 0, M / np.maximum(c, 1)[:, None], C); f = np.maximum(((X - C[y]) ** 2).sum(0), low); w = (1 / f) / (1 / f).sum()
        cost = d / (1 / f).sum()
        if cost < best[0]: best = (cost, y, w)
    return best[1], best[2]

def tied(X, ks):
    """One start stuck in a poor fit in 4 of 10 easy toy sets, so: k-means and Ward on the data, on the data made round (white), and Ward on the data made half round."""
    n, d = X.shape; U, l, _ = np.linalg.svd(X - X.mean(0), full_matrices=False); q = l > 1e-6 * l[0]; W = U[:, q] * np.sqrt(n); T = [linkage(Z, 'ward') for Z in (X, W, U[:, q] * np.sqrt(l[q]))]; out = {}
    for k in ks:
        best = None
        for y in [KMeans(k, n_init=1, random_state=0).fit_predict(Z) for Z in (X, W)] + [fcluster(t, k, 'maxclust') - 1 for t in T]:
            c = np.bincount(y, minlength=k)
            if c.min() == 0: continue
            M = np.zeros((k, d)); np.add.at(M, y, X); M /= c[:, None]; R = X - M[y]
            try: g = GaussianMixture(k, covariance_type='tied', reg_covar=1e-4, max_iter=60, random_state=0, weights_init=c / n, means_init=M, precisions_init=np.linalg.inv(R.T @ R / n + 1e-4 * np.eye(d))).fit(X)
            except (ValueError, np.linalg.LinAlgError): continue
            if best is None or g.lower_bound_ > best.lower_bound_: best = g
        if best is not None: out[k] = best
    return out

def extra(X, D, ks, kinds=KINDS, seed=0):
    n, d = X.shape; P = {}; s = np.sort(np.random.default_rng(seed).choice(n, min(n, 2500), replace=False))
    if 'tied' in kinds:
        P.update({f'tied {k}': g.predict(X) for k, g in tied(X[s], [k for k in ks if k <= 20]).items()})
    if 'weights' in kinds and d > 1: P.update({f'weights {k}': weighted(X, k)[0] for k in ks if k <= 30})
    if 'kernel' in kinds:
        V = KernelPCA(min(max(ks[-1] - 1, 2), len(s) - 1), kernel='rbf', gamma=1 / d, eigen_solver='arpack', random_state=0).fit(X[s]).transform(X)
        for k in ks: P[f'kernel {k}'] = fcluster(linkage(V[:, :max(k - 1, 2)], 'ward'), k, 'maxclust')
    if 'torque' in kinds: P.update({f'torque {k}': p for k, p in torque.cuts(torque.joins(D), ks).items()})
    if 'torcos' in kinds and d > 3: P.update({f'torcos {k}': p for k, p in torque.cuts(torque.joins(torque.cosine(X)), ks).items()})
    return P

if __name__ == '__main__':
    import sys, time, worlds3
    from sklearn.metrics import adjusted_rand_score as ar
    import answers as Q, answers2 as Q2
    r = np.random.default_rng(0); y = np.repeat(range(3), 150)
    X = np.c_[r.normal(size=(450, 2)) + 5 * np.c_[y == 1, y == 2], r.normal(size=(450, 12))]; X = Q.scaled(X); p, w = weighted(X, 3); print('useless columns: AR %.2f, k-means %.2f' % (ar(y, p), ar(y, Q.KMeans(3, n_init=3, random_state=0).fit_predict(X))), '| weight on the two real columns %.2f' % w[:2].sum()); assert w[:2].min() > w[2:].max()
    q = ((X - np.array([X[p == g].mean(0) for g in p])) ** 2).sum(0); assert np.allclose(w, (1 / q) / (1 / q).sum(), rtol=1e-6); print('weights = 1 / spread inside groups: yes')
    S = np.array([[4, 3.8], [3.8, 4]]); X = r.multivariate_normal([0, 0], S, 450) + 2.2 * np.c_[y == 1, y == 2] - 2.2 * np.c_[y == 2, y == 1]; Z = Q.scaled(X); print('long groups of one shape: tied AR %.2f' % ar(y, extra(Z, None, [3], ('tied',))['tied 3']))
    m = int(sys.argv[1]) if len(sys.argv) > 1 else 0; T = {k: 0. for k in KINDS}; R = []
    for f in worlds3.TABLES:
        for i in range(m):
            X, y = worlds3.make(f, np.random.default_rng([7777, i, 60 + worlds3.TABLES.index(f)])); X = Q.scaled(X); P, D, *_ = Q2.propose(X); old = max(ar(y, p) for p in P.values()); ks = Q.grid(len(X)); row = {}
            for k in KINDS:
                t = time.time(); N = extra(X, D, ks, (k,)); T[k] += time.time() - t; assert all(len(p) == len(X) for p in N.values()); row[k] = max([ar(y, p) for p in N.values()] or [0])
            if y.max() > 1: R.append((f, old, *[row[k] for k in KINDS]))
        v = np.array([r[1:] for r in R if r[0] == f])
        if len(v): print(f'{f:8s} {len(v):3d} best now {v[:, 0].mean():.3f} | rise with', ' '.join(f'{k} {np.maximum(v[:, j + 1] - v[:, 0], 0).mean():+.3f}' for j, k in enumerate(KINDS)), '| alone', ' '.join(f'{v[:, j + 1].mean():.3f}' for j in range(len(KINDS))), flush=True)
    if m:
        v = np.array([r[1:] for r in R]); g = np.random.default_rng(0); print('ALL', len(v), f'best now {v[:, 0].mean():.3f}')
        for j, k in enumerate(KINDS + ('all together',)): u = np.maximum((v[:, j + 1] if j < len(KINDS) else v[:, 1:].max(1)) - v[:, 0], 0); b = u[g.integers(0, len(u), (4000, len(u)))].mean(1); print(f'{k:12s} rise {u.mean():+.4f} ({np.quantile(b, .025):.4f} to {np.quantile(b, .975):.4f})', f'| {T[k] / 5 / m:.1f} s per set' if k in T else '')
