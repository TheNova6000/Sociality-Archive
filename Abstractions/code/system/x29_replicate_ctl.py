"""Loop 5 X29: split-half replication on the made-up families (same cases as x9_stability.py; 480 items so each half has 240).
   x29_replicate_ctl.py <part> <seed>"""
import os, sys, numpy as np, warnings
here = os.path.dirname(os.path.abspath(__file__))
for f in ('a09', 'a10', 'a13', 'a14'): sys.path.insert(1, os.path.join(here, '..', f))
from sklearn.neighbors import NearestNeighbors
import levels_v1 as L, data, splits
warnings.filterwarnings('ignore')
part, seed = sys.argv[1], int(sys.argv[2]); real, false = [0, 0], [0, 0]

def cases():
    if part == 'shapes':
        for kind in ('ring', 'flat', 'flatlong', 'curve', 'spiral', 'cross', 'skewed', 'heavy'):
            for d in (2, 10):
                for r in range(3):
                    rng = np.random.default_rng([seed, r, d, sum(map(ord, kind))])
                    yield (data.empty(rng, kind, 480, d) if kind in splits.EMPTY else splits.new_shape(rng, kind, 480, d)), []
    if part == 'gauss':
        for d in (2, 10):
            for dist in (4., 5., 6.):
                for r in range(3):
                    rng = np.random.default_rng([seed, r, d, int(dist)]); u = rng.normal(size=d); u /= np.linalg.norm(u); y = np.arange(480) % 2
                    yield rng.normal(size=(480, d)) + np.outer(y - .5, u) * dist, [set(np.flatnonzero(y == g).tolist()) for g in (0, 1)]
    if part == 'planted':
        for d in (2, 10):
            for lv in (2, 3):
                for r in range(2):
                    X, labs = data.planted(np.random.default_rng([seed, r, d, lv]), 480, d, lv, ratio=2.)
                    yield X, [set(np.flatnonzero(l == g).tolist()) for l in labs for g in np.unique(l)]

for i, (X, T) in enumerate(cases()):
    rng = np.random.default_rng([seed, i]); perm = rng.permutation(len(X)); A, B = perm[:240], perm[240:]; Xs = L.standardise(X)
    RA, RB = L.find_levels(X[A], seed=seed + i), L.find_levels(X[B], seed=seed + i)
    nn = NearestNeighbors(n_neighbors=1).fit(Xs[A]).kneighbors(Xs[B], return_distance=False)[:, 0]; GB = [set(g['items']) for g in RB['groups']]
    TA = [set(np.flatnonzero(np.isin(A, list(t))).tolist()) for t in T]
    for g in RA['groups']:
        S = set(np.flatnonzero(np.isin(nn, g['items'])).tolist()); rep = any(len(S & h) >= .7 * len(S | h) for h in GB)
        G = set(g['items']); k = real if any(len(G & t) >= .9 * len(G | t) for t in TA) else false; k[0] += rep; k[1] += 1
print(f'{part:8s} replicated: REAL groups {real[0]}/{real[1]} | FALSE groups {false[0]}/{false[1]}', flush=True)
