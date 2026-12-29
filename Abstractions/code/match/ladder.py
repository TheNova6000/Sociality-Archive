"""The entropy ladder of card C40 (look75.py), copied; new: `start`, a time below 1 for finer groups, and near(), the graph from a table of likenesses. Card C56.   Self-check: ladder.py"""
import numpy as np
from scipy.sparse import lil_matrix
f = lambda x: x * np.log(np.maximum(x, 1e-300))
def length(A, y, T=1.):      # slow definition, for the self-check
    A = A.tocoo(); m = A.data.sum(); k = y.max() + 1; p = np.bincount(A.row, A.data, len(y)) / m; q = T * np.bincount(y[A.row], A.data * (y[A.row] != y[A.col]), k) / m; P = np.bincount(y, p, k); return f(q.sum()) - 2 * f(q).sum() + f(q + P).sum() - f(p).sum()
def ladder(A, step=1.25, top=1000., log=None, start=1.):
    """Rungs: (time, labels). The state is kept per group: visits p, exits q (at time 1), links to other groups."""
    n = A.shape[0]; C = A.tocoo(); m = C.data.sum(); L = [dict() for _ in range(n)]
    for i, j, v in zip(C.row, C.col, C.data):
        if i != j: L[i][j] = v / m
    p = np.bincount(C.row, C.data, n) / m; q = np.array([sum(l.values()) for l in L]); y = np.arange(n); alive = n; T = start; out = []; I, J = np.array([(i, j) for i in range(n) for j in L[i] if i < j]).reshape(-1, 2).T; W = np.array([L[i][j] for i, j in zip(I, J)])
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
def near(S, k=10):
    """Each article linked to its k most alike, weight = likeness; articles like nobody stay alone"""
    n = len(S); S = S.copy(); np.fill_diagonal(S, 0); top = np.argpartition(-S, k, 1)[:, :k]; A = np.zeros_like(S); r = np.arange(n)[:, None]; A[r, top] = S[r, top]; return lil_matrix(np.maximum(A, A.T))
if __name__ == '__main__':
    g = np.random.default_rng(0); S = np.where(np.arange(40)[:, None] // 4 == np.arange(40)[None] // 4, .5, 0) + np.where(np.arange(40)[:, None] // 20 == np.arange(40)[None] // 20, .02, 0) * (g.random((40, 40)) < .5); S = np.maximum(S, S.T); S[39] = S[:, 39] = 0; R = ladder(near(S), start=.1); k = [r[2] for r in R]; assert 10 in k or 11 in k, k; print('ladder on a table of likenesses: groups on its rungs', k)
