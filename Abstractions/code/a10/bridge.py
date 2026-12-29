"""A10 round 12, idea I11: does a gap measured at the closest 5% of border items (gap5) survive a few bridging items
better than the single closest pair (gap)?   bridge.py <seed> <repeats> <processes>
Data: planted boxes (A09 maker, 1 or 2 levels, gap 4) with 0, 2 or 8 bridge items placed on the line between two
top-level centres; plus the 12 empty shapes. 240 points, 5 and 10 features.
Rule: Kimes at 5% + width check + lasting 0.7 + size 5, top-down, stop at a failed split (round 8), reading either
gap (min pair, width 1 + sqrt(8/d)) or gap5 at widths W5 (several, so the width can be chosen on these seeds
and confirmed on fresh ones). A true box is found if a kept box matches it at overlap 0.9, bridge items ignored."""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import json, math, sys, time
from multiprocessing import Pool
import numpy as np
import data, splits

W5 = (1.5, 2., 2.5, 3., 4., 5.)
BRIDGES = (0, 2, 8)

def bridged(rng, d, levels, k):
    X, labs = data.planted(rng, n=240, d=d, levels=levels, sep=4.)
    top = labs[0]; g = rng.choice(np.unique(top), 2, replace=False)
    a, b = X[top == g[0]].mean(0), X[top == g[1]].mean(0)
    t = (np.arange(1, k + 1) / (k + 1))[:, None]
    B = a + t * (b - a) + rng.normal(0, 1, (k, d))
    return np.vstack([X, B]), labs, len(X)

def read(tests, M, n, which, wide):
    T = {t['node']: t for t in tests}; out = []; todo = [2 * n - 2]
    while todo:
        t = T.get(todo.pop())
        if t is None: continue
        if t['raw'][which] < math.log(wide) or t['p'][0][0] >= .05 * (t['size'] - 1) / (n - 1): continue
        for kid, size, last in zip(t['kids'], t['kid_sizes'], t['lasts']):
            if size >= 5 and last >= .7: out.append(set(M[kid]))
            todo.append(kid)
    return out

def job(a):
    seed, r, d, kind, L, k = a; rng = np.random.default_rng([seed, r, d, L, k, sum(map(ord, kind))])
    if L: X, labs, n0 = bridged(rng, d, L, k)
    else: X = splits.new_shape(rng, kind, 240, d) if kind in splits.NEW else data.empty(rng, kind, n=240, d=d); labs, n0 = [], 240
    tests, M = splits.study(rng, X); n = len(X); real = set(range(n0))
    truth = {}
    for y in labs:
        for g in np.unique(y): truth.setdefault(frozenset(np.flatnonzero(y == g)), 1)
    truth = [t for t in truth if len(t) < n0]
    def score(boxes):
        found = sum(any(len((b & real) & t) >= .9 * len((b & real) | t) for b in boxes) for t in truth)
        return dict(kept=len(boxes), found=int(found))
    ways = {'gap': score(read(tests, M, n, 2, 1 + math.sqrt(8 / d)))}
    for w in W5: ways[f'gap5 {w}'] = score(read(tests, M, n, 3, w))
    return dict(kind=kind, d=d, levels=L, bridges=k, rep=r, true=len(truth), ways=ways)

if __name__ == '__main__':
    seed, reps, procs = int(sys.argv[1]), int(float(sys.argv[2])), int(sys.argv[3]); t = time.time()
    shapes = splits.EMPTY + splits.NEW
    J = [(seed, r, d, s, 0, 0) for r in range(reps) for d in (5, 10) for s in shapes] + \
        [(seed, r, d, 'easy', L, k) for r in range(reps) for d in (5, 10) for L in (1, 2) for k in BRIDGES]
    with Pool(procs) as pool: R = list(pool.imap_unordered(job, J, chunksize=1))
    json.dump(R, open(f'dev-bridge-{seed}.json', 'w'))
    names = list(R[0]['ways'])
    print(f'{"way":10s}' + ''.join(f'{"found, "+str(k)+" bridges":>20s}' for k in BRIDGES) + f'{"empty with a box":>20s}')
    for w in names:
        row = f'{w:10s}'
        for k in BRIDGES:
            P = [x for x in R if x['levels'] and x['bridges'] == k]
            row += f'{sum(x["ways"][w]["found"] for x in P):>9d} of {sum(x["true"] for x in P):<6d}    '
        E = [x for x in R if not x['levels']]
        row += f'{sum(x["ways"][w]["kept"] > 0 for x in E):>9d} of {len(E):<6d}'
        print(row, flush=True)
    print(len(R), 'data sets', round(time.time() - t), 's', flush=True)
