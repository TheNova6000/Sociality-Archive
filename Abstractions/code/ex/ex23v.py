"""EX23, measuring votes for the number of groups.   ex23v.py <part 0 to 2> <scale> <processors>   (Kaggle)   Card C43, section 9.
Three cheap methods that name a number themselves and may say one: `eigengap` (largest gap among the first 20 eigenvalues of the 10-neighbour graph), `hdbscan` (1%, one group allowed), `bic` (round groups of one size by k-means, 1 to 20). Same sets as EX22, seen as judge DW sees them. Writes ex23v-<part>.pkl."""
import pickle, sys, time, traceback, numpy as np, ex18m, ex21, ex21m
from multiprocessing import get_context
from scipy.sparse import coo_matrix, diags, identity
from scipy.sparse.linalg import eigsh
from sklearn.cluster import HDBSCAN, KMeans
from sklearn.neighbors import NearestNeighbors
X, O = ex21m.X, ex21m.O; JOBS = {}; SEED18 = ex18m.SEED; TOP = 20
def eigengap(D):
    n = len(D); j = NearestNeighbors(n_neighbors=min(11, n)).fit(D).kneighbors(D, return_distance=False)[:, 1:]; A = coo_matrix((np.ones(j.size), (np.repeat(np.arange(n), j.shape[1]), j.ravel())), (n, n)).tocsr(); A = A.maximum(A.T); w = diags(1 / np.sqrt(np.asarray(A.sum(1)).ravel())); v = np.sort(eigsh(identity(n) + w @ A @ w, k=min(TOP + 1, n - 2), which='LA', v0=np.ones(n), return_eigenvectors=False))[::-1]; return int((v[:-1] - v[1:]).argmax()) + 1
def hdbscan(D): l = HDBSCAN(min_cluster_size=max(5, round(.01 * len(D))), allow_single_cluster=True, copy=True).fit_predict(D); return max(len(set(l) - {-1}), 1)
def bic(D):
    n, d = D.shape; best = []
    for k in range(1, min(TOP, n // 5) + 1): m = KMeans(k, n_init=2, random_state=0).fit(D); c = np.bincount(m.labels_, minlength=k); s = max(m.inertia_ / (d * max(n - k, 1)), 1e-12); best.append(2 * ((c * np.log(np.maximum(c, 1) / n)).sum() - n * d / 2 * np.log(2 * np.pi * s) - (n - k) * d / 2) - (k * (d + 1)) * np.log(n))
    return int(np.argmax(best)) + 1
def one(q):
    where, key = q; t = time.time(); part, f, i = key
    try:
        fresh = where == 'N'; X.SHAPES, X.TABLES = (ex21m.SEED,) * 2 if fresh else (ex21m.S0, ex21m.T0); ex18m.SEED = ex21m.SEED if fresh else SEED18; ex21m.use(JOBS[q]); D = O.Q.scaled(X.data(part, f, i)); return dict(where=where, key=key, way=JOBS[q], n=len(D), votes=(eigengap(D), hdbscan(D), bic(D)), seconds=time.time() - t)
    except Exception: return dict(where=where, key=key, error=traceback.format_exc())
if __name__ == '__main__':
    part, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); P, N, _ = ex21.load(); m = 60 if scale >= 1 else 3
    for where, S in (('P', P), ('N', N)):
        for key, v in S.items():
            if key[2] < m and key[1] in ex21m.KINDS: JOBS[where, key] = 'W2' if 'W2' in v else 'W0'
    todo = sorted(JOBS, key=lambda q: (q[1][2], q[0], q[1][1]))[part::3]; print(len(todo), 'of', len(JOBS), 'sets', flush=True); R, bad = [], []
    with get_context('fork').Pool(procs) as pool:
        for r in pool.imap_unordered(one, todo, chunksize=1):
            (bad if 'error' in r else R).append(r)
            if 'error' in r: print('ERROR', r['where'], r['key'], r['error'][-400:], flush=True)
            if len(bad) > 10: raise SystemExit('too many errors')
    pickle.dump(dict(part=part, scale=scale, errors=[(r['where'], r['key']) for r in bad], rows=R), open(f'ex23v-{part}.pkl', 'wb')); print('done', len(R), 'errors', len(bad), f'{time.time() - t0:.0f} s')
