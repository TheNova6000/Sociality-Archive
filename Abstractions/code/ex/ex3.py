"""EX3: Lumbermark's tree, a split kept only if both sides beat luck on flat data.   ex3.py <seed> <scale> <processors>
scale 1 = the 32 development sets and EX1's data with no groups; scale 0 = made-up stand-ins. Plan: docs/experiment-log-ex.md, EX3.
Saves the two sides of every tree edge and the luck figures, so other rules can be tried from the file. Writes ex3.json."""
import json, os, sys, time, traceback, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
from multiprocessing import Pool
from sklearn.metrics import silhouette_score
import battery as A, judges as J, lumber as U, mass as S
from ex1 import EMPTY, empty
warnings.filterwarnings('ignore')
HOW = ('z-cuts', 'z-all', 'em-cuts', 'em-all'); TOP = 4000             # larger sets use the luck figures of 4,000 points

def data(name, seed, scale):
    r = np.random.default_rng([seed, sum(map(ord, name))]); kind = name.split(':')[1] if name.startswith('empty') else None      # the same draw as in EX1
    if kind: X, labs = empty(kind, r), None
    else: X, labs, _ = A.load(name) if scale else A.standin(name, seed)
    X = X[:, X.var(0) > 0]; return (X - X.mean(0)) / X.std(), labs

def flat(job): n, d, s, B = job; t = time.time(); return (n, d, s), dict(S.luck(n, d, B, np.random.default_rng([s, n, d])), seconds=time.time() - t)

def one(job):
    name, seed, X, labs, T = job; t = time.time()
    try:
        n, d = X.shape; D = J.dist(X); E = U.tree(D); c = S.core(D); o = S.sides(E, c, d); cut, _, _ = U.cuts(E, kmax=61); at = np.isin(E[:, 1].astype(int), [v for _, v in cut]); nb = J.near(D); out = {}
        for s, L in T.items():
            keep = {'z': S.zscore(o, L['r0']) > L['z'], 'em': S.runt_mass(o) > L['em']}
            for h in HOW:
                q, where = h.split('-'); y = S.split_at(E, keep[q] & (at | (where == 'all'))); g = out[f'{h}|{s}'] = dict(k=int(y.max()) + 1, sizes=sorted(np.bincount(y).tolist())[::-1][:80])
                if labs: g['ar'] = A.best(labs, y)
                if s == 1 and h == 'z-cuts' and y.max(): g.update(dunn=J.dunn(D, y, nb=nb), dbcv=J.dbcv(D, y, d), sil=float(silhouette_score(D, y, metric='precomputed')))
                if s == 1: g['labels'] = y.tolist()
        return dict(name=name, seed=seed, n=n, d=d, out=out, luck=T, has_labels=bool(labs), tree=[[int(a), int(b), float(f'{w:.6g}')] for a, b, w in E], sides=[[float(f'{v:.5g}') for v in x] for x in o], cut_at=[v for _, v in cut], k_true=[len(set(y[y > 0])) for y in labs] if labs else None, seconds=time.time() - t)
    except Exception: return dict(name=name, seed=seed, error=traceback.format_exc())

def report(R):
    B = [r for r in R if r.get('has_labels')]; E = [r for r in R if 'out' in r and not r['has_labels']]; print('\nRULE | luck seed, solved, mean AR, sets solved | empty data')
    for h in HOW:
        for s in (1, 2):
            v = {r['name']: r['out'][f'{h}|{s}']['ar'] for r in B}; e = {k: sum(r['out'][f'{h}|{s}']['k'] > 1 for r in E if r['name'].endswith(':' + k)) for k in EMPTY}
            print(f"{h:8s}|{s} {A.wilson(sum(x >= .95 for x in v.values()), len(v)):36s} {np.mean(list(v.values())):.2f} {sorted(n for n, x in v.items() if x >= .95)} | {sum(e.values())}/{len(E)} {e}")

if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
    if seed >= 9000: raise SystemExit('development only')
    import scipy, sklearn
    ver = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__); print(ver, flush=True); t0 = time.time()
    names = [(n, seed) for n in (A.DEV if scale else ('blobs', 'ring', 'noisy', 'stretched'))] + [(f'empty:{e}', seed + i) for e in EMPTY for i in range(5 if scale else 1)]
    data_ = {q: data(*q, scale) for q in names}; print(f'data ready at {time.time() - t0:.0f} s', flush=True); size = lambda X: (min(len(X), TOP), X.shape[1]); R = []
    with Pool(procs) as pool:
        L = {}
        for q, v in pool.imap_unordered(flat, sorted({(*size(X), s, 100 if scale else 20) for X, _ in data_.values() for s in (1, 2)}, reverse=True), chunksize=1): L[q] = v; print('luck', q, {a: round(b, 3) for a, b in v.items()}, f'at {time.time() - t0:.0f} s', flush=True)
        for r in pool.imap_unordered(one, [(*q, X, labs, {s: L[(*size(X), s)] for s in (1, 2)}) for q, (X, labs) in sorted(data_.items(), key=lambda v: -len(v[1][0]))], chunksize=1):
            R.append(r); json.dump(dict(versions=ver, records=R), open('ex3.json', 'w'))
            print(r['name'], r['seed'], 'ERROR ' + r['error'] if 'error' in r else f"n{r['n']} true k {r['k_true']} " + ' '.join(f"{h} k{g['k']}" + (f":{g['ar']:.2f}" if 'ar' in g else '') for h, g in r['out'].items() if h.endswith('|1')) + f" [{r['seconds']:.0f} s, at {time.time() - t0:.0f} s]", flush=True)
    report(R); print('errors:', [r['name'] for r in R if 'error' in r])
