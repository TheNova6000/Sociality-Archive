"""Lumbermark (Gagolewski 2026, arXiv 2604.07143, Algorithm 1), written from the paper. Card C18.   Self-check: lumber.py
Join the points by a minimum spanning tree on distances stretched in thin regions; ignore its leaves; cut the longest edge that leaves at
least s = f * n' / (groups after the cut) points on both sides; repeat. Every cut splits one group, so the answers are nested."""
import numpy as np
from judges import dist, prim

def tree(D, M=5):
    """Minimum spanning tree on max(d, core_i, core_j), core = distance to the M-th neighbour. Ties go to the closer pair."""
    D = D.astype(float); n = len(D); c = np.partition(D, min(M, n - 1), axis=1)[:, min(M, n - 1)]     # column 0 is the point itself
    R = np.maximum(np.maximum(D, c[:, None]), c[None]); R += 1e-9 * D; np.fill_diagonal(R, 0); return prim(R)

def cuts(E, kmax=60, f=.25):
    """The cut edges in order: list of (length, child end), and the rooted tree needed to read the groups off."""
    n = len(E) + 1; a = E[:, :2].astype(int); parent = np.full(n, -1); up = np.zeros(n); parent[a[:, 1]] = a[:, 0]; up[a[:, 1]] = E[:, 2]
    order = np.r_[a[0, 0], a[:, 1]]                                   # Prim adds a point only after its parent
    deg = np.bincount(a.ravel(), minlength=n); core = deg > 1 if n > 3 else np.ones(n, bool); size = core.astype(int); m = int(core.sum())
    for v in order[:0:-1]: size[parent[v]] += size[v]
    root = np.full(n, order[0]); can = core & (parent >= 0); can[can] &= core[parent[can]]; out = []
    while len(out) + 1 < kmax:
        s = f * m / (len(out) + 2); ok = can & (size >= s) & (size[root] - size >= s) & (size > 0) & (size[root] > size)
        if not ok.any(): break
        v = int(np.argmax(np.where(ok, up, -1))); out.append((float(up[v]), v)); can[v] = False; old = root[v]; u = parent[v]
        while True:
            size[u] -= size[v]
            if u == old: break
            u = parent[u]
        new = np.zeros(n, bool); new[v] = True
        for w in order:
            if w != v and root[w] == old and parent[w] >= 0 and new[parent[w]]: new[w] = True
        root[new] = v
    return out, parent, order

def groups(cut, parent, order, k):
    """Labels 0..k-1 after the first k - 1 cuts."""
    y = np.full(len(parent), -1); start = {order[0]: 0, **{v: i + 1 for i, (_, v) in enumerate(cut[:k - 1])}}
    for v in order: y[v] = start[v] if v in start else y[parent[v]]
    return y

def gap_k(cut):
    """The k whose last cut is longest compared with the next one; ties to the smaller k. 1 if nothing can be cut."""
    w = [c[0] for c in cut]
    return 1 if not w else 2 if len(w) == 1 else int(np.argmax([w[i] / max(w[i + 1], 1e-12) for i in range(len(w) - 1)])) + 2

if __name__ == '__main__':
    from sklearn.metrics import adjusted_rand_score as ar
    r = np.random.default_rng(1)
    def run(X, **q): c, p, o = cuts(tree(dist(X)), **q); return c, lambda k: groups(c, p, o, k)
    y = np.repeat(range(4), 100); c, g = run(r.normal(size=(400, 2)) + 15 * np.c_[y % 2, y // 2]); assert gap_k(c) == 4 and ar(y, g(4)) > .99, (gap_k(c), ar(y, g(4)))
    for k in range(2, len(c) + 1):                                    # nested, right number of groups, none under the smallest size
        a, b = g(k), g(k + 1); assert len(set(a)) == k and len(set(zip(a, b))) == k + 1
    a = r.uniform(0, 2 * np.pi, 600); y = np.repeat([0, 1], 300); R = np.where(y, 10, 3) + r.normal(0, .3, 600); c, g = run(np.c_[R * np.cos(a), R * np.sin(a)]); assert ar(y, g(2)) > .99 and gap_k(c) == 2
    y = np.r_[np.zeros(300, int), np.ones(60, int)]; c, g = run(r.normal(size=(360, 5)) + 12 * y[:, None]); assert ar(y, g(2)) > .98       # unequal sizes
    c, g = run(r.normal(size=(300, 2))); assert len(c) >= 1                # empty data: it still cuts
    for n in (4, 6, 12): c, g = run(r.normal(size=(n, 2))); g(1)
    c, g = run(np.zeros((40, 2))); assert len(g(len(c) + 1)) == 40        # all points equal
    # the first cut, found by trying every edge the slow way
    X = r.normal(size=(120, 2)); E = tree(dist(X)); c, _, _ = cuts(E); deg = np.bincount(E[:, :2].astype(int).ravel(), minlength=120); core = deg > 1; s = .25 * core.sum() / 2; best = -1
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    for i, (p, q, w) in enumerate(E):
        if core[int(p)] and core[int(q)]:
            F = np.delete(E, i, 0); lab = connected_components(coo_matrix((np.ones(len(F)), (F[:, 0].astype(int), F[:, 1].astype(int))), shape=(120, 120)), directed=False)[1]
            if min(np.bincount(lab[core], minlength=2)) >= s: best = max(best, w)
    assert abs(best - c[0][0]) < 1e-12; print('lumber: all checks pass')
