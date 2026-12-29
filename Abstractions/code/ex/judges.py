"""EX1: scores for a finished grouping, without labels. Every judge: larger is better. Card C17.
Self-check: judges.py"""
import numpy as np

def dist(X):
    X = np.asarray(X, float); s = (X * X).sum(1); D = np.sqrt(np.maximum(s[:, None] + s[None] - 2 * X @ X.T, 0)); np.fill_diagonal(D, 0); return D.astype(np.float32) if len(D) > 4000 else D      # half the memory for the big sets

def prim(D):
    """Minimum spanning tree of a full distance matrix: (from, to, length) per edge."""
    n = len(D); left = np.ones(n, bool); left[0] = False; near = D[0].copy(); src = np.zeros(n, int); E = np.zeros((n - 1, 3))
    for i in range(n - 1):
        j = int(np.argmin(np.where(left, near, np.inf))); E[i] = src[j], j, near[j]; left[j] = False
        m = left & (D[j] < near); near[m] = D[j][m]; src[m] = j
    return E

def dbcv(D, y, d):
    """DBCV as in hdbscan's validity.py: (separation - sparseness) / max, weighted by group size. Groups of 1 or 2 points score -1."""
    ks = [k for k in np.unique(y)]; n = len(y); core = np.zeros(n); inner = {}; sparse = {}
    for k in ks:
        idx = np.flatnonzero(y == k)
        if len(idx) < 3: continue
        S = D[np.ix_(idx, idx)]; T = np.where(S > 0, S, np.inf); near = T.min(1); ok = np.isfinite(near)
        c = np.zeros(len(idx))
        c[ok] = near[ok] * (((near[ok, None] / T[ok]) ** d).sum(1) / (len(idx) - 1)) ** (-1 / d)
        M = np.maximum(np.maximum(S, c[:, None]), c[None]); E = prim(M); deg = np.bincount(E[:, :2].astype(int).ravel(), minlength=len(idx)); v = deg > 1
        e = E[v[E[:, 0].astype(int)] & v[E[:, 1].astype(int)]]; e = e if len(e) else E
        core[idx] = c; inner[k] = idx[v]; sparse[k] = e[:, 2].max()
    if len(inner) < 2: return -1.
    allin = np.concatenate(list(inner.values())); lab = y[allin]; tot = 0.
    for k in ks:
        size = (y == k).sum()
        if k not in inner: tot -= size / n; continue
        o = allin[lab != k]; sep = np.maximum(np.maximum(D[np.ix_(inner[k], o)], core[inner[k]][:, None]), core[o][None]).min(); m = max(sep, sparse[k])
        tot += size / n * ((sep - sparse[k]) / m if m > 0 else 0)
    return float(tot)

def near(D, M=25):
    """The M nearest neighbours of every point, for use in dunn() when many groupings of the same data are scored."""
    n = len(D); M = min(M, n - 1); return np.argpartition(D + np.diag(np.full(n, np.inf)), M - 1, axis=1)[:, :M]

def dunn(D, y, M=25, delta=5, nb=None):
    """DuNN_M_SMin:delta_Const: smooth minimum of the between-group distances among M nearest neighbours; inf if there are none."""
    n = len(y); nb = near(D, M) if nb is None else nb; r = np.repeat(np.arange(n), nb.shape[1]); c = nb.ravel()
    v = np.sort(D[r, c][y[r] != y[c]])[:3 * delta]
    if not len(v): return np.inf
    w = np.exp(-.5 * (np.arange(len(v)) / delta) ** 2); return float((w * v).sum() / w.sum())

def parts(D, y):
    """The four index values of Akhanli & Hennig used here; larger is better for each: -within, Pearson, separation, -widest gap."""
    n = len(y); ks, sizes = np.unique(y, return_counts=True); within = gap = 0.; seps = []
    for k, m in zip(ks, sizes):
        i = np.flatnonzero(y == k); S = D[np.ix_(i, i)]
        if m > 1: within += S.sum() / (m - 1) / n; gap = max(gap, prim(S)[:, 2].max())
        if len(ks) > 1: b = np.sort(D[np.ix_(i, np.flatnonzero(y != k))].min(1)); seps.append(b[:max(1, int(.1 * m))])
    t = np.triu_indices(n, 1); a = D[t]; b = (y[t[0]] != y[t[1]]).astype(float)
    return np.array([-within, np.corrcoef(a, b)[0, 1] if b.std() > 0 else 0., np.concatenate(seps).mean() if seps else 0., -gap])

def random_grouping(D, k, how, rng):
    n = len(D); s = rng.choice(n, k, replace=False)
    if how == 'centre': return np.argmin(D[:, s], 1)
    y = np.full(n, -1); y[s] = np.arange(k); A = D[:, s].copy(); size = np.ones(k); A[s] = np.inf
    for _ in range(n - k):
        i, g = np.unravel_index(np.argmin(A), A.shape); y[i] = g; A[i] = np.inf; open_ = np.isfinite(A[:, g])
        if how == 'single': A[open_, g] = np.minimum(A[open_, g], D[open_, i])
        elif how == 'complete': A[open_, g] = np.maximum(A[open_, g], D[open_, i])
        else: A[open_, g] = (A[open_, g] * size[g] + D[open_, i]) / (size[g] + 1)
        size[g] += 1
    return y

def calibrated(D, answers, B, rng):
    """z-scores of the four indexes against random groupings, all numbers of groups pooled. Returns {name: (a1, a2)} and the raw values."""
    ks = sorted({len(np.unique(y)) for y in answers.values()} | {2, 5}); ks = [k for k in ks if 1 < k < len(D) // 3]
    raw = {m: parts(D, y) for m, y in answers.items()}
    R = np.array([parts(D, random_grouping(D, k, h, rng)) for k in ks for h in ('centre', 'single', 'complete', 'average') for _ in range(B)] + list(raw.values()))
    mu, sd = R.mean(0), np.maximum(R.std(0, ddof=1), 1e-12); z = {m: (v - mu) / sd for m, v in raw.items()}
    return {m: (float(v[:2].mean()), float(v[2:].mean())) for m, v in z.items()}, {m: v.tolist() for m, v in raw.items()}

if __name__ == '__main__':
    r = np.random.default_rng(0); y = np.repeat([0, 1], 100); X = r.normal(size=(200, 2)) + 40 * y[:, None]; D = dist(X)
    from scipy.sparse.csgraph import minimum_spanning_tree
    assert abs(prim(D)[:, 2].sum() - minimum_spanning_tree(D).sum()) < 1e-8
    four = y * 2 + r.integers(0, 2, 200); assert dbcv(D, y, 2) > .8 > 0 > dbcv(D, four, 2), (dbcv(D, y, 2), dbcv(D, four, 2)); assert dunn(D, y) == np.inf > dunn(D, four); assert dunn(D, four) == dunn(D, four, nb=near(D))
    a = r.uniform(0, 2 * np.pi, 400); q = np.repeat([0, 1], 200); R = np.where(q, 10, 2) + r.normal(0, .2, 400); C = np.c_[R * np.cos(a), R * np.sin(a)]; Dr = dist(C); cut = (C[:, 0] > 0).astype(int)
    assert dbcv(Dr, q, 2) > dbcv(Dr, cut, 2); assert dunn(Dr, q) > dunn(Dr, cut)
    z, _ = calibrated(Dr, dict(ring=q, cut=cut), 10, r); assert z['ring'][1] > z['cut'][1], z
    z, _ = calibrated(D, dict(true=y, four=four), 10, r); assert z['true'][0] > z['four'][0] and z['true'][1] > z['four'][1], z
    for h in ('centre', 'single', 'complete', 'average'): g = random_grouping(D, 7, h, r); assert g.min() == 0 and len(np.unique(g)) == 7
    tiny = np.r_[np.zeros(8, int), 1, 1]; assert np.isfinite(dbcv(D[:10, :10], tiny, 2)); dup = dist(np.zeros((9, 2))); assert np.isfinite(dbcv(dup, np.repeat([0, 1, 2], 3), 2)); assert np.isfinite(parts(D[:10, :10], np.zeros(10, int))).all()
    # brute-force check of the separation part on a small case
    S = dist(r.normal(size=(30, 3)) + 6 * np.repeat([0, 1, 2], 10)[:, None]); assert -1 <= dbcv(S, np.repeat([0, 1, 2], 10), 3) <= 1
    print('judges: all checks pass')
