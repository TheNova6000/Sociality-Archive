"""How many groups: runt excess mass (Stuetzle & Nugent 2010) on our tree, repaired so that small groups can be found (z), with the cut-off taken from flat luck data. Card C19.
A split is kept if BOTH sides rise above the valley between them more than bumps in flat data ever do.   Self-check: mass.py"""
import numpy as np
from judges import dist
import lumber as U

def core(D, M=5): m = min(M, len(D) - 1); return np.partition(D, m, axis=1)[:, m].astype(float)

def sides(E, c, d):
    """For every tree edge (in the order of E), after breaking all edges as long or longer: size and mean of (c_i / w)^d of its two sides."""
    n = len(c); boss = np.arange(n); size = np.ones(n); top = max(c.max(), 1e-300); S = (c / top) ** d; out = np.zeros((len(E), 4))
    def find(i):
        while boss[i] != i: boss[i] = boss[boss[i]]; i = boss[i]
        return i
    for e in np.argsort(E[:, 2], kind='stable'):
        a, b = find(int(E[e, 0])), find(int(E[e, 1])); w = (max(E[e, 2], 1e-300) / top) ** d
        out[e] = size[a], S[a] / w / size[a], size[b], S[b] / w / size[b]; boss[b] = a; size[a] += size[b]; S[a] += S[b]
    return out

def runt_mass(o):
    """Excess mass of the smaller side: points times (1 - mean). Stuetzle & Nugent 2010."""
    return np.maximum(0, np.minimum(o[:, 0] * (1 - o[:, 1]), o[:, 2] * (1 - o[:, 3])))

def zscore(o, r0):
    """How much denser each side is, on average, than flat ground broken at that edge, times the root of its size. The smaller side counts."""
    return np.minimum((r0 - o[:, 1]) * np.sqrt(o[:, 0]), (r0 - o[:, 3]) * np.sqrt(o[:, 2]))

def luck(n, d, B, r):
    """From B flat data sets: r0 (usual mean of (c/w)^d for sides of 20 points or more) and the 95% points of the largest z and the largest excess mass."""
    L = []
    for _ in range(B): D = dist(r.uniform(size=(n, d))); L.append(sides(U.tree(D), core(D), d))
    q = [o[m][:, j] for o in L for m in [np.minimum(o[:, 0], o[:, 2]) >= min(20, n // 5)] for j in (1, 3)]; r0 = float(np.median(np.concatenate(q)))
    return dict(r0=r0, z=float(np.quantile([zscore(o, r0).max() for o in L], .95)), em=float(np.quantile([runt_mass(o).max() for o in L], .95)))

def split_at(E, keep):
    """Groups after removing the kept edges: labels 0, 1, 2, ..."""
    n = len(E) + 1; y = np.zeros(n, int); k = 0
    for (a, b, _), q in zip(E, keep):                                 # Prim's order: a is always labelled before b
        if q: k += 1; y[int(b)] = k
        else: y[int(b)] = y[int(a)]
    return y

if __name__ == '__main__':
    from sklearn.metrics import adjusted_rand_score as ar
    r = np.random.default_rng(3)
    def slow(E, c, d):                                                # break the edges and count, with no shortcuts
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        out = []; n = len(c)
        for a, b, w in E:
            F = E[E[:, 2] < w]; lab = connected_components(coo_matrix((np.ones(len(F)), (F[:, 0].astype(int), F[:, 1].astype(int))), shape=(n, n)), directed=False)[1]
            out.append(max(0, min(sum(1 - (c[i] / w) ** d for i in np.flatnonzero(lab == lab[int(q)])) for q in (a, b))))
        return np.array(out)
    for d in (1, 2, 5):
        D = dist(r.normal(size=(90, d))); E = U.tree(D); o = sides(E, core(D), d); assert np.allclose(runt_mass(o), slow(E, core(D), d), atol=1e-6), d; assert (o[:, [0, 2]] >= 1).all() and (o[:, [1, 3]] <= 1 + 1e-6).all()
    T = {d: luck(400, d, 60, r) for d in (2, 3)}
    def groups(X): D = dist(X); d = X.shape[1]; E = U.tree(D); return split_at(E, zscore(sides(E, core(D), d), T[d]['r0']) > T[d]['z'])
    y = np.repeat(range(4), 100); assert ar(y, groups(r.normal(size=(400, 2)) + 12 * np.c_[y % 2, y // 2])) > .97
    a = r.uniform(0, 2 * np.pi, 400); q = np.repeat([0, 1], 200); R = np.where(q, 10, 2) + r.normal(0, .3, 400); assert ar(q, groups(np.c_[R * np.cos(a), R * np.sin(a)])) > .5
    none = [len(set(groups(r.normal(size=(400, 2))))) for _ in range(20)]; assert sum(k > 1 for k in none) <= 4, none
    for X in (np.zeros((30, 2)), r.normal(size=(6, 2)), r.normal(size=(12, 3))): groups(X)
    D = dist(r.normal(size=(200, 2))); E = U.tree(D); assert len(set(split_at(E, np.zeros(199, bool)))) == 1 and len(set(split_at(E, np.arange(199) < 7))) == 8
    y = np.repeat(range(9), 45); assert len(set(groups(r.normal(size=(405, 2)) * .12 + np.c_[y % 3, y // 3]))) >= 8
    luck(20, 2, 5, r); print('mass: all checks pass; luck at 400 points:', T, '; groups in 20 Gaussians', none)
