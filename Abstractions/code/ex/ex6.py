"""EX6: merge many answers (evidence accumulation) and add the merge to the pool.   ex6.py <seed> <scale> <processors>
scale 1 = the 32 development sets and EX1's data with no groups (same draws); scale 0 = made-up stand-ins. Plan: docs/experiment-log-ex.md, EX6.
Saves every answer and score. Writes ex6.json."""
import json, os, sys, time, traceback, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
from multiprocessing import Pool
from scipy.cluster.hierarchy import linkage
from sklearn.metrics import adjusted_rand_score
import battery as A, evid as V, ground as G, judges as J, lumber as U, mass as S
from bars5 import BARS
from ex1 import EMPTY
from ex3 import data
warnings.filterwarnings('ignore')
FIVE = ('hdbscan-1pc', 'gmm-bic', 'kmeans-sil', 'own-ground', 'eac'); RUNS = 200
ar = lambda a, b: float(adjusted_rand_score(a, b)); tidy = lambda y: np.unique(y, return_inverse=True)[1]

def own(X, D):
    n, d = X.shape; E = U.tree(D); bars = BARS.get((min(n, 4000), d)) or G_bars(n, d); return S.split_at(E, G.keep(G.both(E, S.core(D), G.inverse_dimension(D), d, max(5, n // 100)), bars))

def G_bars(n, d): return {('line' if q == 1 else q): G.ground(n, q, max(5, n // 100), 20, np.random.default_rng([5, n, q])) for q in range(1, d + 1)}      # stand-ins only

def one(job):
    name, seed, scale, X, labs = job; t = time.time()
    try:
        n, d = X.shape; least = max(5, n // 100); D = J.dist(X); P = {m: tidy(y) for m, y in A.baselines(X, labs, linkage(X, 'ward')).items()}; P['own-ground'] = own(X, D); t1 = time.time(); told = {}; life = {}
        for s in (1, 2):
            C = V.votes(V.kmeans_answers(X, RUNS if scale else 40, np.random.default_rng([6, s, seed, n]))); Z = V.tree(C, 'single'); tag = '' if s == 1 else '|2'
            P['eac' + tag], life['eac' + tag] = V.cut(Z, C, least); P['eac-pub' + tag], life['eac-pub' + tag] = V.cut(Z)
            if s == 1 and labs:                                       # ceilings: how good is the best cut, whatever its number of groups
                told['single'] = max(A.best(labs, V.groups(Z, n - k, C, 1)) for k in range(2, min(61, n)))
                Za = V.tree(C, 'average'); told['average'] = max(A.best(labs, V.groups(Za, n - k, C, 1)) for k in range(2, min(61, n)))
            del C
        t2 = time.time(); Q = [P[m] for m in FIVE]; C = V.votes(Q, V.trust(Q)); P['merge'], life['merge'] = V.cut(V.tree(C, 'average')); del C
        agree = {m: float(np.mean([ar(P[m], P[o]) for o in FIVE if o != m])) for m in FIVE}; nb = J.near(D)
        return dict(name=name, seed=seed, n=n, d=d, has_labels=bool(labs), k_true=[len(set(y[y > 0])) for y in labs] if labs else None, k={m: int(y.max()) + 1 for m, y in P.items()}, ar={m: A.best(labs, y) for m, y in P.items()} if labs else None,
                    dunn={m: J.dunn(D, P[m], nb=nb) for m in (*FIVE, 'merge', 'eac|2') if P[m].max()}, agree=agree, told=told, life=life, labels={m: y.tolist() for m, y in P.items()}, seconds=[round(t1 - t), round(t2 - t1), round(time.time() - t2)])
    except Exception: return dict(name=name, seed=seed, error=traceback.format_exc())

def choose(r, how):
    """The name of the chosen answer, or None for 'no groups'."""
    if how == 'always-H': return FIVE[0] if r['k'][FIVE[0]] > 1 else None
    if how in ('eac', 'eac-pub', 'eac|2', 'own-ground'): return how if r['k'][how] > 1 else None
    if r['k']['own-ground'] == 1: return None
    if how == 'merge': return how if r['k'][how] > 1 else None
    ok = [m for m in (FIVE[:4] if how == 'pool-4' else FIVE) if r['k'][m] > 1]; return max(ok, key=lambda m: (r['agree'] if how == 'middle' else r['dunn'])[m])
HOW = ('always-H', 'own-ground', 'eac', 'eac|2', 'eac-pub', 'pool-4', 'pool-5', 'merge', 'middle')

def report(R):
    R = [r for r in R if 'k' in r]; B = [r for r in R if r['has_labels']]; E = [r for r in R if not r['has_labels']]; print('\nMETHOD | solved, mean AR | empty data')
    for h in HOW:
        v = {r['name']: r['ar'][m] if (m := choose(r, h)) else 0. for r in B}; e = {k: sum(choose(r, h) is not None for r in E if r['name'].endswith(':' + k)) for k in EMPTY}
        print(f"{h:10s} {A.wilson(sum(x >= .95 for x in v.values()), len(v)):36s} {np.mean(list(v.values())):.2f} {sorted(n for n, x in v.items() if x >= .95)} | {sum(e.values())}/{len(E)} {e}")
    print('one of the five right', sum(max(r['ar'][m] for m in FIVE) >= .95 for r in B), '| best cut, single', sum(r['told']['single'] >= .95 for r in B), 'average', sum(r['told']['average'] >= .95 for r in B))

if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
    if seed >= 9000: raise SystemExit('development only')
    import scipy, sklearn
    ver = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__); print(ver, flush=True); full = int(scale >= 1); t0 = time.time(); R = []
    names = [(n, seed) for n in (A.DEV if full else ('blobs', 'ring', 'noisy', 'stretched'))] + [(f'empty:{e}', seed + i) for e in EMPTY for i in range(5 if full else 1)]
    jobs = [(*q, full, *data(*q, full)) for q in names]; jobs.sort(key=lambda j: -len(j[3])); print(f'data ready at {time.time() - t0:.0f} s', flush=True)
    with Pool(procs) as pool:
        for r in pool.imap_unordered(one, jobs, chunksize=1):
            R.append(r); print(r['name'], r['seed'], 'ERROR ' + r['error'] if 'error' in r else f"n{r['n']} true k {r['k_true']} " + ' '.join(f"{m} {r['k'][m]}" + (f":{r['ar'][m]:.2f}" if r['ar'] else '') for m in (*FIVE, 'merge')) + f" {r['seconds']} at {time.time() - t0:.0f} s", flush=True)
            json.dump(dict(versions=ver, records=R), open('ex6.json', 'w'))
    report(R); print('errors:', [r['name'] for r in R if 'error' in r])
