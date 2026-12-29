"""Practice look (seed 8699, made-up data): choose the number of groups by the smallest region that holds 90% of unseen points (Shin, Rinaldo & Wasserman 2019, algorithm 3 with residual 10, own code). Card C32.   trysize.py [sets per family]
Size of a union of balls: draw a ball in proportion to its size, a point inside it, and count each point as 1 / (number of balls that hold it) (Karp & Luby); works with many features too."""
import json, sys, time, warnings, numpy as np
from multiprocessing import Pool
from scipy.sparse.csgraph import connected_components
from scipy.special import gammaln
from sklearn.cluster import HDBSCAN, KMeans
from sklearn.metrics import adjusted_rand_score
import answers as Q, worlds as W
warnings.filterwarnings('ignore')
def dist2(X, C): return np.maximum((X ** 2).sum(1)[:, None] + (C ** 2).sum(1) - 2 * X @ C.T, 0)
def logsize(C, rad, r, m=4000):
    ok = rad > 0; C, rad = C[ok], rad[ok]; d = C.shape[1]; v = d / 2 * np.log(np.pi) - gammaln(d / 2 + 1) + d * np.log(rad); t = np.logaddexp.reduce(v); j = r.choice(len(C), m, p=np.exp(v - t)); u = r.normal(size=(m, d)); u *= (r.random(m) ** (1 / d) / np.linalg.norm(u, axis=1))[:, None]
    return t + np.log(np.mean(1 / np.maximum((dist2(C[j] + rad[j][:, None] * u, C) <= rad ** 2 * (1 + 1e-9)).sum(1), 1)))
def fit(A, B, k, a, r):
    f = KMeans(k, n_init=5, random_state=0).fit(A); C = f.cluster_centers_; d = A.shape[1]; c = np.bincount(f.labels_, minlength=k); s2 = np.array([((A[f.labels_ == g] - C[g]) ** 2).sum() for g in range(k)]) / np.maximum(c, 1) / d + 1e-6      # spread per feature
    b = d * np.log(s2) - 2 * np.log(c / len(A)); R = (dist2(B, C) / s2 + b).min(1); t = np.sort(R)[min(int(np.ceil((1 - a) * (len(B) + 1))) - 1, len(B) - 1)]; rad = np.sqrt(s2 * np.maximum(t - b, 0)); return C, s2, b, rad, logsize(C, rad, r)
def choose(X, a=.1, seed=0):
    r = np.random.default_rng(seed); p = r.permutation(len(X)); A, B = X[p[::2]], X[p[1::2]]; F = [fit(A, B, k, a, r) for k in range(1, min(30, len(A) // 8) + 1)]; v = np.array([f[4] for f in F]); C, s2, b, rad, _ = F[int(v.argmin())]
    I = (dist2(X, C) <= rad ** 2).astype(int); g = connected_components(I.T @ I)[1]; return np.unique(g[(dist2(X, C) / s2 + b).argmin(1)], return_inverse=True)[1], int(v.argmin()) + 1
def one(j):
    f, i = j; X, y = W.make(f, np.random.default_rng([8699, i, W.FAMILIES.index(f)])); X = Q.scaled(X); ok = y > 0; l, k = choose(X); h = Q.fill(X, HDBSCAN(min_cluster_size=max(5, int(len(X) * .01)), copy=True).fit_predict(X)); return f, len(set(y[ok])), k, int(l.max()) + 1, float(adjusted_rand_score(y[ok], l[ok])), float(adjusted_rand_score(y[ok], h[ok]))
if __name__ == '__main__':
    r = np.random.default_rng(0); a = logsize(np.zeros((1, 2)), np.ones(1), r); b = logsize(np.array([[0., 0], [9, 0]]), np.ones(2), r); c = logsize(np.zeros((2, 5)), np.ones(2), r); assert abs(np.exp(a) - np.pi) < 1e-9 and abs(np.exp(b) - 2 * np.pi) < 1e-9 and abs(np.exp(c) - 8 * np.pi ** 2 / 15) < 1e-6
    X = np.r_[r.normal(size=(200, 2)), r.normal(size=(200, 2)) + 9]; l, k = choose(X); print('self-check: sizes right; two far clouds ->', l.max() + 1, 'groups from', k, 'balls; one cloud ->', choose(r.normal(size=(400, 2)))[0].max() + 1)
    m = int(sys.argv[1]) if len(sys.argv) > 1 else 24; t = time.time()
    with Pool(2) as p: R = p.map(one, [(f, i) for i in range(m) for f in W.FAMILIES], chunksize=4)
    print(f'{len(R)} sets, {time.time() - t:.0f} s\nfamily    region  hdbscan | one group: right, of | several: said one, too few, right, too many')
    for f in (*W.FAMILIES, 'all'):
        V = [v for v in R if f in (v[0], 'all')]; O = [v for v in V if v[1] == 1]; S = [v for v in V if v[1] > 1]; print(f'{f:8s} {np.mean([v[4] for v in V]):.3f}   {np.mean([v[5] for v in V]):.3f}   | {sum(v[3] == 1 for v in O):3d} of {len(O):3d}  | {sum(v[3] == 1 for v in S):3d} {sum(1 < v[3] < v[1] for v in S):3d} {sum(v[3] == v[1] for v in S):3d} {sum(v[3] > v[1] for v in S):3d}')
    json.dump(R, open('results/ex/trysize.json', 'w'))
