"""The entropy ladder: join while the description gets shorter, then let the walker go slower. Card C40.   look75.py <part> <parts> [sets per kind]"""
import json, sys, time, numpy as np, worlds, worlds3
from answers import scaled, fill
from scipy.sparse import coo_matrix
from sklearn.cluster import KMeans, HDBSCAN
from sklearn.metrics import adjusted_rand_score as AR, silhouette_score
from sklearn.neighbors import NearestNeighbors
f = lambda x: x * np.log(np.maximum(x, 1e-300))
def graph(X, K=10):
    n = len(X); K = min(K, n - 1); d, j = NearestNeighbors(n_neighbors=K + 1).fit(X).kneighbors(X); s = np.maximum(d[:, -1], 1e-12); i = np.repeat(np.arange(n), K); j = j[:, 1:].ravel(); w = np.exp(-d[:, 1:].ravel() ** 2 / (s[i] * s[j])); A = coo_matrix((w, (i, j)), shape=(n, n)).tocsr(); return A.maximum(A.T).tolil()
def length(A, y, T=1.):      # slow definition, for the self-check
    A = A.tocoo(); m = A.data.sum(); k = y.max() + 1; p = np.bincount(A.row, A.data, len(y)) / m; q = T * np.bincount(y[A.row], A.data * (y[A.row] != y[A.col]), k) / m; P = np.bincount(y, p, k); return f(q.sum()) - 2 * f(q).sum() + f(q + P).sum() - f(p).sum()
def ladder(A, step=1.25, top=1000., log=None):
    """Rungs: (time, labels). The state is kept per group: visits p, exits q (at time 1), links to other groups."""
    n = A.shape[0]; C = A.tocoo(); m = C.data.sum(); L = [dict() for _ in range(n)]
    for i, j, v in zip(C.row, C.col, C.data):
        if i != j: L[i][j] = v / m
    p = np.bincount(C.row, C.data, n) / m; q = np.array([sum(l.values()) for l in L]); y = np.arange(n); alive = n; T = 1.; out = []; I, J = np.array([(i, j) for i in range(n) for j in L[i] if i < j]).reshape(-1, 2).T; W = np.array([L[i][j] for i, j in zip(I, J)])
    while True:
        while len(I):
            Q = q.sum(); a, b = T * q[I], T * q[J]; c = T * (q[I] + q[J] - 2 * W); d = f(np.maximum(T * Q - a - b + c, 0)) - f(T * Q) - 2 * (f(c) - f(a) - f(b)) + f(c + p[I] + p[J]) - f(a + p[I]) - f(b + p[J]); best = d.argmin()
            if d[best] >= -1e-12: break
            i, j = I[best], J[best]; log is not None and log.append((i, j, T)); q[i] = max(q[i] + q[j] - 2 * W[best], 0); p[i] += p[j]; q[j] = p[j] = 0; y[y == j] = i; alive -= 1
            I = np.where(I == j, i, I); J = np.where(J == j, i, J); lo, hi = np.minimum(I, J), np.maximum(I, J); near = (lo == i) | (hi == i); keep = ~near; o = lo[near] + hi[near] - i; u, x = np.unique(o, return_inverse=True); s = np.bincount(x, W[near], len(u)) if len(u) else np.zeros(0); s = s[u != i]; u = u[u != i]; I = np.r_[lo[keep], np.minimum(u, i)]; J = np.r_[hi[keep], np.maximum(u, i)]; W = np.r_[W[keep], s]
        z = np.unique(y, return_inverse=True)[1]
        if out and out[-1][2] == alive: out[-1][1] = T
        else: out.append([T, T, alive, z])
        if not len(I): out[-1][1] = top      # no links left: these groups stay for good
        if alive == 1 or not len(I) or T > top: return out
        T *= step
def answers(R, step=1.25, top=1000.):
    first = R[0][3]; many = [(np.log(r[1] / r[0] * step), r[3]) for r in R if r[2] > 1]; life, y = max(many, key=lambda v: v[0]) if many else (0, first); return first, (y if life >= np.log(2) else np.zeros(len(first), int)), life
def check():
    g = np.random.default_rng(0); X = np.r_[g.normal(size=(60, 2)), g.normal(size=(60, 2)) + [9, 0]]; A = graph(X); R = ladder(A); a = [length(A, r[3], r[1]) for r in R]; one, single = length(A, np.zeros(120, int), 1.), length(A, np.arange(120), 1.); print('all alone %.2f, first stop %.2f, one group %.2f' % (single, a[0] if R[0][1] == 1 else length(A, R[0][3], 1.), one), '| rungs', [r[2] for r in R]); assert length(A, R[0][3], 1.) < min(one, single); y = answers(R)[1]; assert AR(np.repeat([0, 1], 60), y) == 1
def one(fam, i):
    g = np.random.default_rng([7791, i, sum(map(ord, fam))]); W = worlds3 if fam in worlds3.TABLES else worlds
    for _ in range(60):
        X, y = W.make(fam, g)
        if len(X) <= 1500: break
    else: return None
    X = scaled(X); n = len(X); R = ladder(graph(X)); a, b, life = answers(R); h = fill(X, HDBSCAN(min_cluster_size=max(5, round(.01 * n)), copy=True).fit_predict(X)); K = [KMeans(k, n_init=3, random_state=0).fit_predict(X) for k in range(2, 21)]; km = max(K, key=lambda z: silhouette_score(X, z, sample_size=min(n, 800), random_state=0)); c = lambda z: int(z.max()) + 1
    return dict(name=fam, i=i, n=n, k=len(np.unique(y)), first=AR(y, a), stable=AR(y, b), rung=max(max(AR(y, r[3]) for r in R), AR(y, np.zeros(n))), hdb=AR(y, h), km=AR(y, km), groups=[c(a), c(b), c(h), c(km)], life=float(life))
if __name__ == '__main__':
    check(); p, q = int(sys.argv[1]), int(sys.argv[2]); m = int(sys.argv[3]) if len(sys.argv) > 3 else 10; t = time.time(); R = [r for f_, i in [(a, i) for a in (*worlds.FAMILIES, *worlds3.TABLES) for i in range(m)][p::q] if (r := one(f_, i))]; json.dump(R, open(f'results/ex/look75-{p}.json', 'w')); print('done', len(R), f'{time.time() - t:.0f} s')
