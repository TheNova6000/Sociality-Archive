"""EX4: A09's luck rule for levels on Ward's tree and on Lumbermark's tree, beside PLSCAN's layers.   ex4.py <seed> <scale> <processors>
Made-up data only; scale 1 = 20 sets per kind and 99 luck sets per model, less = fewer. Plan: docs/experiment-log-ex.md, EX4. Writes ex4.json."""
import json, os, sys, time, traceback
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
from multiprocessing import Pool
from sklearn.metrics import adjusted_rand_score
import data as A9, zoom as Z
from levels import decide, surrogate
from trees import link
TREES = {'ward': lambda X: link(X, 'ward'), 'new-tree': Z.new_tree}; NONE = ('round', 'stretched', 'flat', 'skewed', 'heavy', 'curve', 'ring')
KINDS = [f'{k} {l}' for k, l in (('round', 1), ('round', 2), ('round', 3), ('rings', 1), ('rings', 2), ('bars', 1), ('bars', 2))] + [f'none:{k}' for k in NONE]
ar = lambda a, b: float(adjusted_rand_score(a, b))

def make(kind, seed, i, n):
    r = np.random.default_rng([seed, i, sum(map(ord, kind))])
    if kind.startswith('none:'): return A9.empty(r, kind[5:], n, 2), [], r
    k, l = kind.split(); X, labs = A9.planted(r, n, 2, int(l)) if k == 'round' else Z.shapes(r, k, int(l), n); return X, labs, r

def one(job):
    kind, seed, i, n, B = job; t = time.time()
    try:
        X, labs, r = make(kind, seed, i, n); ks = [int(y.max()) + 1 for y in labs]; out = {}; luck = {q: [surrogate(r, X, q) for _ in range(B)] for q in ('gauss', 'flat')}
        for name, f in TREES.items():
            v, cut = f(X); N = {q: np.array([f(Y)[0] for Y in L]) for q, L in luck.items()}; found = decide(v, N)
            out[name] = dict(found=found, v=[round(float(x), 4) for x in v], bar={q: float(np.quantile(W[:, 2:31].max(1), .95)) for q, W in N.items()}, at_k=[ar(y, cut(k)) for y, k in zip(labs, ks)], best=[max(ar(y, cut(k)) for k in range(2, 33)) for y in labs])
            out[name].update(level=[k in found and a >= .9 for k, a in zip(ks, out[name]['at_k'])], exact=(sorted(found) == sorted(set(ks)) and min(out[name]['at_k']) >= .9) if labs else not found)
        P, Q = Z.layers(X), Z.layers(X, every=True); g = [[ar(y, p) for p in P] for y in labs]; out['plscan'] = dict(found=[int(p.max()) + 1 for p in P], best=[max(ar(y, p) for p in Q) if Q else 0. for y in labs], level=[bool(a) and max(a) >= .9 for a in g])
        out['plscan']['exact'] = (all(out['plscan']['level']) and len(P) == len(labs)) if labs else not [p for p in P if p.max() > 0]
        return dict(kind=kind, i=i, n=len(X), ks=ks, out=out, seconds=time.time() - t)
    except Exception: return dict(kind=kind, i=i, error=traceback.format_exc())

def report(R):
    print('\nKIND, sets | per method: exact | all levels found | all levels held by the tree at some k | mean number of levels reported')
    G = {k: [r for r in R if r['kind'] == k and 'out' in r] for k in KINDS}; G.update({'ALL round': [r for k in KINDS[:3] for r in G[k]], 'ALL shapes': [r for k in KINDS[3:7] for r in G[k]], 'ALL none, no curve or ring': [r for k in KINDS[7:12] for r in G[k]], 'ALL curve and ring': [r for k in KINDS[12:] for r in G[k]]})
    for k, q in G.items():
        if q: print(f'{k:27s} {len(q):3d} | ' + ' | '.join(f"{m} {np.mean([r['out'][m]['exact'] for r in q]):.2f} {np.mean([all(r['out'][m]['level']) for r in q]) if q[0]['ks'] else -1:.2f} {np.mean([min(r['out'][m]['best']) >= .9 for r in q]) if q[0]['ks'] else -1:.2f} {np.mean([len(r['out'][m]['found']) for r in q]):.1f}" for m in ('new-tree', 'ward', 'plscan')))

if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
    if seed >= 9000: raise SystemExit('development only')
    import scipy, sklearn
    ver = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__); print(ver, flush=True); full = scale >= 1; t0 = time.time(); R = []
    jobs = [(k, seed, i, 600 if full else 300, 99 if full else 19) for i in range(20 if full else 1) for k in KINDS]
    with Pool(procs) as pool:
        for r in pool.imap_unordered(one, jobs, chunksize=1):
            R.append(r); print(r['kind'], r['i'], 'ERROR ' + r['error'] if 'error' in r else f"true {r['ks']} new {r['out']['new-tree']['found']} ward {r['out']['ward']['found']} plscan {r['out']['plscan']['found']} [{r['seconds']:.1f} s, at {time.time() - t0:.0f} s]", flush=True)
    json.dump(dict(versions=ver, records=R), open('ex4.json', 'w')); report(R); print('errors:', [r['kind'] for r in R if 'error' in r])
