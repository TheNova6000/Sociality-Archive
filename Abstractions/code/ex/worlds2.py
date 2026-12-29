"""Two more made-up families, for testing only (EX15): never used for training.   Self-check: worlds2.py
frames: outlines of polygons and stars, side by side or inside each other. solid: 3 features, bent tubes, plates and hollow balls set apart. A quarter of the sets has one group."""
import numpy as np
from worlds import sizes, turn
NEW = ('frames', 'solid')

def outline(r, m, R, w, c, star, tilt):
    a = tilt + np.arange(c * (2 if star else 1) + 1) * 2 * np.pi / (c * (2 if star else 1)); q = np.where(np.arange(len(a)) % 2, .5, 1.) if star else np.ones(len(a)); V = R * q[:, None] * np.c_[np.cos(a), np.sin(a)]
    l = np.linalg.norm(np.diff(V, axis=0), axis=1); e = r.choice(len(l), m, p=l / l.sum()); return V[e] + r.uniform(size=(m, 1)) * (V[e + 1] - V[e]) + r.normal(size=(m, 2)) * w

def solid(r, m):
    u = r.uniform; k = r.choice(['tube', 'plate', 'ball'])
    if k == 'tube': t = u(0, u(2, 6), m); R = u(2, 4); L = np.c_[R * np.cos(t), R * np.sin(t), u(0, .8) * t] + r.normal(size=(m, 3)) * u(.1, .35)
    elif k == 'plate': L = np.c_[u(0, u(3, 7), m), u(0, u(2, 5), m), r.normal(size=m) * u(.1, .4)]
    else: v = r.normal(size=(m, 3)); L = v / np.linalg.norm(v, axis=1, keepdims=True) * (u(1.5, 3.5) + r.normal(size=(m, 1)) * u(.05, .3))
    return L @ turn(r, 3)

def apart(r, P, gap):
    out = [P[0] - P[0].mean(0)]
    for p in P[1:]:
        p = p - p.mean(0); v = r.normal(size=p.shape[1]); v /= np.linalg.norm(v); A = np.concatenate(out); A = A[r.choice(len(A), min(len(A), 500), replace=False)]; q = p[r.choice(len(p), min(len(p), 500), replace=False)]; s = 0.
        while np.sqrt((((q + s * v)[:, None] - A[None]) ** 2).sum(2)).min() < gap: s += .4
        out.append(p + s * v)
    return out

def make(fam, r):
    u, I = r.uniform, r.integers; one = u() < .25; k = 1 if one else int(I(2, 6)); n = max(int(np.exp(u(np.log(200), np.log(3000)))), (120 if fam == 'frames' else 150) * k)
    if fam == 'frames':
        w = u(.08, .3); c, star = int(I(3, 7)), u() < .35
        if u() < .5 and k <= 3: tilt = u(0, 6); P = [outline(r, m, 2.5 * 2.2 ** i if star else 2 + 2.6 * i / np.cos(np.pi / c), w, c, star, tilt) for i, m in enumerate(np.sort(sizes(r, n, k, 60)))]          # inside each other
        else: P = apart(r, [outline(r, m, u(2, 4), w, int(I(3, 7)), u() < .35, u(0, 6)) for m in sizes(r, n, k, 60)], u(.8, 2.))
    else: P = apart(r, [solid(r, m) for m in sizes(r, n, k, 70)], u(.9, 2.2))
    X = np.concatenate(P); y = np.repeat(np.arange(k) + 1, [len(p) for p in P]); o = r.permutation(len(X)); return X[o], y[o]

if __name__ == '__main__':
    from scipy.spatial import cKDTree
    for f in NEW:
        g = []; S = [make(f, np.random.default_rng([7777, i, 50 + NEW.index(f)])) for i in range(60)]; assert all(np.isfinite(X).all() and len(X) == len(y) for X, y in S)
        for X, y in S:
            if y.max() > 1: g.append(min(cKDTree(X[y != t]).query(X[y == t])[0].min() for t in range(1, y.max() + 1)))
        print(f, 'n', min(len(y) for _, y in S), max(len(y) for _, y in S), 'one group %.2f' % np.mean([y.max() == 1 for _, y in S]), 'groups', sorted({int(y.max()) for _, y in S}), 'smallest gap: least %.2f, middle %.2f' % (min(g), np.median(g)))
