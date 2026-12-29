"""A10 round 4: test each split of the tree with luck data made inside that branch. Saves every test, so rules can be compared later without rerunning.   splits.py <first seed> <repeats> <processes>"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import json, sys, time
from multiprocessing import Pool
import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.distance import pdist, squareform
from scipy.stats import norm
import data

B, SMALLEST, NULLS, STATS = 100, 10, ('gauss', 'flat', 'onepeak'), ('spread', 'lasts', 'gap', 'gap5')

def gap5(C):
    """Idea I11 (2026-12-22): the 5% point of each item's nearest distance to the other half, so one bridging pair cannot decide. C: distances half 1 x half 2."""
    return np.quantile(np.concatenate([C.min(1), C.min(0)]), .05)
EMPTY = ['round', 'stretched', 'flat', 'flatlong', 'heavy', 'skewed', 'ring', 'curve']

POINTS = {7100: 120, 7101: 500, 7102: 500, 7103: 240, 7200: 240, 7201: 240, 7300: 240, 7301: 240}                                  # round 5: other numbers of points, and shapes not seen before
FEATURES = {s: (2, 5, 10, 22) for s in (7200, 7201, 7300, 7301)}                         # round 8: does the width check depend on the number of features?
NEW = ['lognormal', 'core and halo', 'spiral', 'cross']

def new_shape(rng, kind, n, d):
    X = rng.normal(size=(n, d))
    if kind == 'lognormal': return np.exp(.75 * X)
    if kind == 'core and halo': return X * np.where(rng.random((n, 1)) < .5, 1, 4)
    if kind == 'spiral': a = np.sqrt(rng.uniform(.02, 1, n)) * 3 * np.pi; X *= .15; X[:, 0] += a * np.cos(a) / 2; X[:, 1] += a * np.sin(a) / 2; return X
    if kind == 'cross': s = np.where(rng.random(n) < .5, 0, 1); X *= .3; X[np.arange(n), s] += rng.uniform(-4, 4, n); return X
    raise ValueError(kind)

def measures(D, Z, n, rows):
    """Three measures of the top split of a tree over n points. D: square distances, rows: True for the first half."""
    a, b = Z[-1, :2].astype(int); kid = max(Z[i - n, 2] if i >= n else 0 for i in (a, b)); h = Z[-1, 2]; total = (D ** 2).sum() / (2 * n)
    near = np.median(np.partition(D + np.diag(np.full(n, np.inf)), 0, axis=1)[:, 0])
    C = D[np.ix_(rows, ~rows)]; return np.log([h * h / 2 / total, h / max(kid, 1e-12), C.min() / max(near, 1e-12), gap5(C) / max(near, 1e-12)])

def members(Z, n):
    M = [None] * (2 * n - 1)
    for i in range(n): M[i] = [i]
    for i, (a, b) in enumerate(Z[:, :2].astype(int)): M[n + i] = M[a] + M[b]
    return M

def top(X):
    """Ward tree of X and the measures of its top split."""
    n = len(X); d = pdist(X); Z = linkage(d, 'ward'); a = int(Z[-1, 0]); rows = np.zeros(n, bool); stack = [a]
    while stack:
        i = stack.pop()
        if i < n: rows[i] = True
        else: stack += [int(Z[i - n, 0]), int(Z[i - n, 1])]
    return measures(squareform(d), Z, n, rows)

def one_peak_width(x):
    """Smallest smoothing that leaves the values with one peak (Silverman 1981). x has sd 1."""
    m = 512; lo, hi = x.min() - 3, x.max() + 3; H = np.histogram(x, m, (lo, hi))[0].astype(float); step = (hi - lo) / m; a, b = step, 2.
    for _ in range(12):
        w = np.sqrt(a * b); f = gaussian_filter1d(H, w / step, mode='constant', truncate=6); s = np.sign(np.diff(f)); s = s[np.abs(np.diff(f)) > 1e-9 * f.max()]
        if ((s[:-1] > 0) & (s[1:] < 0)).sum() > 1: a = w
        else: b = w
    return b

def luck_maker(X):
    n, d = X.shape; C = X - X.mean(0); U, S, Vt = np.linalg.svd(C, full_matrices=False); P = U * S; sd = np.maximum(C.std(0), 1e-12); Y = C / sd
    still = C.std(0) < 1e-9; Y[:, still] = 0; sd[still] = 0                             # a feature with one value inside this branch stays at that value
    K = Y.T @ Y / n; K[still, still] = 1
    W = np.array([0. if q else one_peak_width(y) for y, q in zip(Y.T, still)]); e, V = np.linalg.eigh(K)
    try: R = np.linalg.cholesky((V * np.maximum(e, 1e-8)) @ V.T + 1e-9 * np.eye(d))
    except np.linalg.LinAlgError: R = V * np.sqrt(np.maximum(e, 0))
    def make(rng, q):
        if q == 'gauss': return rng.normal(size=P.shape) * S / np.sqrt(n)
        if q == 'flat': return rng.uniform(P.min(0), P.max(0), P.shape)
        G = np.take_along_axis(Y, rng.integers(0, n, Y.shape), 0) + W * rng.normal(size=Y.shape); return (G / np.sqrt(1 + W ** 2)) @ R.T * sd
    return make

def spread_over(X):
    """How many directions the points really use: (sum of variances)^2 / sum of squared variances, along the main directions."""
    v = np.linalg.svd(X - X.mean(0), compute_uv=False) ** 2; return float(v.sum() ** 2 / (v ** 2).sum())

def study(rng, X):
    """Test nodes from the top down; stop below a node where nothing passes even at 5%. Each row: node, size, halves, their sizes, how long each half lasts, p-values [luck][measure]."""
    n = len(X); D = squareform(pdist(X)); Z = linkage(squareform(D, checks=False), 'ward'); M = members(Z, n); H = lambda i: max(Z[i - n, 2], 1e-12) if i >= n else 1e-12; out = []; todo = [2 * n - 2]
    while todo:
        t = todo.pop()
        if t < n or len(M[t]) < SMALLEST: continue
        m = np.array(M[t]); a, b = Z[t - n, :2].astype(int); rows = np.isin(m, M[a])
        k = len(m); DD = D[np.ix_(m, m)]; h = H(t); total = (DD ** 2).sum() / (2 * k); near = np.median((DD + np.diag(np.full(k, np.inf))).min(1))
        CC = DD[np.ix_(rows, ~rows)]; x = np.log([h * h / 2 / total, h / max(H(a), H(b)), CC.min() / max(near, 1e-12), gap5(CC) / max(near, 1e-12)]); make = luck_maker(X[m]); p = []
        for q in NULLS:
            N = np.array([top(make(rng, q)) for _ in range(B)]); p.append(norm.sf((x - N.mean(0)) / (N.std(0, ddof=1) + 1e-12)).tolist())
        out.append(dict(node=int(t), size=k, kids=[int(a), int(b)], kid_sizes=[len(M[a]), len(M[b])], lasts=[float(np.log(h / H(i))) for i in (a, b)], raw=x.tolist(), p=p, eff=spread_over(X[m])))
        if np.min(p) < .05: todo += [int(a), int(b)]
    return out, M

def job(a):
    seed, r, d, name, L = a; rng = np.random.default_rng([seed, r, d, 100 + L, sum(map(ord, name))]); labs = []; n = POINTS.get(seed, 240)
    if L: X, labs = data.planted(rng, n=n, d=d, levels=L, **{'easy': {}, 'unequal': dict(unequal=True), 'gap 4': dict(sep=4.)}[name])
    else: X = new_shape(rng, name, n, d) if name in NEW else data.empty(rng, name, n=n, d=d)
    rows, M = study(rng, X); truth = {}
    for l, y in enumerate(labs):
        for g in range(y.max() + 1): truth.setdefault(tuple(np.flatnonzero(y == g)), f'{l}.{g}')
    truth = {k: v for k, v in truth.items() if len(k) < len(X)}
    for w in rows:                                                                    # which true box, if any, is each half? (overlap 0.9 or more)
        w['is'] = []
        for i in w['kids']:
            s = set(M[i]); w['is'].append(next((v for k, v in truth.items() if len(s & set(k)) >= .9 * len(s | set(k))), None))
    return dict(kind=name, d=d, levels=L, rep=r, n=len(X), truth={v: len(k) for k, v in truth.items()}, tests=rows)

if __name__ == '__main__':
    seed, reps, procs = int(sys.argv[1]), int(float(sys.argv[2])), int(sys.argv[3]); t = time.time()
    J = [(seed, r, d, e, 0) for r in range(reps) for d in FEATURES.get(seed, (2, 10)) for e in EMPTY + (NEW if seed in POINTS else [])] + [(seed, r, d, k, L) for r in range((reps + 1) // 2) for d in FEATURES.get(seed, (2, 10)) for k in ('easy', 'unequal', 'gap 4') for L in (1, 2, 3)]
    with Pool(procs) as pool: R = list(pool.imap_unordered(job, J, chunksize=1))
    json.dump(R, open(f'dev-splits-{seed}.json', 'w')); print(len(R), 'data sets', round(time.time() - t), 's', flush=True)
