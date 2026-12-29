"""A10 rounds 7 and 9: our rule on the frogs (round 9: width 1 + sqrt(8/features)), sorting boxes into confirmed, possible and collection.   frogs2.py <seed> <repeats> <processes>
confirmed: 3 or more whole recordings, and one point per recording shows the same box (overlap 0.8). possible: 3 or more whole recordings, items only. collection: fewer than 3."""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import json, math, sys, time
from multiprocessing import Pool
import numpy as np
import frogs
from nested import find, units_in
PER = 12                                                                               # at most this many syllables from each recording, so big ones do not dominate

def overlap(a, b): a, b = set(a), set(b); return len(a & b) / len(a | b)

def name(box, YM):
    """Which known group is this set of recordings closest to?"""
    return max(((round(overlap(box, np.flatnonzero(YM[l] == g)), 2), l, int(g)) for l in ('Species', 'Genus', 'Family') for g in np.unique(YM[l])), key=lambda t: t[0])

def job(a):
    seed, r, X, u, YM = a; rng = np.random.default_rng([seed, r]); K = len(YM['Species'])
    mean = frogs.scale(np.array([X[u == k].mean(0) for k in range(K)])); avg = find(rng, mean, wide=1 + math.sqrt(8 / mean.shape[1]))
    i = np.concatenate([rng.permutation(np.flatnonzero(u == k))[:PER] for k in range(K)]); out = []
    A = frogs.scale(X[i])
    for b in find(rng, A, wide=1 + math.sqrt(8 / A.shape[1])):
        w = units_in(b, u[i]); kind = 'collection' if len(w) < 3 else 'confirmed' if any(overlap(w, c) >= .8 for c in avg) else 'possible'
        out.append(dict(kind=kind, items=len(b), recordings=len(w), touches=len(np.unique(u[i][b])), closest=name(w, YM) if w else None))
    return dict(rep=r, items=len(i), one_point_per_recording=[dict(recordings=len(c), closest=name(c, YM)) for c in avg], boxes=out)

if __name__ == '__main__':
    seed, reps, procs = int(sys.argv[1]), int(float(sys.argv[2])), int(sys.argv[3]); t = time.time(); X, Y = frogs.load()
    rec = np.unique(Y['RecordID']); u = np.searchsorted(rec, Y['RecordID']); YM = {l: np.array([Y[l][u == k][0] for k in range(len(rec))]) for l in ('Species', 'Genus', 'Family')}
    with Pool(procs) as pool: R = list(pool.imap_unordered(job, [(seed, r, X, u, YM) for r in range(reps)]))
    json.dump(dict(species_sizes=np.bincount(YM['Species']).tolist(), runs=R), open(f'dev-frogs2-{seed}.json', 'w'))
    for r in sorted(R, key=lambda r: r['rep']): print(r['rep'], 'per recording:', [(c['recordings'], c['closest']) for c in r['one_point_per_recording']], '| items:', [(b['kind'], b['recordings'], b['touches'], b['closest']) for b in r['boxes']], flush=True)
    print(round(time.time() - t), 's', flush=True)
