"""Judge each side of a split against flat ground of its own local dimension. Card C21.   Self-check: ground.py
Thin sides (dimension 1): contrast c, the edge against the side's own edges, must beat luck on a line. Filled sides: z (mass.py) must beat luck on flat
ground of that dimension. A split is kept only if BOTH sides beat their own ground."""
import numpy as np
from judges import dist
import lumber as U, mass as S
Q = .9; K = 20

def inverse_dimension(D, k=K):
    """Per point, 1 / local dimension from its k nearest neighbours (Levina & Bickel 2004). Averages of these are inverted, not the other way round."""
    k = min(k, len(D) - 1); T = np.sort(np.partition(D, k, axis=1)[:, :k + 1].astype(float), axis=1)[:, 1:]; T = np.maximum(T, 1e-300); return np.log(T[:, -1:] / T[:, :-1]).sum(1) / max(k - 2, 1)

def both(E, c, t, dmax, least):
    """Per edge (in the order of E) and side: size, mean inverse dimension, contrast, and mean of (c_i/w)^q for q = 1..dmax. NaN when a side is too small."""
    n = len(c); boss = list(range(n)); inside = [[] for _ in range(n)]; top = max(c.max(), 1e-300); P = (c[:, None] / top) ** np.arange(1, dmax + 1); t = t.copy(); out = np.full((n - 1, 2, 3 + dmax), np.nan)
    def find(i):
        while boss[i] != i: boss[i] = boss[boss[i]]; i = boss[i]
        return i
    for e in np.argsort(E[:, 2], kind='stable'):
        a, b = find(int(E[e, 0])), find(int(E[e, 1])); w = max(E[e, 2], 1e-300)
        if len(inside[a]) < len(inside[b]): a, b = b, a
        m = len(inside[b]) + 1
        for j, s in enumerate((a, b)):
            g = len(inside[s]) + 1; out[e, j, 0] = g
            if m >= least: out[e, j, 1] = t[s] / g; out[e, j, 2] = np.log(w / max(np.quantile(inside[s], Q), 1e-300)); out[e, j, 3:] = P[s] / g / (w / top) ** np.arange(1, dmax + 1)
        boss[b] = a; inside[a] += inside[b]; inside[a].append(w); inside[b] = None; t[a] += t[b]; P[a] += P[b]
    return out

def keep(out, bars, strict=False):
    """bars: {'line': c bar, q: {'r0', 'z', 'c'} for q = 2..dmax}. True where both sides beat their own ground."""
    dmax = out.shape[2] - 3; ok = np.zeros(len(out), bool)
    for e in np.flatnonzero(np.isfinite(out[:, 0, 1])):
        v = []
        for g, t, c, *p in out[e]:
            q = int(np.clip(np.rint(1 / max(t, 1e-9)), 1, dmax)); v.append(c > bars['line'] if q == 1 else (bars[q]['r0'] - p[q - 1]) * g ** .5 > bars[q]['z'] and (not strict or c > bars[q]['c']))
        ok[e] = all(v)
    return ok

def ground(n, q, least, B, r):
    """Luck for one dimension q: 95% points over B flat data sets (q = 1: points on a line)."""
    C, L = [], []
    for _ in range(B):
        D = dist(r.uniform(size=(n, q))); E = U.tree(D); c = S.core(D); o = both(E, c, np.ones(n), q, least); C.append(np.nanmax(np.r_[np.nanmin(o[:, :, 2], axis=1)[np.isfinite(o[:, 0, 2])], -9.])); L.append(o)
    if q == 1: return float(np.quantile(C, .95))
    r0 = float(np.median(np.concatenate([o[np.isfinite(o[:, 0, 1])][:, :, 2 + q].ravel() for o in L if np.isfinite(o[:, 0, 1]).any()])))
    Z = [np.max(np.r_[np.min((r0 - o[:, :, 2 + q]) * np.sqrt(o[:, :, 0]), axis=1)[np.isfinite(o[:, 0, 1])], -9.]) for o in L]; return dict(r0=r0, z=float(np.quantile(Z, .95)), c=float(np.quantile(C, .95)))

def levels(E, ok):
    """Numbers of groups at which a level ends: the next kept split is less than half as long; the last kept split always ends one."""
    w = np.sort(E[ok, 2])[::-1]; return [i + 2 for i in range(len(w)) if i == len(w) - 1 or w[i] > 2 * w[i + 1]]

if __name__ == '__main__':
    from sklearn.metrics import adjusted_rand_score as ar
    r = np.random.default_rng(8); dim = lambda X: 1 / inverse_dimension(dist(X)).mean(); u = r.uniform(size=(500, 2)); assert dim(np.c_[u[:, 0], 0 * u[:, 0]]) < 1.3 and 1.6 < dim(u) < 2.3 and 1.6 < dim(np.c_[u, 0 * u[:, 0]]) < 2.3
    X = r.normal(size=(90, 3)); D = dist(X); E = U.tree(D); c = S.core(D); o = both(E, c, inverse_dimension(D), 3, 1 + 1); m = S.sides(E, c, 3)       # against mass.py and a slow count
    f = np.isfinite(o[:, 0, 1]); assert np.allclose(np.sort(o[f][:, :, 5], 1), np.sort(m[f][:, [1, 3]], 1)) and (np.sort(o[:, :, 0], 1) == np.sort(m[:, [0, 2]], 1)).all()
    import sides; assert np.allclose(np.nanmin(o[f][:, :, 2], axis=1), sides.contrast(E, 2)[f, 0])
    bars = {'line': ground(400, 1, 5, 60, r), 2: ground(400, 2, 5, 60, r)}
    def groups(X): D = dist(X); E = U.tree(D); k = keep(both(E, S.core(D), inverse_dimension(D), 2, 5), bars); return S.split_at(E, k), levels(E, k)
    y = np.repeat(range(4), 100); p, lv = groups(r.normal(size=(400, 2)) + 9 * np.c_[y % 2, 4 * (y // 2)]); assert ar(y, p) > .97 and lv == [2, 4], lv
    a = r.uniform(0, 2 * np.pi, 400); y = np.repeat([0, 1], [130, 270]); R = np.where(y, 10, 4) + r.normal(0, .1, 400); p, _ = groups(np.c_[R * np.cos(a), R * np.sin(a)]); assert ar(y, p) > .97, len(set(p))
    none = [groups(r.normal(size=(400, 2)))[0].max() + 1 for _ in range(15)]; assert sum(k > 1 for k in none) <= 3
    for X in (np.zeros((30, 2)), r.normal(size=(6, 2)), r.normal(size=(12, 2))): groups(X)
    assert levels(np.array([[0, 1, 8.], [1, 2, 7], [2, 3, 2], [3, 4, 1.5]]), np.ones(4, bool)) == [3, 5]; print('ground: all checks pass; bars at 400 points', bars, 'groups in 15 Gaussians', none)
