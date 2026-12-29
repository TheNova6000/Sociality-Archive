"""EX10: AuToMATo (peaks.py) on the 32 development sets, EX1's data without groups (same draws) and EX9's thick shapes with 1,000 points (same draws).   ex10.py <seed> <scale> <processors>
scale 1 = full, 0 = stand-ins. Plan: docs/experiment-log-ex.md, EX10. Saves labels, band, the 60 most prominent joins. Writes ex10.json."""
import json, os, sys, time, traceback, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
from multiprocessing import Pool
from sklearn.metrics import adjusted_rand_score
import battery as A, judges as J, peaks as P, thick as K
from ex1 import EMPTY
from ex3 import data
warnings.filterwarnings('ignore')
THICK = 8501                                                          # EX9's seed: the same sets again

def one(job):
    part, name, seed, X, labs, B = job; t = time.time()
    try:
        Z = (X - X.min(0)) / np.ptp(X, axis=0); y, w, H = P.automato(Z, np.random.default_rng([10, 1, seed, len(X)]), B); y2, w2, _ = P.automato(Z, np.random.default_rng([10, 2, seed, len(X)]), B); D = J.dist(X); pr = sorted((m[0] for m in H[1]), reverse=True); loose = H[2] - len(pr); told = None
        if labs:                                                      # a ceiling: the best number of hills, found with the labels
            told = max((A.best(labs, P.cut(*H, pr[j - 1] if j else np.inf)), loose + j) for j in range(0, min(60, len(pr)) + 1))
        return dict(part=part, name=name, seed=seed, n=len(X), d=X.shape[1], k_true=[len(set(v[v > 0])) for v in labs] if labs else None, k=int(y.max()) + 1, k2=int(y2.max()) + 1, width=[w, w2], loose=loose, prominence=pr[:60], ar=A.best(labs, y) if labs else None, ar2=A.best(labs, y2) if labs else None, told=told, dunn=J.dunn(D, y) if y.max() else None, labels=y.tolist(), labels2=y2.tolist(), first=H[0].tolist(), merges=[[float(p), int(a), int(b)] for p, a, b, *_ in H[1]], seconds=round(time.time() - t, 1))
    except Exception: return dict(part=part, name=name, seed=seed, error=traceback.format_exc())

if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); full = int(scale >= 1); t0 = time.time(); R = []
    if seed >= 9000: raise SystemExit('development only')
    import scipy, sklearn; ver = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__); print(ver, flush=True); B = 1000 if full else 60
    q = [('bench', n, seed) for n in (A.DEV if full else ('blobs', 'ring', 'noisy', 'stretched'))] + [('empty', f'empty:{e}', seed + i) for e in EMPTY for i in range(5 if full else 1)]; jobs = [(p, n, s, *data(n, s, full), B) for p, n, s in q]
    for k in K.GROUPS + K.NONE:
        for i in range(12 if full else 1): r = np.random.default_rng([THICK, 1000, i, sum(map(ord, k))]); X, L = K.make(k, r, 1000); X = X[r.permutation(len(X))] if not L else X; jobs.append(('thick', f'{k}|{i}', THICK, (X - X.mean(0)) / X.std(), L or None, B))
    jobs.sort(key=lambda j: -len(j[3])); print(len(jobs), 'sets ready at', round(time.time() - t0), 's', flush=True)
    with Pool(procs) as pool:
        for r in pool.imap_unordered(one, jobs, chunksize=1):
            R.append(r); print(r['name'], r['seed'], 'ERROR ' + r['error'] if 'error' in r else f"n{r['n']} true {r['k_true']} k {r['k']} {r['k2']} ar {r['ar']} {r['ar2']} told {r['told']} loose {r['loose']} band {r['width'][0]:.2f} {r['seconds']} s", f'at {time.time() - t0:.0f} s', flush=True)
    json.dump(dict(versions=ver, records=R), open('ex10.json', 'w')); print('errors:', [r['name'] for r in R if 'error' in r])
