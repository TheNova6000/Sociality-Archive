"""A10 round 6: groups (like species) made of collection units (like recordings), each unit inside ONE group. Can we find the groups and not be fooled by the units?   nested.py <first seed> <repeats> <processes>"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import json, math, sys, time
from multiprocessing import Pool
import numpy as np
import data, splits

def find(rng, X, least=.7, wide=3., alpha=.05):
    """The rule fixed in round 5. Returns the member lists of the boxes."""
    n = len(X); tests, M = splits.study(rng, X); T = {t['node']: t for t in tests}; out = []; todo = [2 * n - 2]
    while todo:
        t = T.get(todo.pop())
        if t is None or t['raw'][2] < math.log(wide) or t['p'][0][0] >= alpha * (t['size'] - 1) / (n - 1): continue
        for kid, size, last in zip(t['kids'], t['kid_sizes'], t['lasts']):
            if size >= 5 and last >= least: out.append(sorted(M[kid]))
            todo.append(kid)
    return out

def units_in(box, u, share=.9):
    """Units that lie at least 90% inside the box."""
    return [int(k) for k in np.unique(u[box]) if (u[box] == k).sum() >= share * (u == k).sum()]

def job(a):
    seed, r, U, noise, kind, per = a; d = (2, 10)[r % 2]; rng = np.random.default_rng([seed, r, U, int(100 * noise), kind == 'groups'])
    if kind == 'groups':
        for _ in range(20):                                                             # rarely, 5 centres do not fit in 2 features: draw again
            try: C, labs = data.planted(rng, n=U, d=d, levels=1); break
            except RuntimeError: pass
        g = labs[0]
    else: C, g = rng.normal(size=(U, d)), np.zeros(U, int)                              # units only, no groups
    u = np.repeat(np.arange(U), per); X = C[u] + noise * rng.normal(size=(U * per, d))
    mean = np.array([X[u == k].mean(0) for k in range(U)]); true = [set(np.flatnonzero(g == k)) for k in range(g.max() + 1)] if kind == 'groups' else []
    raw = [units_in(b, u) for b in find(rng, X)]; flat = [units_in(b, u) for b in find(rng, X - mean[u])]; avg = find(rng, mean)
    W = {'as it is': raw, 'as it is, 3 or more units': [b for b in raw if len(b) >= 3], 'unit mean subtracted': flat, 'one point per unit': avg}
    same = lambda b, t: len(t & set(b)) >= .9 * len(t | set(b)); out = {}
    for name, B in W.items(): out[name] = dict(found=sum(any(same(b, t) for b in B) for t in true), kept=len(B), real=sum(any(same(b, t) for t in true) for b in B), one_unit=sum(len(b) == 1 for b in B))
    return dict(units=U, noise=noise, kind=kind, d=d, rep=r, groups=len(true), rules=out)

def table(R):
    for kind in ('groups', 'units only'):
        for noise in sorted({r['noise'] for r in R}):
            S = [r for r in R if r['kind'] == kind and r['noise'] == noise]; print(f'\n{kind}, spread inside a unit {noise} of the spread between units, {len(S)} data sets')
            for name in S[0]['rules']:
                q = [r['rules'][name] for r in S]; t = {k: sum(x[k] for x in q) for k in q[0]}; G = sum(r['groups'] for r in S)
                print(f'  {name:28}' + (f"groups found {t['found']}/{G}, " if G else '') + f"kept {t['kept']}, real groups {t['real']}, single units {t['one_unit']}, sets with a false box {sum(x['kept'] > x['real'] for x in q)}/{len(q)}")

if __name__ == '__main__':
    if sys.argv[1] == 'table': table([r for f in sys.argv[2:] for r in json.load(open(f))]); raise SystemExit
    seed, reps, procs = int(sys.argv[1]), int(float(sys.argv[2])), int(sys.argv[3]); t = time.time()
    J = [(seed, r, U, noise, k, 10) for r in range(reps) for U in (24, 48) for noise in (.1, .3, 1.) for k in ('groups', 'units only')]
    with Pool(procs) as pool: R = list(pool.imap_unordered(job, J, chunksize=1))
    json.dump(R, open(f'dev-nested-{seed}.json', 'w')); table(R); print(len(R), 'data sets', round(time.time() - t), 's', flush=True)
