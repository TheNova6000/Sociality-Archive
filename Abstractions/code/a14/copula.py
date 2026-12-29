"""Q2 (2026-12-22): Kimes-style descent with a luck model of the right data type: a Gaussian copula with empirical margins
(normal scores of ranks -> correlation -> correlated Gaussian -> each feature back through its empirical quantiles).
   copula.py <part: zoo | binary | gauss | shapes | frogs> <seed> <repeats>   (zoo downloads; run it on Kaggle)"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(v, '1')
here = os.path.dirname(os.path.abspath(__file__))
for f in ('a09', 'a10', 'a13'): sys.path.insert(1, os.path.join(here, '..', f))
import io, time, urllib.request, zipfile
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.stats import norm, rankdata
import data, splits
B = 50

def spread(X):
    Z = linkage(X, 'ward'); return np.log(Z[-1, 2] ** 2 / 2 / max(((X - X.mean(0)) ** 2).sum(), 1e-12)), Z

def luck(X, model):
    n, d = X.shape
    if model == 'sample':
        C = X - X.mean(0); s = np.linalg.svd(C, compute_uv=False); sd = s / np.sqrt(n)
        return lambda rng: rng.normal(size=(n, len(sd))) * sd
    S = np.column_stack([norm.ppf((rankdata(x) - .5) / n) for x in X.T]); R = np.corrcoef(S, rowvar=False)
    R = np.nan_to_num(R) * .99 + np.eye(d) * .01; L = np.linalg.cholesky(R + 1e-9 * np.eye(d)); Q = np.sort(X, 0)
    def make(rng):
        U = norm.cdf(rng.normal(size=(n, d)) @ L.T); return Q[np.minimum((U * n).astype(int), n - 1), np.arange(d)]
    return make

def descend(rng, X, model, N=None, idx=None):
    N = N or len(X); idx = np.arange(len(X)) if idx is None else idx
    if len(idx) < 10: return []
    Y = X[idx]
    if np.all(Y.std(0) < 1e-12): return []
    x, Z = spread(Y); make = luck(Y, model); null = np.array([spread(make(rng))[0] for _ in range(B)])
    if norm.sf((x - null.mean()) / (null.std(ddof=1) + 1e-12)) >= .05 * (len(idx) - 1) / (N - 1): return []
    lab = fcluster(Z, 2, 'maxclust'); out = []
    for g in (1, 2):
        m = idx[lab == g]
        if len(m) >= 5: out.append(m.tolist()); out += descend(rng, X, model, N, m)
    return out

def found(Bx, lab, need=.8):
    gs = [set(np.flatnonzero(lab == g).tolist()) for g in np.unique(lab) if (lab == g).sum() >= 5]
    return sum(any(len(set(b) & G) >= need * len(set(b) | G) for b in Bx) for G in gs), len(gs)

def both(name, X, lab, seed):
    row = []
    for model in ('sample', 'copula'):
        Bx = descend(np.random.default_rng(seed), X, model); f, n = found(Bx, lab) if lab is not None else (int(bool(Bx)), 1)
        row.append(f'{model}: groups {len(Bx):3d}, ' + (f'found {f}/{n}' if lab is not None else f'any group {f}'))
    return f'  {name:34s} ' + ' | '.join(row)

def binary_one(rng, n=101, d=16):
    A = rng.normal(size=(d, d)) * .6; C = A @ A.T + np.eye(d); s = np.sqrt(np.diag(C)); Z = rng.normal(size=(n, d)) @ np.linalg.cholesky(C / np.outer(s, s)).T
    return (Z > rng.normal(0, .8, d)).astype(float)

def binary_classes(rng, n=101, d=16, k=4):
    P = rng.uniform(.05, .95, (k, d)); y = np.arange(n) % k; return (rng.random((n, d)) < P[y]).astype(float), y

def part_zoo(seed, reps):
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/111/zoo.zip', timeout=120).read()))
    import pandas as pd; Z = pd.read_csv(io.BytesIO(z.read('zoo.data')), header=None); X = Z.iloc[:, 1:17].to_numpy(float); X = (X - X.mean(0)) / X.std(0)
    return [both(f'Zoo, luck seed {r}', X, Z[17].to_numpy(), seed + r) for r in range(reps)]

def part_binary(seed, reps):
    out = []
    for r in range(reps):
        rng = np.random.default_rng([seed, r]); out.append(both(f'yes/no one population {r}', binary_one(rng), None, seed + r))
        X, y = binary_classes(rng); out.append(both(f'yes/no 4 planted classes {r}', X, y, seed + r))
    return out

def part_gauss(seed, reps):
    out = []
    for r in range(reps):
        rng = np.random.default_rng([seed, r]); out.append(both(f'one Gaussian d10 {r}', rng.normal(size=(240, 10)), None, seed + r))
        for dist in (4., 5.):
            u = rng.normal(size=10); u /= np.linalg.norm(u); y = np.arange(240) % 2
            out.append(both(f'two Gaussians {dist:.0f} apart d10 {r}', rng.normal(size=(240, 10)) + np.outer(y - .5, u) * dist, y, seed + r))
        X, labs = data.planted(rng, 240, 10, 1 + r % 3); out.append(both(f'planted d10 levels {1 + r % 3} (finest) {r}', X, labs[-1], seed + r))
    return out

def part_shapes(seed, reps):
    out = []
    for kind in splits.EMPTY + splits.NEW:
        c = {'sample': 0, 'copula': 0}
        for r in range(reps):
            rng = np.random.default_rng([seed, r, sum(map(ord, kind))]); X = data.empty(rng, kind, 240, 2) if kind in splits.EMPTY else splits.new_shape(rng, kind, 240, 2)
            for m in c: c[m] += bool(descend(np.random.default_rng(seed + r), X, m))
        out.append(f'  shape {kind:14s} d2: any group sample {c["sample"]}/{reps} | copula {c["copula"]}/{reps}')
    return out

def part_frogs(seed, reps):
    import frogs
    X0, Y = frogs.load(); rec = np.unique(Y['RecordID']); u = np.searchsorted(rec, Y['RecordID']); out = []
    for r in range(reps):
        rng = np.random.default_rng([seed, r]); i = np.concatenate([rng.permutation(np.flatnonzero(u == k))[:12] for k in range(len(rec))])
        out.append(both(f'frogs species {r}', frogs.scale(X0[i]), np.asarray(Y['Species'])[i], seed + r))
    return out

if __name__ == '__main__':
    part, seed, reps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); t = time.time()
    print('\n'.join(globals()['part_' + part](seed, reps))); print(f'  ({part}, seed {seed}, {reps} repeats, {time.time() - t:.0f} s)', flush=True)
