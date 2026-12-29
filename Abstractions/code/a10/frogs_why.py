"""A10 round 7b: why does the rule find nothing on the frogs? Writes every branch of 10 items or more, with each check, and no early stop.   frogs_why.py <seed> <repeats> <processes>"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import json, sys
from multiprocessing import Pool
import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import pdist, squareform
from scipy.stats import norm
import frogs, splits
from frogs2 import PER, name, overlap

def job(a):
    seed, r, X, u, YM = a; rng = np.random.default_rng([seed, r]); K = len(YM['Species'])
    i = np.concatenate([rng.permutation(np.flatnonzero(u == k))[:PER] for k in range(K)]); X = frogs.scale(X[i]); u = u[i]; n = len(X); D = squareform(pdist(X)); Z = linkage(squareform(D, checks=False), 'ward'); M = splits.members(Z, n); out = []
    H = lambda j: max(Z[j - n, 2], 1e-12) if j >= n else 1e-12; up = {int(c): n + k for k in range(n - 1) for c in Z[k, :2]}
    for t in range(2 * n - 2, n - 1, -1):
        m = np.array(M[t]); k = len(m)
        if k < 10: continue
        a, b = Z[t - n, :2].astype(int); rows = np.isin(m, M[a]); d = D[np.ix_(m, m)]; near = np.median((d + np.diag(np.full(k, np.inf))).min(1)); C = d[np.ix_(rows, ~rows)]; small = C.min(1) if rows.sum() <= k / 2 else C.min(0)
        make = splits.luck_maker(X[m]); x = np.log(H(t) ** 2 / 2 / ((d ** 2).sum() / (2 * k))); N = np.array([splits.top(make(rng, 'gauss'))[0] for _ in range(40)])
        inside = [int(q) for q in range(K) if (u[m] == q).sum() >= .9 * (u == q).sum()]
        out.append(dict(size=k, parent=up.get(t), node=t, halves=[int(rows.sum()), int((~rows).sum())], p=float(norm.sf((x - N.mean()) / N.std(ddof=1))), bar=.05 * (k - 1) / (n - 1), wide_min=float(C.min() / near), wide_5=float(np.quantile(small, .05) / near), wide_mid=float(np.median(small) / near), lasts=float(np.log(H(up[t]) / H(t))) if t in up else None, recordings=len(inside), closest=name(inside, YM) if inside else None))
    return out

if __name__ == '__main__':
    seed, reps, procs = int(sys.argv[1]), int(float(sys.argv[2])), int(sys.argv[3]); X, Y = frogs.load(); rec = np.unique(Y['RecordID']); u = np.searchsorted(rec, Y['RecordID']); YM = {l: np.array([Y[l][u == k][0] for k in range(len(rec))]) for l in ('Species', 'Genus', 'Family')}
    with Pool(procs) as pool: R = pool.map(job, [(seed, r, X, u, YM) for r in range(reps)])
    json.dump(R, open(f'dev-frogs-why-{seed}.json', 'w')); print('done', [len(r) for r in R])
