"""R7 (2026-12-22): published methods on the same data and scoring as ours. Zoo, frogs, controls.   baselines.py <seed> <scale> <processes>"""
import io, sys, time, urllib.request, warnings, zipfile
import numpy as np, pandas as pd
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import pdist
from sklearn.cluster import KMeans, HDBSCAN
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, calinski_harabasz_score, adjusted_rand_score
from sklearn.mixture import GaussianMixture
from sklearn.neighbors import kneighbors_graph
import networkx as nx
import r4_limit, r5_switch, frogs
warnings.filterwarnings('ignore'); K = range(2, 13)

def km(X, k, s): return KMeans(k, n_init=5, random_state=s).fit_predict(X)
def best(X, labs, score):
    v = [score(X, l) if len(np.unique(l)) > 1 else -np.inf for l in labs]; return labs[int(np.argmax(v))]

def gap(X, s):
    rng = np.random.default_rng(s); P = PCA().fit(X); Y = P.transform(X); lo, hi = Y.min(0), Y.max(0); g, sd, L = [], [], []
    for k in range(1, 13):
        l = np.zeros(len(X), int) if k == 1 else km(X, k, s); L.append(l)
        W = np.log(sum(((X[l == c] - X[l == c].mean(0)) ** 2).sum() for c in np.unique(l)))
        R = []
        for _ in range(20):
            Z = P.inverse_transform(rng.uniform(lo, hi, Y.shape)); m = np.zeros(len(Z), int) if k == 1 else km(Z, k, s)
            R.append(np.log(sum(((Z[m == c] - Z[m == c].mean(0)) ** 2).sum() for c in np.unique(m))))
        g.append(np.mean(R) - W); sd.append(np.std(R) * np.sqrt(1 + 1 / 20))
    k = next((k for k in range(11) if g[k] >= g[k + 1] - sd[k + 1]), 11); return L[k]

def methods(X, s, binary=False):
    out = {}
    out['kmeans+silhouette'] = best(X, [km(X, k, s) for k in K], silhouette_score)
    out['kmeans+gap'] = gap(X, s)
    G = [GaussianMixture(k, covariance_type='diag', n_init=2, random_state=s).fit(X) for k in range(1, 13)]; out['mixture+BIC'] = min(G, key=lambda g: g.bic(X)).predict(X)
    out['HDBSCAN'] = HDBSCAN(min_cluster_size=5).fit_predict(X)
    Z = linkage(X, 'ward'); out['Ward+CH'] = best(X, [fcluster(Z, k, 'maxclust') for k in K], calinski_harabasz_score)
    D = pdist(X > X.mean(0), 'hamming') if binary else pdist(X); A = linkage(D, 'average')
    from scipy.spatial.distance import squareform; S = squareform(D)
    out['average+silhouette'] = best(S, [fcluster(A, k, 'maxclust') for k in K], lambda M, l: silhouette_score(M, l, metric='precomputed'))
    Y = PCA(min(10, X.shape[1])).fit_transform(X); Gr = nx.from_scipy_sparse_array(kneighbors_graph(Y, min(15, len(X) - 1), include_self=False))
    com = nx.community.louvain_communities(Gr, seed=s); l = np.zeros(len(X), int)
    for i, c in enumerate(com): l[list(c)] = i
    out['kNN+Louvain'] = l
    rng = np.random.default_rng(s)
    for name, B in (('ours: Kimes sample', r4_limit.groups(rng, X, 'sample')), ('ours: Kimes pca', r4_limit.groups(rng, X, 'pca')), ('ours: R5 switch', r5_switch.levels(rng, X))):
        out[name] = B                                                               # list of groups (may nest)
    return out

def score(res, lab):
    """(k, ARI, found at Jaccard 0.8 out of groups with >= 5)."""
    groups = [set(np.flatnonzero(lab == g).tolist()) for g in np.unique(lab) if (lab == g).sum() >= 5]
    if isinstance(res, list):
        B = [set(b) for b in res]; flat = np.full(len(lab), -1)
        for i, b in enumerate(sorted(B, key=len, reverse=True)): flat[list(b)] = i                       # finest kept group per item
        k = len(B)
    else:
        B = [set(np.flatnonzero(res == g).tolist()) for g in np.unique(res) if g >= 0]; flat = res; k = len(B)
    f = sum(any(len(b & G) >= .8 * len(b | G) for b in B) for G in groups)
    return k, adjusted_rand_score(lab, flat), f, len(groups)

def run(name, X, levels, s, binary=False):
    t = time.time(); M = methods(X, s, binary); print(f'\n=== {name} ({len(X)} items, {X.shape[1]} features)', flush=True)
    for lv, lab in levels.items():
        k_true = len(np.unique(lab)); o = adjusted_rand_score(lab, km(X, k_true, s))
        print(f'  level {lv}: {k_true} groups | oracle k-means ARI {o:.2f}', flush=True)
        for m, r in M.items():
            k, a, f, n = score(r, lab); print(f'    {m:20s} k={k:3d}  ARI {a:5.2f}  found {f}/{n}', flush=True)
    print(f'  ({time.time() - t:.0f} s)', flush=True)

if __name__ == '__main__':
    seed = int(sys.argv[1])
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/111/zoo.zip', timeout=120).read()))
    Z = pd.read_csv(io.BytesIO(z.read('zoo.data')), header=None); X = Z.iloc[:, 1:17].to_numpy(float); X = (X - X.mean(0)) / X.std(0)
    run('UCI Zoo', X, {'class': Z[17].to_numpy()}, seed, binary=True)
    X0, Y = frogs.load(); rec = np.unique(Y['RecordID']); u = np.searchsorted(rec, Y['RecordID'])
    for r in range(4):
        rng = np.random.default_rng([seed, r]); i = np.concatenate([rng.permutation(np.flatnonzero(u == k))[:12] for k in range(len(rec))])
        run(f'frogs repeat {r}', frogs.scale(X0[i]), {l: np.asarray(Y[l])[i] for l in ('Species', 'Genus', 'Family')}, seed + r)
    for r in range(4):
        rng = np.random.default_rng([seed, 100 + r]); y = np.arange(240) % 2; u_ = rng.normal(size=10); u_ /= np.linalg.norm(u_)
        run(f'control one Gaussian {r}', rng.normal(size=(240, 10)), {'none': np.zeros(240, int)}, seed + r)
        a = rng.uniform(0, 2 * np.pi, 240); run(f'control ring {r}', np.c_[np.cos(a), np.sin(a)] * 4 + rng.normal(size=(240, 2)) * .5, {'none': np.zeros(240, int)}, seed + r)
        run(f'control two Gaussians 5 apart {r}', rng.normal(size=(240, 10)) + np.outer(y - .5, u_) * 5, {'pair': y}, seed + r)
