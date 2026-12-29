"""Tree builders. Each returns strength v[k] = how long (log scale) the grouping into k boxes lasts,
and cut(k) = the labels of that grouping."""
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster

KMAX = 32

def link(X, method):
    Z = linkage(X, method); h = np.maximum(Z[::-1, 2], 1e-12)      # h[0] = last merge (2->1)
    v = np.zeros(KMAX + 1); lh = np.log(h[:KMAX + 1])
    v[2:] = np.maximum(lh[:KMAX - 1] - lh[1:KMAX], 0)
    return v, lambda k: fcluster(Z, k, 'maxclust') - 1

def _lam(C):
    w, V = np.linalg.eigh(C); return w[..., -1], V[..., :, -1]

def anneal(X, method=None, cool=.9, iters=80, tol=1e-3):
    """Deterministic annealing (Rose 1998): start hot with one box; a box splits when T < 2*lambda_max."""
    n, d = X.shape; X = X - X.mean(0); x2 = (X ** 2).sum(1)
    Y = np.zeros((1, d)); p = np.ones(1); T = 2.02 * _lam(np.cov(X.T, bias=True).reshape(d, d))[0]
    start, labels, v = {1: np.log(T)}, {}, np.zeros(KMAX + 1); K = 1
    for _ in range(400):
        for i in range(iters):
            E = -(x2[:, None] - 2 * X @ Y.T + (Y ** 2).sum(1)) / T + np.log(p + 1e-300)
            E -= E.max(1, keepdims=True); R = np.exp(E); R /= R.sum(1, keepdims=True)
            p = R.mean(0); Yn = (R.T @ X) / (n * p[:, None] + 1e-300)
            move = np.abs(Yn - Y).max(); Y = Yn
            if move < tol * np.sqrt(T): break
        # merge boxes sitting on the same spot (weights AND memberships)
        D = ((Y[:, None] - Y[None]) ** 2).sum(2); own = np.arange(len(Y))
        for j in range(len(Y)):
            near = np.flatnonzero(D[j, :j] < .04 * T)
            if len(near): own[j] = own[near[0]]
        if len(np.unique(own)) < len(Y):
            M = (own[:, None] == np.unique(own)[None]).astype(float)
            R = R @ M; p = R.mean(0); Y = (R.T @ X) / (n * p[:, None] + 1e-300)
        if len(Y) > K:
            v[K] = start[K] - np.log(T); K = len(Y); start[K] = np.log(T)
            if K >= KMAX: break
        labels[K] = ((x2[:, None] - 2 * X @ Y.T + (Y ** 2).sum(1))).argmin(1)
        T *= cool
        W = R / (n * p); C = np.einsum('nk,ni,nj->kij', W, X, X) - Y[:, :, None] * Y[:, None, :]
        lam, vec = _lam(C); s = 2 * lam > T
        if s.any():
            e = .1 * np.sqrt(T) * vec[s]
            Y = np.vstack([Y[~s], Y[s] + e, Y[s] - e]); p = np.concatenate([p[~s], p[s] / 2, p[s] / 2])
    v[1] = 0
    return v, lambda k: labels[k]

def build(X, name): return anneal(X) if name == 'anneal' else link(X, name)
