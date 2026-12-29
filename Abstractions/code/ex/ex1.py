"""EX1: a judge without labels chooses between HDBSCAN 1%, mixture + BIC and k-means + silhouette.   ex1.py <seed> <scale> <processors>
scale 1 = the 32 development sets of the battery and data with no groups; scale 0 = made-up stand-ins. Plan: docs/experiment-log-ex.md, EX1.
The proposers are code/a12/battery.py's own, so they are the same as in A12. Writes ex1.json and prints a summary."""
import json, os, sys, time, traceback, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
from multiprocessing import Pool
from scipy.cluster.hierarchy import linkage
from sklearn.cluster import HDBSCAN, KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.mixture import GaussianMixture
import battery as A, judges as J
warnings.filterwarnings('ignore')
H, G, K = 'hdbscan-1pc', 'gmm-bic', 'kmeans-sil'; THREE = (H, G, K); JUDGES = ('sil', 'dbcv', 'dunn', 'a1', 'a2', 'stab')
EMPTY = ('gauss2', 'gauss10', 'long', 'square', 'disc', 'skew', 'ringone')

def empty(kind, r, n=1000):
    if kind == 'gauss2': return r.normal(size=(n, 2))
    if kind == 'gauss10': return r.normal(size=(n, 10))
    if kind == 'long': return r.normal(size=(n, 2)) * [6, 1]
    if kind == 'square': return r.uniform(size=(n, 2))
    if kind == 'skew': return r.exponential(size=(n, 2))
    a = r.uniform(0, 2 * np.pi, n); R = np.sqrt(r.uniform(size=n)) if kind == 'disc' else 1 + r.normal(0, .05, n); return np.c_[R * np.cos(a), R * np.sin(a)]

def refit(m, k, X, r):
    n = len(X)
    if m == K: return KMeans(k, n_init=5, random_state=0).fit_predict(X)
    if m == G: return GaussianMixture(k, n_init=2, random_state=0).fit_predict(X)
    p = HDBSCAN(min_cluster_size=max(5, n // 100), copy=True).fit_predict(X)
    if (p >= 0).any() and (p < 0).any():
        from sklearn.neighbors import NearestNeighbors
        j = NearestNeighbors(n_neighbors=1).fit(X[p >= 0]).kneighbors(X[p < 0], return_distance=False)[:, 0]; p[p < 0] = p[p >= 0][j]
    return p

def one(job):
    name, seed, scale = job; t = time.time(); r = np.random.default_rng([seed, sum(map(ord, name))])
    try:
        kind = name.split(':')[1] if name.startswith('empty') else None
        if kind: X, labs = empty(kind, r), None
        else: X, labs, _ = A.load(name) if scale else A.standin(name, seed)
        X = X[:, X.var(0) > 0]; Xc = (X - X.mean(0)) / X.std(); n, d = Xc.shape
        P = {m: np.unique(p, return_inverse=True)[1] for m, p in A.baselines(Xc, labs, linkage(Xc, 'ward')).items()}; t1 = time.time()
        D = J.dist(Xc); real = {m: y for m, y in P.items() if y.max() > 0}; S = {m: {} for m in P}
        for m, y in real.items(): S[m] = dict(sil=float(silhouette_score(Xc, y)), dbcv=J.dbcv(D, y, d), dunn=J.dunn(D, y))
        i = np.sort(r.choice(n, min(n, 1000), replace=False)); z, raw = J.calibrated(D[np.ix_(i, i)], {m: y[i] for m, y in real.items()}, 20 if scale else 5, r) if real else ({}, {})
        for m in real: S[m].update(a1=z[m][0], a2=z[m][1], raw=raw[m])
        halves = [np.sort(r.choice(n, n // 2, replace=False)) for _ in range(10)]
        for m in THREE:
            if m in real: S[m]['stab'] = float(np.mean([adjusted_rand_score(P[m][h], refit(m, int(P[m].max()) + 1, Xc[h], r)) for h in halves]))
        return dict(name=name, seed=seed, n=n, d=d, k={m: int(y.max()) + 1 for m, y in P.items()}, ar={m: A.best(labs, y) for m, y in P.items()} if labs else None, scores=S,
                    labels={m: y.tolist() for m, y in P.items()}, seconds_propose=t1 - t, seconds=time.time() - t)
    except Exception: return dict(name=name, seed=seed, error=traceback.format_exc())

def pick(rec, judge, among=THREE):
    """The chosen method, or None for 'no groups'. Ties go to the earlier method in `among`."""
    ok = [m for m in among if rec['k'][m] > 1]
    if not ok or (rec['k'][H] == 1 and rec['k'][G] == 1): return None
    if judge == 'always-H': return H if H in ok else None
    s = {m: rec['scores'][m] for m in ok}
    if judge == 'vote': return min(ok, key=lambda m: sum(sum(s[o][q] > s[m][q] for o in ok) for q in ('sil', 'dbcv', 'stab')))
    return max(ok, key=lambda m: s[m][judge])

def report(R):
    B = [r for r in R if r.get('ar')]; E = [r for r in R if 'k' in r and not r.get('ar')]; sv = lambda r, m: m is not None and r['ar'][m] >= .95
    print('\nproposers solved', {m: sum(sv(r, m) for r in B) for m in B[0]['ar']}, '| perfect pick of three', sum(any(sv(r, m) for m in THREE) for r in B), 'of', len(B))
    base = {r['name'] for r in B if sv(r, pick(r, 'always-H'))}; print('JUDGE, solved, mean AR, picks H/G/K/none, gained and lost against always-H | empty data: groups returned')
    for j in ('always-H', *JUDGES, 'vote'):
        c = {r['name']: pick(r, j) for r in B}; won = {r['name'] for r in B if sv(r, c[r['name']])}; v = list(c.values())
        print(f"{j:9s} {A.wilson(len(won), len(B)):36s} {np.mean([r['ar'][c[r['name']]] if c[r['name']] else 0 for r in B]):.2f}  {'/'.join(str(v.count(m)) for m in (*THREE, None)):12s} +{sorted(won - base)} -{sorted(base - won)} | {sum(pick(r, j) is not None for r in E)}/{len(E)}")
    for e in EMPTY: q = [r for r in E if r['name'].endswith(':' + e)]; print(f"empty {e:8s} groups found by H {sum(r['k'][H] > 1 for r in q)}, G {sum(r['k'][G] > 1 for r in q)}, both none {sum(r['k'][H] == 1 == r['k'][G] for r in q)} of {len(q)}")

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
            R.append(r); json.dump(dict(versions=ver, records=R), open('ex1.json', 'w'))
            print(r['name'], r['seed'], 'ERROR ' + r['error'] if 'error' in r else f"n{r['n']} k {r['k']} ar {({m: round(v, 2) for m, v in r['ar'].items()} if r['ar'] else None)} [{r['seconds_propose']:.0f} + {r['seconds'] - r['seconds_propose']:.0f} s, at {time.time() - t0:.0f} s]", flush=True)
    report(R); print('errors:', [r['name'] for r in R if 'error' in r])
