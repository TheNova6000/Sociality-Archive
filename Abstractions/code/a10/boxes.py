"""A10 development 2 on the frogs: look at every branch of the tree by itself, not at one cut across all of it.   boxes.py <seed> <luck runs> <processes>
1. Does each known group exist as SOME branch? 2. Which branches last longer than branches in luck data, and what are they?"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import json, sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd
from scipy.cluster.hierarchy import linkage
from levels import surrogate
import frogs
from frogs import LEVELS, scale

def branches(X):
    """For every branch: size, and how long it lasts before it is joined to something else (log of parent height over own height)."""
    Z = linkage(X, 'ward'); n = len(X); h = np.maximum(Z[:, 2], 1e-12); up = np.full(2 * n - 1, -1)
    for i, (a, b) in enumerate(Z[:, :2].astype(int)): up[a] = up[b] = i
    last = np.array([np.log(h[up[n + i]] / h[i]) if up[n + i] >= 0 else 0. for i in range(n - 1)]); return Z, Z[:, 3].astype(int), last

def counts(Z, y):
    """How many items of each label every branch holds."""
    n = len(y); C = np.zeros((2 * n - 1, y.max() + 1), int); C[np.arange(n), y] = 1
    for i, (a, b) in enumerate(Z[:, :2].astype(int)): C[n + i] = C[a] + C[b]
    return C[n:]

def match(Z, size, y):
    """Best overlap (shared / together) of any branch with each known group."""
    C = counts(Z, y); J = C / (size[:, None] + np.bincount(y) - C); return J, J.max(0)

def luck(a):
    seed, X, q, small, big = a; _, s, v = branches(surrogate(np.random.default_rng(seed), X, q)); return q, v[(s >= small) & (s <= big)].max()

def study(pool, X, Y, seed, B, names=None):
    rng = np.random.default_rng(seed); n = len(X); Z, size, last = branches(X); small, big = max(3, round(.02 * n)), n // 2; out = dict(n=n, smallest_branch_considered=small)
    for l in LEVELS[:3]:
        J, best = match(Z, size, Y[l]); ch = np.mean([match(Z, size, rng.permutation(Y[l]))[1] for _ in range(20)], 0)
        out[l] = dict(sizes=np.bincount(Y[l]).tolist(), best_overlap=best.round(2).tolist(), by_chance=ch.round(2).tolist(), lasts=[round(float(last[i]), 2) for i in J.argmax(0)])
    W = {}
    for q, x in pool.imap_unordered(luck, [(int(rng.integers(1 << 31)), X, q, small, big) for q in ('gauss', 'flat') for _ in range(B)]): W.setdefault(q, []).append(x)
    bar = max(float(np.sort(w)[int(np.ceil(.95 * (B + 1))) - 1]) for w in W.values()); ok = np.flatnonzero((size >= small) & (size <= big) & (last > bar)); out['luck bar'] = round(bar, 3)
    out['branches kept'] = [dict(size=int(size[i]), lasts=round(float(last[i]), 2), **{l: dict(group=int(np.argmax(counts_l[i])), purity=round(float(counts_l[i].max() / size[i]), 2), overlap=round(float(J_l[i].max()), 2)) for l, (counts_l, J_l) in {l: (counts(Z, Y[l]), match(Z, size, Y[l])[0]) for l in LEVELS}.items()}) for i in ok[np.argsort(-last[ok])][:25]]
    out['number kept'] = len(ok); return out

if __name__ == '__main__':
    seed, B, procs = int(sys.argv[1]), int(float(sys.argv[2])), int(sys.argv[3]); t = time.time(); X, Y = frogs.load(); rng = np.random.default_rng(seed); R = {}
    even = np.concatenate([rng.permutation(np.flatnonzero(Y['Species'] == s))[:68] for s in range(Y['Species'].max() + 1)])
    rec = np.unique(Y['RecordID']); M = np.array([X[Y['RecordID'] == r].mean(0) for r in rec]); YM = {l: np.array([Y[l][Y['RecordID'] == r][0] for r in rec]) for l in LEVELS}
    with Pool(procs) as pool:
        for name, A, L in (('one point per recording', scale(M), YM), ('68 per species', scale(X[even]), {l: pd.factorize(y[even])[0] for l, y in Y.items()}), ('all syllables', scale(X), Y)):
            R[name] = study(pool, A, L, seed, B); print('##', name, f'{time.time()-t:.0f}s', json.dumps(R[name]), flush=True)
    R['seconds'] = round(time.time() - t); json.dump(R, open(f'dev-boxes-{seed}.json', 'w'), indent=1)
