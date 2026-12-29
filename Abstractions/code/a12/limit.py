"""Loop 2, V5: detection limit. Two equal Gaussian groups, centres dist apart, noise sd 1 per feature; A10 node study
read as Kimes and as round 8. Found = both groups matched by kept boxes at overlap 0.9.
   limit.py <seed> <scale: data sets per cell> <processes>"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
here = os.path.dirname(os.path.abspath(__file__))
for f in ('a09', 'a10'): sys.path.insert(1, os.path.join(here, '..', f))
import json, math, time
from multiprocessing import Pool
import numpy as np
import splits

NS, DS, DISTS = (60, 120, 240, 480), (2, 5, 10, 22), (1.5, 2., 3., 4., 5., 6., 8.)

def two(rng, n, d, dist):
    u = rng.normal(size=d); u /= np.linalg.norm(u); y = np.arange(n) % 2
    return rng.normal(size=(n, d)) + np.outer(y - .5, u) * dist, y

def kept(tests, M, n, d, rule):
    T = {t['node']: t for t in tests}; out = []; todo = [2 * n - 2]
    while todo:
        t = T.get(todo.pop())
        if t is None or t['p'][0][0] >= .05 * (t['size'] - 1) / (n - 1): continue
        if rule == 'round8' and t['raw'][2] < math.log(1 + math.sqrt(8 / d)): continue
        for kid, size, last in zip(t['kids'], t['kid_sizes'], t['lasts']):
            if size >= 5 and (rule == 'kimes' or last >= .7): out.append(set(M[kid]))
            todo.append(kid)
    return out

def job(a):
    seed, r, n, d, dist = a; rng = np.random.default_rng([seed, r, n, d, int(dist * 10)])
    X, y = two(rng, n, d, dist); tests, M = splits.study(rng, X); G = [set(np.flatnonzero(y == g)) for g in (0, 1)]
    res = {}
    for rule in ('kimes', 'round8'):
        B = kept(tests, M, n, d, rule); res[rule] = all(any(len(b & g) >= .9 * len(b | g) for b in B) for g in G)
    return dict(n=n, d=d, dist=dist, rep=r, **res)

def self_check():
    rng = np.random.default_rng(0)
    for n in NS:
        for d in DS:
            X, y = two(rng, n, d, 3.); m = [X[y == g].mean(0) for g in (0, 1)]
            assert X.shape == (n, d) and abs(np.linalg.norm(m[0] - m[1]) - 3) < 1.5 + 6 * math.sqrt(d / n)
    print('self-check ok', flush=True)

if __name__ == '__main__':
    self_check(); seed, reps, procs = int(sys.argv[1]), int(float(sys.argv[2])), int(sys.argv[3]); t = time.time()
    J = [(seed, r, n, d, dist) for r in range(reps) for n in NS for d in DS for dist in DISTS]
    with Pool(procs) as pool: R = list(pool.imap_unordered(job, J, chunksize=1))
    json.dump(R, open(f'dev-limit-{seed}.json', 'w'))
    for rule in ('kimes', 'round8'):
        print(f'\n{rule}: share found by dist, and the smallest dist found in >= 80% (bound = sqrt(4 sqrt(d/n)))')
        for d in DS:
            for n in NS:
                c = {dist: np.mean([x[rule] for x in R if x['n'] == n and x['d'] == d and x['dist'] == dist]) for dist in DISTS}
                lim = next((dist for dist in DISTS if c[dist] >= .8), None)
                print(f'  d={d:2d} n={n:3d}: ' + ' '.join(f'{c[k]:.2f}' for k in DISTS) + f' | limit {lim} | bound {math.sqrt(4 * math.sqrt(d / n)):.2f}', flush=True)
    print(len(R), 'data sets', round(time.time() - t), 's', flush=True)
