"""Merge many answers into one: evidence accumulation (Fred & Jain 2002, 2005). Card C22.   Self-check: evid.py
Every answer votes on every pair of points: same group or not. The share of votes is a new similarity; its tree is cut where the number of groups
lasts longest ("lifetime"). small=True is our repair: groups under `least` points do not count and join their most similar big group."""
import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.sparse import csr_matrix
from scipy.spatial.distance import squareform
from sklearn.cluster import KMeans

def kmeans_answers(X, M, r):
    """M runs of k-means from one random start each, k drawn between root(n)/2 and root(n) (rule A of Lourenco, Fred & Jain 2010)."""
    s = len(X) ** .5; return [KMeans(int(r.integers(max(2, int(s / 2)), max(3, int(s)) + 1)), init='random', n_init=1, random_state=int(r.integers(2**31))).fit_predict(X) for _ in range(M)]

def trust(P, theta=.4):
    """Per answer and group: exp(-disorder / (theta * M)), where disorder is how much the other answers split the group (Huang, Wang & Lai 2016)."""
    out = []
    for y in P:
        H = np.zeros(y.max() + 1)
        for q in P: T = np.zeros((y.max() + 1, q.max() + 1)); np.add.at(T, (y, q), 1); p = T / T.sum(1, keepdims=True); H -= np.where(p > 0, p * np.log2(np.maximum(p, 1e-300)), 0).sum(1)
        out.append(np.exp(-H / (theta * len(P))))
    return out

def votes(P, w=None):
    """n x n: share of the answers that put two points together. With w (from trust), votes count by weight, divided by
    the root of both points' own totals, so that points with the same votes everywhere have similarity 1 (our change: the paper's form leaves them apart, which only matters when k is not told)."""
    n = len(P[0]); C = np.zeros((n, n), np.float32); top = 0.
    k = np.cumsum([0] + [int(y.max()) + 1 for y in P]); col = np.concatenate([y + o for y, o in zip(P, k)]); v = np.concatenate([np.ones(n) if w is None else w[i][y] for i, y in enumerate(P)]); row = np.tile(np.arange(n), len(P))
    A = csr_matrix((np.sqrt(v), (row, col)), shape=(n, k[-1]), dtype=np.float32); C = (A @ A.T).toarray(); g = np.sqrt(C.diagonal()) if w is not None else np.full(n, len(P) ** .5, np.float32); C /= g[:, None]; C /= g[None]; return np.minimum(C, 1)

def tree(C, how): D = 1 - C; np.fill_diagonal(D, 0); return linkage(squareform(np.maximum(D, 0), checks=False).astype(float), how)

def cut(Z, C=None, least=1, share=.9):
    """The groups that last longest. least > 1: only groups of that size count, once they hold `share` of the points. One group is a possible answer: it lasts from the last join to distance 1."""
    n = len(Z) + 1; h = np.r_[Z[:, 2], max(1., Z[-1, 2])]; size = np.r_[np.ones(n), Z[:, 3]]; big = n if least <= 1 else 0; cover = n if least <= 1 else 0; k = np.zeros(n, int); ok = np.zeros(n, bool); k[0], ok[0] = big, least <= 1      # k[i]: groups after i joins
    for i, (a, b, _, s) in enumerate(Z):
        for q in (int(a), int(b)):
            if size[q] >= least: big -= 1; cover -= size[q]
        if s >= least: big += 1; cover += s
        k[i + 1] = big; ok[i + 1] = cover >= share * n
    low = np.r_[0, Z[:, 2]]; best, at, i = -1., n - 1, 0
    while i < n:                                                      # a run of joins that leave the number of counted groups the same
        j = i
        while j + 1 < n and k[j + 1] == k[i] and ok[j + 1] == ok[i]: j += 1
        life = h[j] - low[i]
        if ok[i] and life > best + 1e-9: best, at = life, j
        i = j + 1
    return groups(Z, at, C, least), best

def groups(Z, joins, C=None, least=1):
    n = len(Z) + 1; boss = np.arange(n + joins)
    for i in range(joins): boss[int(Z[i, 0])] = boss[int(Z[i, 1])] = n + i
    for i in range(n + joins - 1, -1, -1): boss[i] = boss[boss[i]]
    y = np.unique(boss[:n], return_inverse=True)[1]; c = np.bincount(y)
    if least > 1 and (c < least).any() and (c >= least).any():
        o = np.flatnonzero(c[y] < least); G = np.flatnonzero(c >= least); S = np.stack([C[np.ix_(o, y == g)].max(1) for g in G], 1); y = y.copy(); y[o] = G[S.argmax(1)]; y = np.unique(y, return_inverse=True)[1]
    return y

if __name__ == '__main__':
    from sklearn.metrics import adjusted_rand_score as ar
    r = np.random.default_rng(6); y = np.repeat(range(3), 80); X = r.normal(size=(240, 2)) * .5 + 8 * np.c_[y % 2, y // 2]; P = kmeans_answers(X, 60, r); C = votes(P)
    slow = np.mean([[[a == b for b in p] for a in p] for p in P[:4]], axis=0); assert np.allclose(votes(P[:4]), slow, atol=1e-5)
    for how in ('single', 'average'):
        Z = tree(C, how); assert ar(y, cut(Z)[0]) == 1, how
        from scipy.cluster.hierarchy import fcluster
        k = np.array([fcluster(Z, x, 'distance').max() for x in np.linspace(0, 1, 2001)]); assert abs(cut(Z)[1] - np.bincount(k).max() / 2001) < .002      # lifetime counted another way
    assert ar(y, cut(tree(C, 'single'), C, 5)[0]) == 1                # with average link the repair gives 14 groups here: true groups last only .11 of the scale
    same = [y, y, y, np.zeros(240, int)]; Z = tree(votes(same), 'average'); assert ar(y, cut(Z)[0]) == 1                                     # three against one
    w = trust([y, y, np.r_[y[40:], y[:40]]]); assert w[0].min() > w[2].min() and all((v > 0).all() and (v <= 1).all() for v in w); C = votes([y, y, np.r_[y[40:], y[:40]]], w); assert ar(y, cut(tree(C, 'average'))[0]) == 1
    Q = [r.integers(0, 3, 240) for _ in range(3)]; C = votes(Q, trust(Q)); atoms = np.unique(np.stack(Q), axis=1).shape[1]; assert C.min() >= 0 and cut(tree(C, 'average'))[0].max() + 1 <= atoms     # same votes, same group
    a = r.uniform(0, 2 * np.pi, 400); q = np.repeat([0, 1], 200); R = np.where(q, 3., 1) + r.normal(0, .08, 400); X = np.c_[R * np.cos(a), R * np.sin(a)]; P = kmeans_answers(X, 100, r); C = votes(P); assert ar(q, cut(tree(C, 'single'), C, 5)[0]) > .97
    P = kmeans_answers(r.uniform(size=(300, 2)), 100, r); C = votes(P); print('flat square: groups', cut(tree(C, 'single'), C, 5)[0].max() + 1, 'published', cut(tree(C, 'single'))[0].max() + 1)
    for X in (np.zeros((30, 2)) + r.normal(size=(30, 2)) * 1e-9, r.normal(size=(12, 2))): P = kmeans_answers(X, 10, r); C = votes(P); cut(tree(C, 'single'), C, 5)
    one = [np.zeros(20, int)] * 3; assert cut(tree(votes(one), 'average'))[0].max() == 0; print('evid: all checks pass')
