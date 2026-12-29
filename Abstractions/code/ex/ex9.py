"""EX9: the coarsest level of own-strict as the single answer ("own-top").   ex9.py <seed> <scale> <processors>
Part T: thick made-up shapes (thick.py), 1,000 and 3,000 points. Part R: the 9 real sets of loop 5 (needs internet). Plan: docs/experiment-log-ex.md, EX9.
scale 1 = the full run, 0 = one set per kind and no download. Saves every answer. Writes ex9.json."""
import json, os, sys, time, traceback, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
from multiprocessing import Pool
from scipy.cluster.hierarchy import linkage
from sklearn.metrics import adjusted_rand_score
import battery as A, ground as G, judges as J, lumber as U, mass as S, panel, thick as K
from bars5 import BARS
warnings.filterwarnings('ignore')
REAL = ('iris', 'wine', 'cancer', 'digits', 'seeds', 'glass', 'ecoli', 'yeast', 'penguins'); TOP = 8; FACTORS = (1.5, 2., 3.)      # local dimensions above TOP are judged as TOP
least = lambda n: max(5, n // 100); tidy = lambda y: np.unique(y, return_inverse=True)[1]
ar = lambda a, b: float(adjusted_rand_score(a, b))

def bar(job): n, q, B = job; return (n, q), G.ground(n, q, least(n), B, np.random.default_rng([5, n, q]))

def levels(E, ok, factor):
    w = np.sort(E[ok, 2])[::-1]; return [i + 2 for i in range(len(w)) if i == len(w) - 1 or w[i] > factor * w[i + 1]]

def one(job):
    part, kind, n, i, X, y, bars = job; t = time.time()
    try:
        n, d = X.shape; D = J.dist(X); E = U.tree(D); q = min(d, TOP); o = G.both(E, S.core(D), np.maximum(G.inverse_dimension(D), 1 / q), q, least(n)); P = {}; ok = G.keep(o, bars, True); e = np.flatnonzero(ok)[np.argsort(-E[ok, 2], kind='stable')]
        at = lambda k: S.split_at(E, np.isin(np.arange(len(E)), e[:k - 1])); P['own-ground'] = S.split_at(E, G.keep(o, bars)); P['own-strict'] = S.split_at(E, ok); lv = {f: levels(E, ok, f) for f in FACTORS}
        for f in FACTORS: P[f'own-top{f:g}'] = at(lv[f][0]) if lv[f] else P['own-strict']
        B = A.baselines(X, [y] if y is not None else [], linkage(X, 'ward')); P.update({m: tidy(B[m]) for m in ('hdbscan-1pc', 'gmm-bic', 'kmeans-sil')}); nb = J.near(D)
        return dict(part=part, kind=kind, n=n, d=d, i=i, y=None if y is None else tidy(y).tolist(), levels={str(f): v for f, v in lv.items()}, k={m: int(p.max()) + 1 for m, p in P.items()}, ar=None if y is None else {m: ar(y, p) for m, p in P.items()}, dunn={m: J.dunn(D, p, nb=nb) for m, p in P.items() if p.max()}, length=[float(E[j, 2]) for j in e], labels={m: p.tolist() for m, p in P.items()}, seconds=round(time.time() - t, 1))
    except Exception: return dict(part=part, kind=kind, n=n, i=i, error=traceback.format_exc())

if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); full = scale >= 1; t0 = time.time(); R = []
    if seed >= 9000: raise SystemExit('development only')
    import scipy, sklearn; ver = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__); print(ver, flush=True); todo = []
    for n in (1000, 3000) if full else (1000,):
        for k in K.GROUPS + K.NONE:
            for i in range((12 if n == 1000 else 8) if full else 1):
                r = np.random.default_rng([seed, n, i, sum(map(ord, k))]); X, L = K.make(k, r, n); X = X[r.permutation(len(X))] if not L else X; todo.append(('T', k, n, i, (X - X.mean(0)) / X.std(), L[0] if L else None))
    for m in REAL if full else ('iris', 'wine'):
        try: X, y = panel.load(m, 8101)
        except Exception as e: print('no data for', m, repr(e)[:200], flush=True); R.append(dict(part='R', kind=m, n=0, i=0, error=repr(e))); continue
        X = X[:, X.var(0) > 0]; todo.append(('R', m, len(X), 0, (X - X.mean(0)) / X.std(0), tidy(y) + 1))
    need = sorted({(len(j[4]), q) for j in todo for q in range(1, min(j[4].shape[1], TOP) + 1) if j[0] == 'R'}); print(len(todo), 'sets;', len(need), 'luck bars to make', f'{time.time() - t0:.0f} s', flush=True)
    with Pool(procs) as pool:
        bars = dict(pool.imap_unordered(bar, [(n, q, 100 if full else 10) for n, q in need], chunksize=1)); print(f'bars ready at {time.time() - t0:.0f} s', flush=True)
        def of(j): n, d = len(j[4]), j[4].shape[1]; return BARS[j[2], 2] if j[0] == 'T' else {('line' if q == 1 else q): bars[n, q] for q in range(1, min(d, TOP) + 1)}
        for r in pool.imap_unordered(one, sorted(((*j, of(j)) for j in todo), key=lambda j: -len(j[4])), chunksize=1):
            R.append(r); print(r['part'], r['kind'], r['n'], r['i'], 'ERROR ' + r['error'] if 'error' in r else ' '.join(f"{m} {r['k'][m]}" + (f":{r['ar'][m]:.2f}" if r['ar'] else '') for m in r['k']) + f" {r['levels']['2.0']} {r['seconds']} s", f'at {time.time() - t0:.0f} s', flush=True)
            json.dump(dict(versions=ver, records=R), open('ex9.json', 'w'))
    print('errors:', [(r['kind'], r['error'][-300:]) for r in R if 'error' in r])
