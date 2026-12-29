"""Blocks 2 to 5: vectors, time as rotation, navigation, levels. Card C55.   Self-check: space.py
vectors: normalised co-occurrence (Pij - PiPj) / mean(Pij, PiPj) of pieces in articles, top directions (2605.23821); an article = sum of its pieces, rare ones weighing more, common direction taken out, length 1.
rotate: each pair of directions turns with time at its own speed; speeds from a Cauchy law give e^(-hours/48) on average (2607.26369).
navigate: attention with nothing learned: every article moves to the mixture of all articles, shares exp(b * likeness); all move together (2512.01868). Written with the table of likenesses K, so any space will do. Groups: articles that ended in one place.
levels: the zooms where the grouping stays the same for longest."""
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import squareform
from sklearn.metrics import adjusted_rand_score as ARI
SHARP = np.geomspace(3, 300, 36); HEIGHT = np.geomspace(.03, .9, 36)
unit = lambda X: X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9)
def pieces_to_vectors(B, dims=300):
    """B: articles x pieces, counts (sparse). -> vector per piece"""
    from scipy.sparse.linalg import eigsh
    A = (B > 0).astype(np.float32); C = (A.T @ A).toarray(); np.fill_diagonal(C, 0); P = C / C.sum(); p = P.sum(1); Q = p[:, None] * p[None]; M = (P - Q) / np.maximum((P + Q) / 2, 1e-20); w, U = eigsh(M.astype(np.float32), k=min(dims, len(M) - 2), which='LA'); k = w > 0; o = np.argsort(-w[k]); return (U[:, k] * np.sqrt(w[k]))[:, o]
def mix(B, V, freq, a=1e-3): X = (B.multiply((a / (a + freq))[None]).tocsr() @ V); X = unit(X); u = np.linalg.svd(X[np.random.default_rng(0).permutation(len(X))[:3000]], full_matrices=False)[2][0]; return unit(X - np.outer(X @ u, u))
def rotate(X, h, width=48., seed=0): d = X.shape[1] // 2; w = np.random.default_rng(seed).standard_cauchy(d) / width; Z = (X[:, 0:2 * d:2] + 1j * X[:, 1:2 * d:2]) * np.exp(1j * h[:, None] * w[None]); return np.real(Z @ Z.conj().T)
def navigate(K, b, steps=25, near=.97):
    K = K.astype(np.float32); n = len(K); A = np.eye(n, dtype=np.float32); S = K / np.sqrt(np.outer(np.diag(K), np.diag(K)))
    for _ in range(steps):
        W = np.exp(b * (S - 1)); A = (W / W.sum(1, keepdims=True)) @ A; AK = A @ K; T = AK @ A.T; d = np.sqrt(np.maximum(np.diag(T), 1e-12)); N = T / d[:, None] / d[None]; A /= d[:, None]; stop = abs(N - S).max() < 1e-4; S = N
        if stop: break
    return connected_components(coo_matrix(S > near), False)[1]
def tree(K, cuts): t = linkage(squareform(np.clip(1 - K, 0, 2) * (1 - np.eye(len(K))), checks=False), 'average'); return [np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1] for c in cuts]
def levels(G, most=3, same=.9):
    """G: groupings from soft to sharp, evenly spaced zooms. -> places (middle of the longest stretches that keep the grouping), longest first; everything together and everything alone are no levels"""
    n = len(G[0]); ok = [1 < g.max() + 1 < .95 * n for g in G]; runs, a = [], 0
    for i in range(1, len(G) + 1):
        if i == len(G) or not (ok[i] and ok[a] and ARI(G[a], G[i]) >= same):
            if ok[a]: runs.append((i - a, a + (i - a) // 2))
            a = i
    return [m for _, m in sorted(runs, key=lambda r: (-r[0], r[1]))[:most]]
if __name__ == '__main__':
    g = np.random.default_rng(1); top = unit(g.normal(size=(4, 60))); st = np.repeat(np.arange(4), 30); ev = np.repeat(np.arange(12), 10); mid = unit(top[np.arange(12) // 3] + .55 * unit(g.normal(size=(12, 60)))); X = unit(mid[ev] + .25 * unit(g.normal(size=(120, 60)))); K = X @ X.T
    G = [navigate(K, b) for b in SHARP]; assert G[0].max() == 0; best = lambda y: max(ARI(y, p) for p in G); assert best(st) > .99 and best(ev) > .99, (best(st), best(ev), [p.max() + 1 for p in G]); L = [G[i] for i in levels(G)]; print('made-up stories and events: both found by zooming; levels found by themselves:', [int(p.max()) + 1 for p in L], 'groups over the zoom', [int(p.max()) + 1 for p in G])
    X = unit(g.normal(size=(200, 4000))); h = g.uniform(0, 100, 200); i, j = np.triu_indices(200, 1); Y = unit(X[:1] + .5 * X); print('rotation against exact fading, mean error with 4,000 and 300 directions: %.3f' % abs(rotate(Y, h) - Y @ Y.T * np.exp(-abs(h[:, None] - h[None]) / 48))[i, j].mean(), '%.3f' % (lambda Q: abs(rotate(Q, h) - Q @ Q.T * np.exp(-abs(h[:, None] - h[None]) / 48))[i, j].mean())(unit(Y[:, :300])))
