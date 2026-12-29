"""A10 round 11: published methods next to ours on the frogs, same samples.   frog_baselines.py <seed> <repeats> <processes>
Each repeat: at most 12 syllables per recording (as frogs2.py). One Kimes-style study of the tree, then four ways to read boxes:
  ours      : Kimes at 5% + width 1 + sqrt(8/d) + lasting 0.7 + size 5 (round 8 rule)
  kimes     : Kimes et al. 2017 as published: Gaussian luck, spread share, Meinshausen bar; boxes = halves of passed splits, size 5
  lasts     : TBEST-like (Sun & Krasnitz 2014): how long a branch lasts, Gaussian luck, same bar and descent
  hdbscan   : sklearn HDBSCAN, min_cluster_size 5 and 12 (flat clusters)
Score: a species is found if some box has Jaccard overlap 0.8 or more with that species' items in the sample.
A box is 'collection' if fewer than 3 whole recordings lie in it (90% of a recording's items)."""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import json, math, sys, time
from multiprocessing import Pool
import numpy as np
from sklearn.cluster import HDBSCAN
import frogs, splits
from nested import units_in
PER = 12

def jac(a, b): a, b = set(a), set(b); return len(a & b) / len(a | b)

def read(tests, M, n, need, wide=None, least=0.):
    T = {t['node']: t for t in tests}; out = []; todo = [2 * n - 2]
    S = {'spread': 0, 'lasts': 1, 'gap': 2}
    while todo:
        t = T.get(todo.pop())
        if t is None: continue
        bar = .05 * (t['size'] - 1) / (n - 1)
        if wide is not None and t['raw'][2] < math.log(wide): continue
        if any(t['p'][0][S[s]] >= bar for s in need): continue
        for kid, size, last in zip(t['kids'], t['kid_sizes'], t['lasts']):
            if size >= 5 and last >= least: out.append(sorted(M[kid]))
            todo.append(kid)
    return out

def score(boxes, sp, u):
    best = {int(s): max([jac(b, np.flatnonzero(sp == s)) for b in boxes] or [0.]) for s in np.unique(sp)}
    coll = sum(len(units_in(b, u)) < 3 for b in boxes)
    return dict(boxes=len(boxes), collection=coll, found=sorted(s for s, v in best.items() if v >= .8), best={k: round(v, 2) for k, v in best.items()})

def job(a):
    seed, r, X, u, S = a; rng = np.random.default_rng([seed, r]); K = u.max() + 1
    i = np.concatenate([rng.permutation(np.flatnonzero(u == k))[:PER] for k in range(K)])
    A = frogs.scale(X[i]); ui, si = u[i], S[i]; n = len(A); d = A.shape[1]
    tests, M = splits.study(rng, A)
    ways = dict(ours=read(tests, M, n, ['spread'], wide=1 + math.sqrt(8 / d), least=.7),
                kimes=read(tests, M, n, ['spread']),
                lasts=read(tests, M, n, ['lasts']))
    for m in (5, 12):
        lab = HDBSCAN(min_cluster_size=m).fit(A).labels_
        ways[f'hdbscan {m}'] = [np.flatnonzero(lab == g).tolist() for g in np.unique(lab) if g >= 0]
    return dict(rep=r, items=n, **{k: score(v, si, ui) for k, v in ways.items()})

if __name__ == '__main__':
    seed, reps, procs = int(sys.argv[1]), int(float(sys.argv[2])), int(sys.argv[3]); t = time.time(); X, Y = frogs.load()
    rec = np.unique(Y['RecordID']); u = np.searchsorted(rec, Y['RecordID']); S = np.asarray(Y['Species'])
    with Pool(procs) as pool: R = list(pool.imap_unordered(job, [(seed, r, X, u, S) for r in range(reps)]))
    R.sort(key=lambda r: r['rep']); json.dump(dict(runs=R), open(f'dev-frog-baselines-{seed}.json', 'w'))
    for w in ('ours', 'kimes', 'lasts', 'hdbscan 5', 'hdbscan 12'):
        f = [len(r[w]['found']) for r in R]; b = [r[w]['boxes'] for r in R]; c = [r[w]['collection'] for r in R]
        ever = sorted({s for r in R for s in r[w]['found']})
        print(f'{w:11s} species found per repeat {f}  | boxes {sum(b)} of which collection {sum(c)} | species ever found {ever}', flush=True)
    print(round(time.time() - t), 's', flush=True)
