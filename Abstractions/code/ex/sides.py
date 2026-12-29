"""Judge a split by what is INSIDE its two sides. Card C21.   Self-check: sides.py
contrast c = log(edge / the 90% point of the side's own tree edges), the smaller of the two sides counts. Sides = the two pieces after breaking
all edges as long or longer (as in mass.py); both need at least `least` points. After Felzenszwalb & Huttenlocher 2004, who use the longest inside edge."""
import numpy as np
from judges import dist
import lumber as U
Q = .9

def contrast(E, least, q=Q):
    """For every tree edge in the order of E: c (or -9 if a side is too small) and the smaller side's size."""
    n = len(E) + 1; boss = list(range(n)); inside = [[] for _ in range(n)]; out = np.full((n - 1, 2), -9.)
    def find(i):
        while boss[i] != i: boss[i] = boss[boss[i]]; i = boss[i]
        return i
    for e in np.argsort(E[:, 2], kind='stable'):
        a, b = find(int(E[e, 0])), find(int(E[e, 1])); w = max(E[e, 2], 1e-300)
        if len(inside[a]) < len(inside[b]): a, b = b, a
        out[e, 1] = len(inside[b]) + 1
        if out[e, 1] >= least: out[e, 0] = min(np.log(w / max(np.quantile(inside[s], q), 1e-300)) for s in (a, b))
        boss[b] = a; inside[a] += inside[b]; inside[a].append(w); inside[b] = None
    return out

def flat(n, d, r): return r.uniform(size=(n, d))
def line(n, d, r): X = np.zeros((n, d)); X[:, 0] = r.uniform(size=n); return X
def luck(n, d, least, B, r):
    """95% point of the largest c in flat data and on a straight line of points (the thinnest possible curve)."""
    return {k: float(np.quantile([contrast(U.tree(dist(f(n, d, r))), least)[:, 0].max() for _ in range(B)], .95)) for k, f in (('flat', flat), ('line', line))}

if __name__ == '__main__':
    r = np.random.default_rng(4)
    X = r.normal(size=(80, 2)); E = U.tree(dist(X)); c = contrast(E, 5); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    for i, (a, b, w) in enumerate(E):                                 # the slow way: break the edges, collect what is left on each side
        F = E[E[:, 2] < w]; lab = connected_components(coo_matrix((np.ones(len(F)), (F[:, 0].astype(int), F[:, 1].astype(int))), shape=(80, 80)), directed=False)[1]
        s = [F[lab[F[:, 0].astype(int)] == lab[int(q)], 2] for q in (a, b)]; m = min(map(len, s)) + 1; assert m == c[i, 1]
        if m >= 5: assert abs(c[i, 0] - min(np.log(w / np.quantile(x, .9)) for x in s)) < 1e-9
    Y = np.r_[r.normal(size=(100, 2)), r.normal(size=(100, 2)) + 20]; assert (contrast(U.tree(dist(Y)), 5)[:, 0] > 1).sum() == 1
    contrast(U.tree(dist(np.zeros((20, 2)))), 5); contrast(U.tree(dist(r.normal(size=(6, 3)))), 5); print('sides: all checks pass')
