"""Loop 3 R5 (2026-12-22): one switching height across the whole tree (GMYC-like; Fujisawa & Barraclough 2013), calibrated
the Kimes way. At a node: Ward tree, heights h1 >= h2 >= ..., G(k) = log(h_{k-1}/h_k), T = max over k = 2..K of G(k),
K = min(12, size/5); p from B one-Gaussian luck sets with the node's eigenvalues, re-clustered; Meinshausen bar; cut at the best k,
keep groups of size >= 5, repeat inside each.
   r5_switch.py <part: planted | empty | borderless | frogs> <seed> <repeats>"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(v, '1')
here = os.path.dirname(os.path.abspath(__file__))
for f in ('a09', 'a10'): sys.path.insert(1, os.path.join(here, '..', f))
import json, time
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.stats import norm
import data, splits

B, DS = 60, (2, 5, 10, 22)

def stat(X):
    k_max = int(min(12, len(X) // 5)); Z = linkage(X, 'ward'); h = Z[::-1, 2]                     # h[0] = top merge
    if k_max < 2: return -np.inf, 1, Z
    G = np.log(np.maximum(h[:k_max - 1], 1e-12) / np.maximum(h[1:k_max], 1e-12))              # G[k-2] = log(h_{k-1}/h_k)
    return float(G.max()), int(G.argmax()) + 2, Z

def null_sd(X):
    C = X - X.mean(0); S = np.linalg.svd(C, compute_uv=False); n = len(X)
    return lambda rng: rng.normal(size=(n, len(S))) * S / np.sqrt(n)

def levels(rng, X, N=None, idx=None):
    """Returns the kept groups (lists of item numbers)."""
    N = N or len(X); idx = np.arange(len(X)) if idx is None else idx; Y = X[idx]
    if len(Y) < 10: return []
    T, k, Z = stat(Y)
    if not np.isfinite(T): return []
    make = null_sd(Y); null = np.array([stat(make(rng))[0] for _ in range(B)]); p = norm.sf((T - null.mean()) / (null.std(ddof=1) + 1e-12))   # normal fit, as Kimes; the count p could not go below 1/61 (bug fixed 04:38)
    if p >= .05 * (len(Y) - 1) / (N - 1): return []
    lab = fcluster(Z, k, 'maxclust'); out = []
    for g in np.unique(lab):
        m = idx[lab == g]
        if len(m) >= 5: out.append(m.tolist()); out += levels(rng, X, N, m)
    return out

def match(B_, G, need=.9): return any(len(set(b) & G) >= need * len(set(b) | G) for b in B_)

def part_planted(seed, reps):
    rows = []
    for d in DS:
        for L in (1, 2, 3):
            f = t = 0
            for r in range(reps):
                rng = np.random.default_rng([seed, r, d, L]); X, labs = data.planted(rng, 240, d, L); B_ = levels(rng, X)
                truth = [set(np.flatnonzero(l == g).tolist()) for l in labs for g in np.unique(l)]
                f += sum(match(B_, G) for G in truth); t += len(truth)
            rows.append(f'  planted d={d:2d} levels={L}: true found {f}/{t} = {100 * f / t:.1f}%')
    return rows

def part_empty(seed, reps):
    rows = []
    for d in DS:
        c = {}
        for kind in splits.EMPTY + splits.NEW:
            c[kind] = 0
            for r in range(reps):
                rng = np.random.default_rng([seed, r, d, sum(map(ord, kind))])
                X = data.empty(rng, kind, 240, d) if kind in splits.EMPTY else splits.new_shape(rng, kind, 240, d); c[kind] += bool(levels(rng, X))
        rows.append(f'  empty d={d:2d}: any group {sum(c.values())}/{reps * len(c)} = {100 * sum(c.values()) / (reps * len(c)):.1f}%  | ' + ' '.join(f'{k}:{v}' for k, v in c.items() if v))
    return rows

def part_borderless(seed, reps):
    rows = []
    for d in DS:
        s = []
        for dist in (0., 3., 4., 5., 6., 8.):
            hit = 0
            for r in range(reps):
                rng = np.random.default_rng([seed, r, d, int(dist * 10)]); u = rng.normal(size=d); u /= np.linalg.norm(u); y = np.arange(240) % 2
                X = rng.normal(size=(240, d)) + np.outer(y - .5, u) * dist; B_ = levels(rng, X)
                hit += bool(B_) if dist == 0 else all(match(B_, set(np.flatnonzero(y == g).tolist())) for g in (0, 1))
            s.append(f'{hit}/{reps}')
        rows.append(f'  borderless d={d:2d}: one Gaussian any group {s[0]} | both found at dist 3 4 5 6 8: ' + ' '.join(s[1:]))
    return rows

def part_frogs(seed, reps):
    import frogs
    X0, Y = frogs.load(); rec = np.unique(Y['RecordID']); u = np.searchsorted(rec, Y['RecordID']); names = np.unique(Y['Species'])
    sp = np.array([np.searchsorted(names, Y['Species'][u == k][0]) for k in range(len(rec))]); rows = []
    for r in range(reps):
        rng = np.random.default_rng([seed, r]); i = np.concatenate([rng.permutation(np.flatnonzero(u == k))[:12] for k in range(len(rec))])
        X = frogs.scale(X0[i]); s = sp[u[i]]; B_ = levels(rng, X)
        found = sorted({int(g) for g in np.unique(s) if match(B_, set(np.flatnonzero(s == g).tolist()), .8)})
        rows.append(f'  frogs repeat {r}: groups {len(B_)}, species found {len(found)} of {len(names)} {found}, group sizes {sorted(len(b) for b in B_)[::-1][:12]}')
    return rows

if __name__ == '__main__':
    part, seed, reps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); t = time.time()
    rows = globals()['part_' + part](seed, reps)
    print('\n'.join(rows)); print(f'  ({part}, seed {seed}, {reps} repeats, {time.time() - t:.0f} s)', flush=True)
