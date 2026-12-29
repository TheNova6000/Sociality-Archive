"""Judge an answer by asking neighbouring small pieces of the data: one peak or two? Card C24.   Self-check: pairs.py
After UniForCE (Vardakas, Kalogeratos & Likas 2023): k-means pieces, dip test on neighbouring pairs. There the pairs BUILD an answer (uniforce below); here they JUDGE one:
fault = share of one-peak pairs (and pieces) the answer cuts + share of two-peak pairs it joins. 0 = no quarrel."""
import numpy as np
from sklearn.cluster import KMeans
from judges import dist, prim
import dip as H

def pieces(X, r, K=50, least=25):
    """k-means pieces of at least `least` points; smaller ones are given to the nearest remaining centre."""
    m = KMeans(max(2, min(K, len(X) // least)), n_init=1, random_state=int(r.integers(2 ** 31))).fit(X); C = m.cluster_centers_[np.bincount(m.labels_, minlength=m.n_clusters) >= least]
    if len(C) < 2: C = X[:1] if not len(C) else C
    p = np.argmin(((X[:, None] - C[None]) ** 2).sum(2), axis=1); return np.unique(p, return_inverse=True)[1]

class Ask:
    """Asks pairs of pieces "two peaks?" and remembers the answers. near: pairs with no third piece between them (relative neighbours; contains the shortest tree)."""
    def __init__(self, X, p, r):
        self.X, self.p, self.r, self.known = X, p, r, {}; self.k = k = p.max() + 1; self.C = np.array([X[p == i].mean(0) for i in range(k)]); D = self.D = dist(self.C); np.fill_diagonal(D, 0)
        self.near = [(i, j) for i in range(k) for j in range(i + 1, k) if not (np.maximum(D[i], D[j]) < D[i, j] * (1 - 1e-6)).any()]
    def two(self, i, j):
        i, j = int(min(i, j)), int(max(i, j))
        if (i, j) not in self.known: self.known[i, j] = H.pair(self.X[self.p == i], self.X[self.p == j], self.r)
        return self.known[i, j] >= .5
    def tree(self, S):
        """Shortest tree over the pieces S."""
        S = np.asarray(S); return [(int(S[int(a)]), int(S[int(b)])) for a, b, _ in prim(self.D[np.ix_(S, S)])] if len(S) > 1 else []

def uniforce(q):
    """Join one-peak pairs, nearest first (over neighbouring pairs only)."""
    g = np.arange(q.k)
    for i, j in sorted(q.near, key=lambda e: q.D[e]):
        if g[i] != g[j] and not q.two(i, j): g[g == g[j]] = g[i]
    return np.unique(g[q.p], return_inverse=True)[1]

def fault(y, q):
    """(cut, joined). cut: share of the pieces and one-peak neighbours that y cuts. joined: two-peak pairs on the shortest tree INSIDE each group of y, as a share of
    those on the shortest tree of all pieces. Asked inside each group, because the nearest way between two joined groups may lead through a third."""
    T = np.zeros((q.k, y.max() + 1)); np.add.at(T, (q.p, y), 1); top = T.argmax(1); inside = 1 - T.max(1) / T.sum(1); one = [top[i] != top[j] for i, j in q.near if not q.two(i, j)]
    J = sum(q.two(i, j) for g in np.unique(top) for i, j in q.tree(np.flatnonzero(top == g))); return float((inside.sum() + sum(one)) / (len(inside) + len(one))), J / max(sum(q.two(i, j) for i, j in q.tree(range(q.k))), 1)

if __name__ == '__main__':
    from sklearn.metrics import adjusted_rand_score as ar
    r = np.random.default_rng(5); y = np.repeat([0, 1, 2], 400); X = r.normal(size=(1200, 2)) + 12 * np.c_[y == 1, y == 2]; p = pieces(X, r); q = Ask(X, p, r); assert min(np.bincount(p)) >= 25 and ar(y, uniforce(q)) > .99
    f = {m: sum(fault(v, q)) for m, v in dict(true=y, coarse=(y > 0) + 0, fine=2 * y + (X[:, 0] > X[:, 0][y == 0].mean()), one=0 * y).items()}; assert f['true'] < .05 and min(f['coarse'], f['fine'], f['one']) > f['true'] + .1, f
    k = q.k; seen = {0}; G = set(q.near)                # the neighbours hang together
    while True:
        new = {j for a, b in G for i, j in ((a, b), (b, a)) if i in seen} - seen
        if not new: break
        seen |= new
    assert len(seen) == k; pieces(r.normal(size=(20, 2)), r); pieces(r.normal(size=(60, 2)), r); print('pairs: all checks pass', f)
