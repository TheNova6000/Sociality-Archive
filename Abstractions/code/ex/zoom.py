"""Levels on a tree. Card C20.   Self-check: zoom.py
lasting(): A09's strength of cut k = log(one cut length / the next), here on Lumbermark's cuts.
layers(): PLSCAN (Bot, McInnes & Aerts 2025) by size, written from the paper: a group lives from the size at which nothing inside it splits any
more to the size at which it is too small itself; the lifetimes are added at each smallest size; each peak is a layer.
shapes(): made-up nested data whose groups are rings or bars."""
import numpy as np
from judges import dist
import lumber as U
KMAX = 32

def new_tree(X):
    cut, parent, order = U.cuts(U.tree(dist(X)), kmax=KMAX + 2); w = np.log(np.maximum([c[0] for c in cut], 1e-12)); v = np.zeros(KMAX + 1); m = min(KMAX - 1, len(w) - 1)
    if m > 0: v[2:m + 2] = np.maximum(w[:m] - w[1:m + 1], 0)
    return v, lambda k: U.groups(cut, parent, order, k) if k <= len(cut) + 1 else np.zeros(len(X), int)

def layers(X, most=10, base=5, every=False):
    """Labels of the PLSCAN layers, longest total lifetime first. Points in no group join their nearest grouped point.
    every=True: the grouping at every smallest size where something changes, not only the peaks (a ceiling)."""
    D = dist(X); E = U.tree(D); n = len(X); boss = list(range(n)); size = [1] * n; inner = [base - 1] * n; mem = [[i] for i in range(n)]; node = list(range(n)); S = []      # S: (dies at, born above, members)
    def find(i):
        while boss[i] != i: boss[i] = boss[boss[i]]; i = boss[i]
        return i
    for e in np.argsort(E[:, 2], kind='stable'):
        a, b = find(int(E[e, 0])), find(int(E[e, 1])); r = min(size[a], size[b])
        for q in (a, b):
            if r > inner[q]: S.append((r, inner[q], np.array(mem[q])))
        inner[a] = max(inner[a], inner[b], r); boss[b] = a; size[a] += size[b]; mem[a] = mem[a] + mem[b]
    if not S: return []
    at = sorted({s[0] for s in S}); T = np.array([sum(s[0] - s[1] for s in S if s[1] < c <= s[0]) for c in at]); pad = np.r_[-1, T, -1]; peak = [i for i in range(len(at)) if pad[i + 1] > pad[i] and pad[i + 1] >= pad[i + 2]]; out = []
    for i in range(len(at)) if every else sorted(peak, key=lambda i: -T[i])[:most]:
        y = np.full(n, -1)
        for j, s in enumerate([s for s in S if s[1] < at[i] <= s[0]]): y[s[2]] = j
        o = np.flatnonzero(y < 0); g = np.flatnonzero(y >= 0)
        if len(o): y[o] = y[g[np.argmin(D[np.ix_(o, g)], axis=1)]]
        out.append(np.unique(y, return_inverse=True)[1])
    return out

def shapes(rng, kind, levels, n=600):
    """2 to 3 rings inside each other, or 2 to 4 long bars side by side, 6 apart, thickness sd .2. With 2 levels each is broken into 3 to 5 pieces, 1.5 apart.
    Points are spread evenly by length. Returns X and the labels, coarse first."""
    m = int(rng.integers(2, 4 if kind == 'rings' else 5)); P = []
    for j in range(m):
        L = 2 * np.pi * 6 * (j + 1) if kind == 'rings' else 40.; p = int(rng.integers(3, 6)) if levels == 2 else 1; gap = 1.5 + 4 * .2 if p > 1 else 0      # the ends spread by about 2 sd each
        room = L - gap * (p if kind == 'rings' else p - 1); s = room * (.7 / p + .3 * rng.dirichlet(np.full(p, 5.))); start = np.r_[0, np.cumsum(s + gap)[:-1]]; P += [(j, a, b, L) for a, b in zip(start, s)]
    w = np.array([p[2] for p in P]); c = np.maximum(rng.multinomial(n, w / w.sum()), 8); piece = np.repeat(np.arange(len(P)), c); X = np.zeros((len(piece), 2)); coarse = np.array([P[i][0] for i in piece])
    for i, (j, a, b, L) in enumerate(P):
        q = piece == i; t = a + b * rng.uniform(size=q.sum())
        X[q] = np.c_[6 * (j + 1) * np.cos(2 * np.pi * t / L), 6 * (j + 1) * np.sin(2 * np.pi * t / L)] if kind == 'rings' else np.c_[t, np.full(q.sum(), 6. * j)]
    return X + rng.normal(size=X.shape) * .2, [coarse, piece] if levels == 2 else [coarse]

if __name__ == '__main__':
    from sklearn.metrics import adjusted_rand_score as ar
    r = np.random.default_rng(2)
    for kind in ('rings', 'bars'):
        for lv in (1, 2):
            for _ in range(5):
                X, labs = shapes(r, kind, lv); assert len(X) >= 600 and len(labs) == lv and all(len(np.unique(y)) == y.max() + 1 for y in labs)
                D = dist(X); sep = [min(D[np.ix_(y == a, y != a)].min() for a in np.unique(y)) for y in labs]; assert sep[0] > 3.5, sep       # far apart at the coarse level
                if lv == 2: assert sep[1] > .5 and len(set(zip(*labs))) == labs[1].max() + 1
    y = np.repeat(range(4), 60); X = r.normal(size=(240, 2)) + 15 * np.c_[y % 2, 4 * (y // 2)]; v, cut = new_tree(X); assert ar(y, cut(4)) > .98 and ar(y // 2, cut(2)) > .98 and v[4] > np.sort(v)[-4]
    P = layers(X); assert max(ar(y, p) for p in P) > .98, [p.max() + 1 for p in P]; Q = layers(X, every=True); assert max(ar(y // 2, p) for p in Q) > .98 and max(ar(y, p) for p in Q) > .98
    layers(r.normal(size=(12, 2))); new_tree(r.normal(size=(8, 2))); new_tree(np.zeros((30, 2))); print('zoom: all checks pass; layers of 4 groups in 2 pairs:', [int(p.max()) + 1 for p in P])
