"""EX2: Lumbermark's tree, cut into 2 to 60 groups, with the number of groups chosen without labels.   ex2.py <seed> <scale> <processors>
scale 1 = the 32 development sets and the same data with no groups as EX1; scale 0 = made-up stand-ins. Plan: docs/experiment-log-ex.md, EX2.
Saves, for every set, the tree, all cuts and every score, so any other rule for k can be tried from the file. Writes ex2.json."""
import json, os, sys, time, traceback, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
from multiprocessing import Pool
from sklearn.metrics import adjusted_rand_score, silhouette_score
import battery as A, judges as J, lumber as U
from ex1 import EMPTY, empty
warnings.filterwarnings('ignore')
KMAX = 60; HOW = ('gap', 'dbcv', 'dunn', 'sil')

def one(job):
    name, seed, scale = job; t = time.time(); r = np.random.default_rng([seed, sum(map(ord, name))])      # the same draw as in EX1
    try:
        kind = name.split(':')[1] if name.startswith('empty') else None; pub = {}
        if kind: X, labs = empty(kind, r), None
        else: X, labs, pub = A.load(name) if scale else A.standin(name, seed)
        X = X[:, X.var(0) > 0]; Xc = (X - X.mean(0)) / X.std(); n, d = Xc.shape; D = J.dist(Xc); km = min(KMAX, n // 5)
        cut, parent, order = U.cuts(U.tree(D), kmax=km + 1); t1 = time.time(); nb = J.near(D); ks = list(range(2, min(km, len(cut) + 1) + 1)); S = {q: [] for q in HOW[1:]}; ar = []
        for k in ks:
            y = U.groups(cut, parent, order, k); assert len(np.unique(y)) == k
            S['dbcv'].append(J.dbcv(D, y, d)); S['dunn'].append(J.dunn(D, y, nb=nb)); S['sil'].append(float(silhouette_score(D, y, metric='precomputed')))
            if labs: ar.append(A.best(labs, y))
        pick = {'gap': U.gap_k(cut), **{q: ks[int(np.argmax(v))] if ks else 1 for q, v in S.items()}}
        out = dict(name=name, seed=seed, n=n, d=d, ks=ks, scores=S, pick=pick, cuts=[c[0] for c in cut], cut_at=[c[1] for c in cut], parent=parent.tolist(), order=order.tolist(), seconds_tree=t1 - t)
        if labs:
            true = [len(set(y[y > 0])) for y in labs]; out.update(ar=ar, k_true=true, told_k=max((A.ar(y, U.groups(cut, parent, order, k)) for y, k in zip(labs, true) if k <= len(cut) + 1), default=0.))
            out['same_as_published'] = {h: {k: float(adjusted_rand_score(p, U.groups(cut, parent, order, k))) for k, p in by.items() if k <= len(cut) + 1} for h, by in pub.items() if h.startswith('Lumbermark') or h == 'fake'}
        out['seconds'] = time.time() - t; return out
    except Exception: return dict(name=name, seed=seed, error=traceback.format_exc())

def at(r, k): return r['ar'][r['ks'].index(k)] if k in r['ks'] else 0.

def report(R):
    B = [r for r in R if r.get('ar')]; E = [r for r in R if 'pick' in r and not r.get('ar')]; sv = lambda v: sum(x >= .95 for x in v)
    print('\nCHOICE OF k, solved, mean AR, sets solved | empty data: groups returned')
    for q, v in (('told k', [r['told_k'] for r in B]), ('best k', [max(r['ar']) for r in B]), *((h, [at(r, r['pick'][h]) for r in B]) for h in HOW)):
        print(f"{q:7s} {A.wilson(sv(v), len(v)):36s} {np.mean(v):.2f} {sorted(r['name'] for r, x in zip(B, v) if x >= .95)} | {sum(r['pick'][q] > 1 for r in E) if q in HOW else '-'}/{len(E)}")
    for h in sorted({h for r in B for h in r['same_as_published']}):
        v = {r['name']: min(r['same_as_published'][h].values()) for r in B if r['same_as_published'].get(h)}; print(f"same as {h}: AR >= .95 on {sv(v.values())} of {len(v)}, lowest {sorted((round(x, 2), m) for m, x in v.items())[:6]}")

if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
    if seed >= 9000: raise SystemExit('development only')
    import scipy, sklearn
    ver = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__); print(ver, flush=True)
    big = ('isolation', 'chameleon', 'a3', 'a2', 's1', 's2', 's3', 's4', 'stripes', 'engytime')
    jobs = [(n, seed, scale) for n in sorted(A.DEV if scale else ('blobs', 'ring', 'noisy', 'stretched'), key=lambda n: not n.startswith(big))]
    jobs += [(f'empty:{e}', seed + i, scale) for e in EMPTY for i in range(5 if scale else 1)]; R = []; t0 = time.time()
    with Pool(procs) as pool:
        for r in pool.imap_unordered(one, jobs, chunksize=1):
            R.append(r); json.dump(dict(versions=ver, records=R), open('ex2.json', 'w'))
            print(r['name'], r['seed'], 'ERROR ' + r['error'] if 'error' in r else f"n{r['n']} true k {r.get('k_true')} picks {r['pick']} " + (f"told k {r['told_k']:.2f} best {max(r['ar']):.2f} " + ' '.join(f"{q} {at(r, r['pick'][q]):.2f}" for q in HOW) if r.get('ar') else '') + f" [{r['seconds_tree']:.0f} of {r['seconds']:.0f} s, at {time.time() - t0:.0f} s]", flush=True)
    report(R); print('errors:', [r['name'] for r in R if 'error' in r])
