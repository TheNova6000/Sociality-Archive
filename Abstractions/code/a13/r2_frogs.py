"""Loop 3 R2 step C (2026-12-22): the full node study (splits.study, all three luck models, all four measures) on the frogs,
same sampling as round 7b (at most 12 syllables per recording, standardised), so every level rule can be scored offline.
Scores: per repeat, kept halves and species found (a kept half that matches one species at Jaccard >= 0.8), for each rule.
   r2_frogs.py <seed> <repeats> <processes>"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import json, time
from multiprocessing import Pool
import numpy as np
import frogs, splits, r2_rules
PER = 12

def job(a):
    seed, r, X, u, sp = a; rng = np.random.default_rng([seed, r]); K = len(sp)
    i = np.concatenate([rng.permutation(np.flatnonzero(u == k))[:PER] for k in range(K)]); X = frogs.scale(X[i]); s = sp[u[i]]
    tests, M = splits.study(rng, X); kept = {int(k): M[k] for t in tests for k in t['kids']}
    return dict(n=len(X), d=X.shape[1], rep=r, tests=tests, kept=kept, species=s.tolist())

def score(x, rule):
    b = r2_rules.boxes(x['tests'], x['n'], x['d'], rule); s = np.array(x['species']); found = set()
    for k, _, _ in b:
        m = set(x['kept'][str(k)] if str(k) in x['kept'] else x['kept'][k])
        for g in np.unique(s):
            G = set(np.flatnonzero(s == g).tolist())
            if len(m & G) >= .8 * len(m | G): found.add(int(g))
    return len(b), len(found)

if __name__ == '__main__':
    seed, reps, procs = int(sys.argv[1]), int(float(sys.argv[2])), int(sys.argv[3]); t = time.time()
    X, Y = frogs.load(); rec = np.unique(Y['RecordID']); u = np.searchsorted(rec, Y['RecordID'])
    names = np.unique(Y['Species']); sp = np.array([np.searchsorted(names, Y['Species'][u == k][0]) for k in range(len(rec))])
    with Pool(procs) as pool: R = pool.map(job, [(seed, r, X, u, sp) for r in range(reps)])
    json.dump(R, open(f'dev-r2frogs-{seed}.json', 'w')); print(len(R), 'repeats', round(time.time() - t), 's; species', len(names), flush=True)
    print('per repeat: kept halves / species found at Jaccard 0.8')
    for rule in r2_rules.RULES: print(f'  {rule:10s} ' + ' | '.join('%3d / %2d' % score(x, rule) for x in R), flush=True)
