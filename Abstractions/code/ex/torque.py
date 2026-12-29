"""Torque Clustering's tree (Yang & Lin 2020, arXiv 2004.13160), written from the paper, without its stopping rule (card C34).
Every group joins its nearest group if that one is at least as heavy; each join is marked size x size x distance squared; for k groups the k-1 largest marks are undone.   torque.py = self-check on toy data"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

def cosine(X):
    Z = X - X.mean(0); l = np.linalg.norm(Z, axis=1, keepdims=True); Z = np.divide(Z, l, out=np.zeros_like(Z), where=l > 1e-12); return np.clip(1 - Z @ Z.T, 0, 2)

def joins(D):
    """D: distances between points. Returns the n-1 joins (point, point, mark). Distance between groups = closest pair."""
    n = len(D); W = np.array(D, float); np.fill_diagonal(W, np.inf); mass = np.ones(n); rep = np.arange(n); out = []
    while len(mass) > 1:
        m = len(mass); near = W.argmin(1); up = np.arange(m)
        def root(i):
            while up[i] != i: up[i] = up[up[i]]; i = up[i]
            return i
        for i in np.argsort(W[np.arange(m), near], kind='stable'):
            j = near[i]; a, b = root(i), root(j)
            if mass[i] <= mass[j] and a != b: up[a] = b; out.append((rep[i], rep[j], mass[i] * mass[j] * W[i, j] ** 2))      # a != b: a pair or a ring of equals gives no second join
        g = np.unique([root(i) for i in range(m)], return_inverse=True)[1]; o = np.argsort(g, kind='stable'); s = np.flatnonzero(np.r_[True, np.diff(g[o]) > 0])
        W = np.minimum.reduceat(np.minimum.reduceat(W[np.ix_(o, o)], s, 0), s, 1); np.fill_diagonal(W, np.inf); mass = np.add.reduceat(mass[o], s); rep = rep[o][s]
    return np.array(out)

def cuts(J, ks):
    n = len(J) + 1; o = np.argsort(-J[:, 2], kind='stable'); a, b = J[:, 0].astype(int), J[:, 1].astype(int)
    return {k: connected_components(coo_matrix((np.ones(n - k), (a[o[k - 1:]], b[o[k - 1:]])), (n, n)), directed=False)[1] for k in ks if k <= n}

if __name__ == '__main__':
    import time
    from scipy.spatial.distance import cdist
    from sklearn.metrics import adjusted_rand_score as ar
    r = np.random.default_rng(0); d = lambda X: cdist(X, X); three = lambda m: (np.concatenate([r.normal(c, 1, (m, 2)) for c in ((0, 0), (12, 0), (0, 12))]), np.repeat([0, 1, 2], m))
    J = joins(d(np.array([[0.], [1.]]))); print('two equal points: one join', len(J) == 1)
    X, y = three(100); J = joins(d(X)); C = cuts(J, range(1, 11)); print('n-1 joins', len(J) == 299, '| k groups for each k', all(len(np.unique(C[k])) == k for k in C), '| nested', all(len(np.unique(C[k] * 1000 + C[k + 1])) == k + 1 for k in range(1, 10)), '| three clouds AR %.2f' % ar(y, C[3]))
    G = np.array([(i, j) for i in range(12) for j in range(12)], float); print('grid, all distances equal: joins', len(joins(d(G))) == 143, '| groups', all(len(np.unique(p)) == k for k, p in cuts(joins(d(G)), range(1, 9)).items()))
    R = np.repeat(X[::3], 3, 0); p = r.permutation(300); print('repeated rows, k = 3: shuffled against not, AR %.2f' % ar(cuts(joins(d(R)), [3])[3][p], cuts(joins(d(R[p])), [3])[3]))
    for far in (30, 100, 1000): F = np.r_[X, [[far, far]]]; q = cuts(joins(d(F)), [3, 4]); print(f'one far point at {far}: k = 3 AR on the clouds %.2f, k = 4 %.2f, groups of one at k = 3: %d' % (ar(y, q[3][:300]), ar(y, q[4][:300]), (np.bincount(q[3]) == 1).sum()))
    Z = X.copy(); Z[0] = Z.mean(0); D = cosine(Z); print('cosine: finite', np.isfinite(D).all(), '| symmetric', np.allclose(D, D.T), '| joins', len(joins(D)) == 299)
    for n in (1000, 3000): X = r.normal(size=(n, 5)); D = d(X); t = time.process_time(); joins(D); print(f'{n} points: {time.process_time() - t:.1f} s')
