"""Five kinds of made-up tables for the judge to practise on (card C37, idea I52). 4 to 40 features, 1 to 12 groups, a quarter with one group.   Self-check: worlds3.py
make(family, r) -> X, y (1.. = group). Recipes after TabClustPFN (2601.21656), ZEUS (2505.10704), TabK (2611.28335), written anew. No real or benchmark set was looked at to set the ranges."""
import numpy as np
from worlds import sizes, turn
TABLES = ('bent', 'overlap', 'long', 'skewed', 'steps')

def spread(r, S, sep):
    """Shift the groups along random directions until every pair is sep apart: distance of the means over the two widths along the line between them."""
    d = S[0].shape[1]; S = [s - s.mean(0) for s in S]; C = [np.cov(s.T) for s in S]; M = [np.zeros(d)]
    for i in range(1, len(S)):
        v = r.normal(size=d); v /= np.linalg.norm(v); base = M[int(r.integers(len(M)))]; t = 0.; step = .15 * np.sqrt(np.trace(C[i]) / d)
        for _ in range(4000):
            m = base + t * v; ok = True
            for j in range(i):
                e = m - M[j]; l = np.linalg.norm(e)
                if l < 1e-9: ok = False; break
                e = e / l
                if l < sep * (np.sqrt(e @ C[i] @ e) + np.sqrt(e @ C[j] @ e)): ok = False; break
            if ok: break
            t += step
        else: raise RuntimeError('groups could not be set apart')
        M.append(m)
    return [s + m for s, m in zip(S, M)]

def cloud(r, m, d, stretch): return r.normal(size=(m, d)) * np.exp(r.uniform(-stretch, stretch, d)) * np.exp(r.normal(0, .3)) @ turn(r, d)

def bend(r, X):
    """A random map that can be undone: x + g(x) in 2 to 5 layers, each g changing by less than its input does (largest stretch below 1), so groups are never folded onto each other."""
    Z = (X - X.mean(0)) / X.std(0); d = Z.shape[1]
    for _ in range(int(r.integers(2, 6))):
        h = 2 * d; A, B = r.normal(size=(d, h)), r.normal(size=(h, d)); A /= np.linalg.norm(A, 2); B /= np.linalg.norm(B, 2); a = r.uniform(1, 3)
        Z = Z + r.uniform(.6, .95) * np.tanh(a * (Z @ A) + r.normal(0, 1, h)) @ B / a * 1.0; Z = (Z - Z.mean(0)) / Z.std(0)
    return Z

def make(fam, r):
    u, I = r.uniform, r.integers; one = u() < .25; k = 1 if one else int(np.clip(2 + r.geometric(.3) - 1, 2, 12)); d = int(np.exp(u(np.log(4), np.log(41)))); n = max(int(np.exp(u(np.log(150), np.log(3000)))), 30 * k); m = sizes(r, n, k, 15); sep = u(1.3, 3.)
    if fam == 'long':                                                  # groups along lines, thin across
        S = [];  t = u(.5, 1.5)
        for q in m: v = r.normal(size=d); v /= np.linalg.norm(v); L = u(3, 12) * t; S.append((r.normal(size=(q, 1)) * L / 3 if u() < .6 else u(-L / 2, L / 2, (q, 1))) * v + r.normal(size=(q, d)) * t * u(.3, 1.))
    else: S = [cloud(r, q, d, u(.1, 1.) if fam == 'overlap' else u(.1, .6)) for q in m]
    X = np.concatenate(spread(r, S, u(.9, 1.8) if fam == 'overlap' else sep)); y = np.repeat(np.arange(k) + 1, m)
    if fam == 'bent': X = bend(r, X)
    if fam == 'skewed':                                                # own increasing curve per column, then useless columns and near copies
        Z = (X - X.mean(0)) / X.std(0); a = u(.2, 1., d) * r.choice([-1, 1], d); f = u(size=d) < .7; X = np.where(f, np.sign(a) * np.exp(np.abs(a) * np.sign(a) * Z), Z)
        w = int(u(0, .6) * d); c = int(I(0, max(2, d // 4))); N = r.normal(size=(len(X), w)); g = u(size=w) < .5; N = np.where(g, np.exp(.7 * N), N); j = I(0, d, c); Q = X[:, j] + r.normal(size=(len(X), c)) * X[:, j].std(0) * u(.1, .5); X = np.c_[X, N, Q]
    if fam == 'steps':                                                 # rounded columns, and up to 3 columns of a few kinds that lean to different kinds per group
        X = (X - X.mean(0)) / X.std(0)
        for i in range(d):
            if u() < .6: h = 2 ** u(-2.5, .3); X[:, i] = np.round(X[:, i] / h) * h
        for _ in range(int(I(0, 4))): b = int(I(2, 6)); p = r.dirichlet(np.full(b, .6), k); v = np.array([r.choice(b, p=p[g - 1]) for g in y]); X = np.c_[X, np.eye(b)[v]]
    X = X[:, X.std(0) > 1e-9] * np.exp(r.normal(0, 1., (X.std(0) > 1e-9).sum())); X = X[:, r.permutation(X.shape[1])]; o = r.permutation(len(X)); return X[o], y[o]

if __name__ == '__main__':
    import sys, time
    from sklearn.metrics import adjusted_rand_score as ar
    from sklearn.model_selection import cross_val_predict
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import QuantileTransformer
    from sklearn.svm import SVC
    from sklearn.ensemble import ExtraTreesClassifier
    from sklearn.cluster import KMeans
    m = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    for f in TABLES:
        t = time.time(); S = [make(f, np.random.default_rng([7777, i, 60 + TABLES.index(f)])) for i in range(m)]; t = time.time() - t; assert all(np.isfinite(X).all() and len(X) == len(y) and X.std(0).min() > 0 for X, y in S)
        told, km = [], []
        for X, y in S:
            if y.max() > 1:
                Z = (X - X.mean(0)) / X.std(0); told.append(max(ar(y, cross_val_predict(c, Z, y, cv=3)) for c in (ExtraTreesClassifier(100, random_state=0), SVC(C=3)))); km.append(ar(y, KMeans(int(y.max()), n_init=3, random_state=0).fit_predict(Z)))
        told, km = np.array(told), np.array(km); print(f'{f:8s} n {min(len(y) for _, y in S)} to {max(len(y) for _, y in S)}, features {min(X.shape[1] for X, _ in S)} to {max(X.shape[1] for X, _ in S)}, one group {np.mean([y.max() == 1 for _, y in S]):.2f}, groups {sorted({int(y.max()) for _, y in S})}, told the labels AR mean {told.mean():.3f} least {told.min():.2f} below .7: {(told < .7).sum()}, k-means told k {km.mean():.3f}, making {t:.1f} s', flush=True)
