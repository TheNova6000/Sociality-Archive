"""Made-up data for training the learned judge (card C27). Ten families; every family has random sizes, widths, counts and turns.   Self-check: worlds.py
make(family, r) -> X, y (0 = stray point, 1.. = group). A quarter of the sets has one group only. No benchmark set was looked at to set the ranges."""
import numpy as np
FAMILIES = ('gauss', 'many', 'highdim', 'tails', 'boxes', 'rings', 'curves', 'scene', 'warp', 'dense')

def sizes(r, n, k, least=12):
    w = np.ones(k) if r.uniform() < .4 else r.dirichlet(np.full(k, r.choice([1., 2., 5.]))); return np.maximum(r.multinomial(n, w / w.sum()), least)

def turn(r, d): return np.linalg.qr(r.normal(size=(d, d)))[0]

def apart(r, P, gap, most=400):
    """Put 2-feature pieces next to each other without overlap: each is moved outwards in a random direction until its nearest point is at least gap from all others."""
    out = [P[0] - P[0].mean(0)]
    for p in P[1:]:
        p = p - p.mean(0); a = r.uniform(0, 2 * np.pi); v = np.array([np.cos(a), np.sin(a)]); A = np.concatenate(out); A = A[r.choice(len(A), min(len(A), most), replace=False)]; q = p[r.choice(len(p), min(len(p), most), replace=False)]; s = 0.; step = max(np.ptp(p, axis=0).max() / 12, gap / 2)
        while np.sqrt((((q + s * v)[:, None] - A[None]) ** 2).sum(2)).min() < gap: s += step
        out.append(p + s * v)
    return out

def blob(r, m, d=2): return r.normal(size=(m, d)) * r.uniform(.4, 1.6, d) @ turn(r, d)

def path(r, m, w):
    """Points along a smooth random curve, thickness w."""
    t = np.sort(r.uniform(size=m)); a = np.cumsum(np.r_[r.uniform(0, 6), r.normal(0, r.uniform(.2, .8), 9)]); f = np.linspace(0, 1, 400); g = np.interp(f, np.linspace(0, 1, 10), a); C = np.cumsum(np.c_[np.cos(g), np.sin(g)], 0) * 12 / 400
    return np.c_[np.interp(t, f, C[:, 0]), np.interp(t, f, C[:, 1])] + (r.normal(size=(m, 2)) * w / 2 if r.uniform() < .5 else r.uniform(-w, w, (m, 2)))

def piece(r, m):
    """One group of a random form, about 2 to 12 wide."""
    u = r.uniform; k = r.choice(['blob', 'box', 'ring', 'path', 'arc', 'ell', 'disc'])
    if k == 'blob': return blob(r, m)
    if k == 'box': return np.c_[u(0, u(1, 9), m), u(0, u(1, 4), m)] @ turn(r, 2)
    if k == 'path': return path(r, m, u(.1, .7))
    if k == 'ell': L = np.c_[u(0, 6, m), u(0, 1.3, m)]; f = u(size=m) < .5; L[f] = L[f][:, ::-1]; return L @ turn(r, 2)
    if k == 'disc': R, t = u(1, 3) * np.sqrt(u(size=m)), u(0, 2 * np.pi, m)
    else: R, t = u(2, 5) + r.normal(size=m) * u(.05, .35), u(0, 2 * np.pi if k == 'ring' else u(2, 5), m)
    return np.c_[R * np.cos(t), R * np.sin(t)] @ turn(r, 2)

def centres(r, k, d, sep):
    """k centres; the nearest pair is sep apart (in units of the usual group width)."""
    best = None
    for _ in range(12):
        C = r.uniform(size=(k, d)) if r.uniform() < .7 else r.normal(size=(k, d)); D = np.sqrt(((C[:, None] - C[None]) ** 2).sum(2)) + np.eye(k) * 1e9; q = D.min() / np.median(D[D < 1e8]) if k > 1 else 1
        if best is None or q > best[0]: best = q, C * (sep / D.min() if k > 1 else 1)
    return best[1]

def make(fam, r):
    u, I = r.uniform, r.integers; n = int(np.exp(u(np.log(150), np.log(3000)))); one = u() < .25; P = None
    if fam in ('gauss', 'highdim', 'tails', 'warp', 'many'):
        d = {'gauss': int(I(2, 9)), 'highdim': int(I(8, 61)), 'tails': int(I(2, 13)), 'warp': 2 if u() < .6 else int(I(3, 7)), 'many': 2 if u() < .7 else 3}[fam]; k = 1 if one else int(I(2, 11)) if fam != 'many' else int(I(10, 46)); n = max(n, 40 * k if fam == 'many' else 25 * k)
        C = centres(r, k, d, u(2.6, 7) * (d / 2) ** .25); S = [blob(r, m, d) if u() < .7 or fam == 'highdim' else r.normal(size=(m, d)) for m in sizes(r, n, k)]
        if fam == 'many': S = [r.normal(size=s.shape) * u(.8, 1.2) for s in S]
        if fam == 'tails': kind = r.choice(['t', 'exp', 'gumbel']); S = [(r.standard_t(4, s.shape) if kind == 't' else r.exponential(size=s.shape) - 1 if kind == 'exp' else r.gumbel(size=s.shape)) * r.uniform(.5, 1.3, d) @ turn(r, d) for s in S]
        P = [s + c for s, c in zip(S, C)]
        if fam == 'highdim':                                          # some features carry nothing; groups may live in a few directions
            f = u(size=d) < u(0, .5); P = [p - np.where(f, c, 0) for p, c in zip(P, C)]
        X = np.concatenate(P)
        if fam == 'warp': Z = X / X.std(0); X = Z + u(.3, 1.2) * np.sin(Z @ (turn(r, d) * u(.8, 2.)) + u(0, 6, d)); 
    elif fam == 'boxes':                                              # flat rectangles in rows, sharp borders, narrow gaps
        k = 1 if one else int(I(2, 9)); c = int(I(1, 4)); w, h, g = u(2, 8), u(1.5, 4), u(.25, 1.2); P = [np.c_[u(0, w, m) + (i % c) * (w + g), u(0, h, m) + (i // c) * (h + g)] for i, m in enumerate(sizes(r, max(n, 60 * k), k))]
    elif fam == 'rings':
        k = 1 if one else int(I(2, 5)); w = u(.1, .6); R0 = 0 if u() < .5 and k > 1 else u(1.5, 4); n = max(n, 120 * k); P = []; rad = [R0 + i * u(1.8, 3.2) for i in range(k)]; rad = np.maximum.accumulate([max(a, R0 + 1.8 * i) for i, a in enumerate(rad)]); v = (np.array(rad) + 1) ** u(.3, 1); m = np.maximum(r.multinomial(n, v / v.sum()), 25) if u() < .7 else sizes(r, n, k, 25)
        for a, q in zip(rad, m): t = u(0, 2 * np.pi, q); R = a + r.normal(size=q) * w; P.append(np.c_[R * np.cos(t), R * np.sin(t)] if a > 0 else r.normal(size=(q, 2)) * u(.4, .8))
    elif fam == 'curves':                                             # copies of one thick curve side by side
        k = 1 if one else int(I(2, 5)); w = u(.15, .5); n = max(n, 100 * k); f, a = u(.3, 1.), u(.5, 2.5); P = []
        if u() < .5:
            for i, m in enumerate(sizes(r, n, k, 40)): x = u(0, 12, m); P.append(np.c_[x, a * np.sin(f * x) + i * (2 * w + u(.8, 1.6) * (1 + a * f)) + u(-w, w, m)])
        else:
            for i, m in enumerate(sizes(r, n, k, 40)): t = 2.5 * np.pi * np.sqrt(u(.06, 1, m)); R = k * (1.2 + t) + r.normal(size=m) * w; P.append(np.c_[R * np.cos(t + 2 * np.pi * i / k), R * np.sin(t + 2 * np.pi * i / k)])
    elif fam == 'scene': k = 1 if one else int(I(2, 8)); P = apart(r, [piece(r, m) for m in sizes(r, max(n, 70 * k), k, 25)], u(.6, 2.))
    else: k = 1 if one else int(I(2, 7)); s = np.exp(r.normal(0, .8, k)); C = apart(r, [r.normal(size=(m, 2)) * q for m, q in zip(sizes(r, max(n, 40 * k), k, 20), s)], u(.4, 1.5) * s.min() ** .5); P = C      # groups of very different width
    if fam not in ('gauss', 'highdim', 'tails', 'warp', 'many'): X = np.concatenate(P)
    y = np.repeat(np.arange(len(P)) + 1, [len(p) for p in P]); 
    if X.shape[1] == 2 and u() < .15 and not one: m = int(len(X) * u(.01, .1)); lo, hi = X.min(0), X.max(0); X = np.r_[X, u(lo, hi, (m, 2))]; y = np.r_[y, np.zeros(m, int)]
    if u() < .3: X = X * np.exp(r.normal(0, .5, X.shape[1]))
    o = r.permutation(len(X)); return X[o], y[o]

if __name__ == '__main__':
    r = np.random.default_rng(1)
    for f in FAMILIES:
        S = [make(f, r) for _ in range(30)]; assert all(np.isfinite(X).all() and len(X) == len(y) and X.var(0).min() > 0 for X, y in S); print(f, 'n', min(len(y) for _, y in S), max(len(y) for _, y in S), 'groups', sorted(int(y.max()) for _, y in S))
