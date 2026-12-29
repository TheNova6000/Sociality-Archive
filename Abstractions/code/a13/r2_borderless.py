"""Loop 3 R2 step B (2026-12-22): a saved, reusable BORDERLESS validation set (fixes error class E12).
Two equal Gaussian groups, centres dist apart along a random direction, noise sd 1 per feature (dist 0 = one Gaussian,
an empty control). n = 240, d in (2, 5, 10, 22), dist in (0, 3, 4, 5, 6, 8). Every node test of splits.study is saved,
with the members of every tested half, so any level rule can be scored offline later (code/a13/r2_rules.py <file>).
   r2_borderless.py <seed> <repeats per cell> <processes>"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
here = os.path.dirname(os.path.abspath(__file__))
for f in ('a09', 'a10'): sys.path.insert(1, os.path.join(here, '..', f))
import json, time
from multiprocessing import Pool
import numpy as np
import splits

N, DS, DISTS = 240, (2, 5, 10, 22), (0., 3., 4., 5., 6., 8.)

def two(rng, n, d, dist):
    u = rng.normal(size=d); u /= np.linalg.norm(u); y = np.arange(n) % 2
    return rng.normal(size=(n, d)) + np.outer(y - .5, u) * dist, y

def job(a):
    seed, r, d, dist = a; rng = np.random.default_rng([seed, r, d, int(dist * 10)])
    X, y = two(rng, N, d, dist); tests, M = splits.study(rng, X)
    kept = {int(k): M[k] for t in tests for k in t['kids']}
    return dict(n=N, d=d, dist=dist, rep=r, tests=tests, kept=kept, groups=[np.flatnonzero(y == g).tolist() for g in (0, 1)])

def self_check():
    rng = np.random.default_rng(0)
    for d in DS:
        X, y = two(rng, N, d, 4.); m = [X[y == g].mean(0) for g in (0, 1)]
        assert X.shape == (N, d) and abs(np.linalg.norm(m[0] - m[1]) - 4) < 1.5
    print('self-check ok', flush=True)

if __name__ == '__main__':
    self_check(); seed, reps, procs = int(sys.argv[1]), int(float(sys.argv[2])), int(sys.argv[3]); t = time.time()
    J = [(seed, r, d, dist) for r in range(reps) for d in DS for dist in DISTS]
    with Pool(procs) as pool: R = list(pool.imap_unordered(job, J, chunksize=1))
    json.dump(R, open(f'dev-borderless-{seed}.json', 'w')); print(len(R), 'data sets', round(time.time() - t), 's', flush=True)
    import r2_rules; r2_rules.borderless_report(f'dev-borderless-{seed}.json')
