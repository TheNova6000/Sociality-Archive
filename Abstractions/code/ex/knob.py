"""Cut fine, then join by overlap: our own version of KNOB-SynC (Almodovar-Rivera & Maitra, arXiv 1805.09505), written from the paper (card C31).   Self-check: knob.py
knob(X) -> labels 0.., dict(pieces, groups, kappa, joins, how)."""
import warnings
import numpy as np
from scipy.special import gammaln
from scipy.stats import norm
from sklearn.cluster import KMeans
KAPPA = (1, 2, 3, 4, 5, np.inf)

def prepared(X):
    """Their rule: features are scaled only when the widest is more than 4 times the narrowest."""
    X = X[:, X.std(0) > 0]; X = X - X.mean(0); s = X.std(0); return X / s if s.max() > 4 * s.min() else X / s.max()

def pieces(X, seed=0, starts=None, most=None):
    """k-means for every K; K by the jump statistic (power p/2), or by Krzanowski-Lai when n < p^2."""
    n, p = X.shape; m = min(most or max(int(np.sqrt(n)), 50), n // 10, len(np.unique(X, axis=0)) - 1); starts = starts or int(np.clip(30000 / n, 10, 100))      # paper: n K p starts; with 10 starts on 300 points the statistic picked 45 pieces for 3 blobs, with 100 it picked 3 (tryknob.py). n // 10: at least 10 points per piece on average, our addition
    F = [KMeans(k, n_init=starts, random_state=seed).fit(X) for k in range(1, m + 1)]; W = np.array([f.inertia_ for f in F]); K = np.arange(1, m + 1)
    if n < p * p:
        d = (K[:-1]) ** (2 / p) * W[:-1] - K[1:] ** (2 / p) * W[1:]; k = 2 + int(np.argmax(np.abs(d[:-1] / d[1:])))
    else: l = -(p / 2) * np.log(W / (n * p)); l -= l.max(); j = np.diff(np.r_[0., np.exp(l)]); k = 1 + int(np.argmax(j))
    return F[k - 1].labels_, F[k - 1].cluster_centers_

def width(Y):
    """Bandwidth of the smoothed distribution, starting from a gamma density with the mean and variance of Y."""
    t, q = Y.mean() ** 2 / Y.var(), Y.var() / Y.mean(); t = max(t, 1.05)
    l = (2 * t + 1) * np.log(2) + 3.5 * np.log(q) + np.log(2 * t - 1) + gammaln(t - .5) + gammaln(t) - .5 * np.log(np.pi) - np.log((6 * t - 4) * (t - 1)) - gammaln(2 * t); return np.exp(.4 * l) * len(Y) ** -.4

def smooth(Y, grid=2000):
    """Smoothed share of distances below y (reciprocal inverse Gaussian kernel), as a function; computed on a grid and read off by straight lines."""
    Y = np.maximum(Y, 1e-9 * Y.max()); b = width(Y); g = np.linspace(0, Y.max() * 1.5 + 10 * b, grid); s = np.sqrt(Y * b); H = np.zeros(grid)
    for i in range(0, len(Y), 500): y, w = Y[i:i + 500], s[i:i + 500]; H += (norm.cdf((y + b) / w) - norm.cdf((y - (g[:, None] - b)) / w)).sum(1)
    return lambda d: np.interp(d, g, np.clip(H / len(Y), 0, 1))

def overlap(D, z, G, H):
    """Matrix of overlaps between groups G (lists of pieces). D: distances of points to all centres; z: piece of each point."""
    k = len(G); O = np.eye(k); near = np.stack([D[:, g].min(1) for g in G], 1); at = [np.isin(z, g) for g in G]
    P = np.stack([(1 - H(near[a]).mean(0)) ** len(g) for a, g in zip(at, G)]); O = P + P.T; np.fill_diagonal(O, 1); return O

def total(O): return 0. if len(O) == 1 else float((np.linalg.eigvalsh(O)[-1] - 1) / (len(O) - 1))

def join(D, z, H, kappa):
    G = [[i] for i in range(D.shape[1])]; O = overlap(D, z, G, H); t = total(O); path = [(len(G), t)]
    while len(G) > 1 and t >= 1e-5:
        o = O - np.eye(len(O)); top = o.max()
        if abs(t - top) < 1e-5 and len(G) > 2: break
        A = (o >= top - 1e-12) | (o > kappa * t); part = list(range(len(G)))
        def root(i):
            while part[i] != i: i = part[i]
            return i
        for i, j in np.argwhere(np.triu(A, 1)): a, b = root(i), root(j); part[max(a, b)] = min(a, b)
        new = {}; [new.setdefault(root(i), []).extend(g) for i, g in enumerate(G)]; N = list(new.values())
        if len(N) == 1: break                                         # everything would melt into one: decided in knob(), not here
        O2 = overlap(D, z, N, H); t2 = total(O2)
        if t2 > t - 1e-5: break
        G, O, t = N, O2, t2; path.append((len(G), t))
    return G, O, t, path

def knob(X, seed=0, starts=None, most=None, one=.5, given=None):
    """one: two last groups with an overlap of at least this are called one group (our addition; the paper does not say)."""
    X = prepared(np.asarray(X, float)); z, C = given or pieces(X, seed, starts, most); n = len(X)
    if len(C) == 1: return np.zeros(n, int), dict(pieces=1, groups=1, kappa=None, joins=[], how='k-means said one')
    D = np.sqrt(np.maximum((X ** 2).sum(1)[:, None] + (C ** 2).sum(1) - 2 * X @ C.T, 0)); H = smooth(D[np.arange(n), z]); best = None
    for k in KAPPA:
        r = join(D, z, H, k)
        if best is None or r[2] < best[0][2] - 1e-12: best = r, k
    (G, O, t, path), k = best; how = 'joined'
    if len(G) == 2 and O[0, 1] >= one: G = [G[0] + G[1]]; how = 'last two not separate'
    m = np.zeros(len(C), int)
    for i, g in enumerate(G): m[g] = i
    return m[z], dict(pieces=len(C), groups=len(G), kappa=float(k), total=t, joins=path, how=how)

def tree(X, K=None, seed=0):
    """Second version (ours): k-means pieces and the tree of their strongest overlaps. No power for large groups: two groups overlap as much as their two closest pieces. Returns piece of each point and edges (overlap, a, b), strongest first."""
    from scipy.sparse.csgraph import minimum_spanning_tree
    X = prepared(np.asarray(X, float)); n = len(X); K = K or int(np.clip(n // 15, 2, 50)); m = KMeans(K, n_init=10, random_state=seed).fit(X); z, C = m.labels_, m.cluster_centers_
    D = np.sqrt(np.maximum((X ** 2).sum(1)[:, None] + (C ** 2).sum(1) - 2 * X @ C.T, 0)); O = overlap(D, z, [[j] for j in range(K)], smooth(D[np.arange(n), z])); T = minimum_spanning_tree(3. - O).tocoo()
    return z, sorted(((float(O[a, b]), int(a), int(b)) for a, b in zip(T.row, T.col)), reverse=True)

def cut(z, E, keep):
    """Groups when only the first `keep` edges (strongest first) are used."""
    part = np.arange(len(E) + 1)
    for _, a, b in E[:keep]: part[part == part[b]] = part[a]
    return np.unique(part, return_inverse=True)[1][z]

def touch(X, bar=.1, **a):
    """Alone: edges weaker than bar x the middle overlap of the tree are cut."""
    z, E = tree(X, **a); o = np.array([e[0] for e in E]); k = int((o >= bar * np.median(o)).sum()); l = cut(z, E, k); return l, dict(pieces=len(E) + 1, groups=int(l.max()) + 1)

if __name__ == '__main__':
    from sklearn.metrics import adjusted_rand_score as ar
    r = np.random.default_rng(0); Y = r.gamma(4, .3, 400); H = smooth(Y); b = width(Y)
    from scipy.integrate import quad
    for y in (.3, 1., 2.): slow = np.mean([quad(lambda t: norm.pdf((v - (t - b)) / np.sqrt(b * v)) / np.sqrt(b * v), 0, y, limit=200)[0] for v in Y]); assert abs(slow - H(y)) < 2e-3, (y, slow, H(y))
    X = np.r_[r.normal(size=(60, 2)), r.normal(size=(50, 2)) + [3, 0], r.normal(size=(40, 2)) + [0, 9]]; C = np.array([[0, 0], [3, 0], [0, 9.]]); D = np.sqrt(((X[:, None] - C) ** 2).sum(2)); z = D.argmin(1); H = smooth(D.min(1)); O = overlap(D, z, [[0, 1], [2]], H)
    a = [H(D[i, 2]) for i in range(150) if z[i] < 2]; c = [H(min(D[i, 0], D[i, 1])) for i in range(150) if z[i] == 2]; assert abs(O[0, 1] - (1 - np.mean(a)) ** 2 - (1 - np.mean(c))) < 1e-12
    O = np.array([[1, .2, 0], [.2, 1, .1], [0, .1, 1.]]); assert abs(total(O) - np.hypot(.2, .1) / 2) < 1e-12
    z, E = np.array([0, 0, 1, 2, 3]), [(.9, 0, 1), (.5, 2, 3), (.1, 1, 2)]; assert cut(z, E, 2).tolist() == [0, 0, 0, 1, 1] and cut(z, E, 3).max() == 0 and cut(z, E, 0).max() == 3
    t = r.uniform(0, 2 * np.pi, 600); S = dict(blobs=(np.r_[tuple(r.normal(size=(100, 2)) + c for c in ((0, 0), (9, 0), (0, 9)))], np.repeat([0, 1, 2], 100)), ring=(np.r_[np.c_[5 * np.cos(t), 5 * np.sin(t)] + r.normal(size=(600, 2)) * .2, r.normal(size=(200, 2)) * .6], np.r_[np.zeros(600), np.ones(200)]), one=(r.normal(size=(500, 2)), np.zeros(500)), flat=(r.uniform(size=(500, 2)), np.zeros(500)))
    for n, (X, y) in S.items(): l, i = knob(X); print(n, 'AR %.2f' % ar(y, l), {k: v for k, v in i.items() if k != 'joins'}, [(k, round(t, 4)) for k, t in i['joins']][:8])
    assert ar(S['blobs'][1], knob(S['blobs'][0])[0]) > .98; assert ar(S['blobs'][1], touch(S['blobs'][0])[0]) > .98; print('self-check passed')
