"""Number 13: cut fine, then join by overlap (card C31). Plan: docs/experiment-log-ex.md, number 13.   ex13.py <seed> <scale> <processors>
Parts: A = EX11's draws (seed 8601, first 40 x scale per family), F = fresh draws (the given seed), E = EX1's 35 empty sets, B = 32 development sets, R = 9 real sets. scale < 1: no download, few sets.
Answers: knob (the paper's), touch (second version alone), hdb (HDBSCAN 1%), ks (k-means with silhouette, 2 to 20). best = best cut of the second version's tree, chosen with the labels (a ceiling). Writes ex13.json."""
import json, os, sys, time, traceback, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
from multiprocessing import Pool
from sklearn.cluster import HDBSCAN, KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
import answers as Q, battery as A, knob as K, panel, worlds as W
from ex1 import EMPTY, empty
from ex11 import REAL
warnings.filterwarnings('ignore')

def one(job):
    part, name, i, seed, scale = job; t = time.time()
    try:
        if part in 'AF': X, y = W.make(name, np.random.default_rng([seed, i, W.FAMILIES.index(name)])); labs = [y]
        elif part == 'B': X, labs, _ = A.load(name)
        elif part == 'E': X = empty(name, np.random.default_rng([8101 + i, sum(map(ord, 'empty:' + name))])); labs = [np.ones(len(X), int)]
        else: X, y = panel.load(name, 8101); labs = [np.unique(y, return_inverse=True)[1] + 1]
        s = lambda l: float(max(adjusted_rand_score(y[y > 0], l[y > 0]) for y in labs)); Z = Q.scaled(X); L, info = {}, {}; sec = {}
        L['knob'], info['knob'] = K.knob(X); sec['knob'] = round(time.time() - t, 1); L['touch'], info['touch'] = K.touch(X)
        L['hdb'] = Q.fill(Z, HDBSCAN(min_cluster_size=max(5, int(len(X) * .01)), copy=True).fit_predict(Z)); P = [KMeans(k, n_init=10, random_state=0).fit_predict(Z) for k in range(2, 21)]; L['ks'] = max(P, key=lambda l: silhouette_score(Z, l, sample_size=min(len(Z), 3000), random_state=0))
        z, E = K.tree(X); c = [s(K.cut(z, E, q)) for q in range(len(E) + 1)]; sec['all'] = round(time.time() - t, 1)
        return dict(part=part, name=name, i=i, n=len(X), d=X.shape[1], k=[len(set(y[y > 0])) for y in labs], ar={m: s(l) for m, l in L.items()}, said={m: int(len(set(l.tolist()))) for m, l in L.items()}, best=max(c), best_k=len(E) + 1 - int(np.argmax(c)), info=info, seconds=sec, **({'labels': {m: np.asarray(l).astype(int).tolist() for m, l in L.items()}} if part in 'BR' else {}))
    except Exception: return dict(part=part, name=name, i=i, error=traceback.format_exc())

if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); m = max(1, int(round(40 * scale))); full = scale >= 1
    if seed >= 9000: raise SystemExit('development only')
    J = [('B', b, 0, seed, scale) for b in (A.DEV if full else ())] + [('R', b, 0, seed, scale) for b in (REAL if full else ('iris',))] + [('E', k, i, seed, scale) for k in EMPTY for i in range(5 if full else 1)] + [(p, f, i, s, scale) for p, s in (('A', 8601), ('F', seed)) for i in range(m) for f in W.FAMILIES]; R = []; print(len(J), 'sets', flush=True)
    with Pool(procs) as pool:
        for r in pool.imap_unordered(one, J, chunksize=1):
            R.append(r)
            if 'error' in r: print('ERROR', r['part'], r['name'], r['i'], r['error'][-400:], flush=True)
            elif len(R) % 50 == 0 or r['part'] in 'BR': print(r['part'], r['name'], r['n'], {a: round(v, 2) for a, v in r['ar'].items()}, 'best %.2f' % r['best'], r['seconds'], f'at {time.time() - t0:.0f} s', flush=True)
            json.dump(R, open('ex13.json', 'w')) if len(R) % 100 == 0 else None
    json.dump(dict(records=R), open('ex13.json', 'w')); G = [r for r in R if 'error' not in r]
    for p in 'AFEBR':
        v = [r for r in G if r['part'] == p]
        if v: print(p, len(v), {a: round(float(np.mean([r['ar'][a] for r in v])), 3) for a in v[0]['ar']}, 'best cut %.3f' % np.mean([r['best'] for r in v]))
    print('errors', len(R) - len(G), f'| {time.time() - t0:.0f} s')
