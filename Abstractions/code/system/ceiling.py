"""Loop 5 X19: how many panel classes are findable at all, and what do published methods get on the same panel and scoring?
findable class = 2-means on the class and its nearest class (whitened) recovers them with ARI >= 0.8.
   ceiling.py <dataset> <seed>"""
import sys, warnings, numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.cluster import KMeans, HDBSCAN
from sklearn.covariance import LedoitWolf
from sklearn.metrics import adjusted_rand_score as ari, silhouette_score, calinski_harabasz_score as ch
from sklearn.mixture import GaussianMixture
import levels_v1 as L, panel, experiment as E
warnings.filterwarnings('ignore')
name, seed = sys.argv[1], int(sys.argv[2]); X, y = panel.load(name, seed); Xs = L.standardise(X); G = np.unique(y)
W = np.linalg.inv(LedoitWolf().fit(np.vstack([Xs[y == g] - Xs[y == g].mean(0) for g in G])).covariance_)
M = {g: Xs[y == g].mean(0) for g in G}; find = 0
for g in G:
    h = min((h for h in G if h != g), key=lambda h: (M[g] - M[h]) @ W @ (M[g] - M[h])); i = np.isin(y, [g, h])
    find += ari(y[i], KMeans(2, n_init=5, random_state=seed).fit_predict(Xs[i])) >= .8
K = range(2, 13); groups = lambda l: [set(np.flatnonzero(l == c).tolist()) for c in np.unique(l) if c >= 0]
res = {'Ward+CH': max([fcluster(linkage(Xs, 'ward'), k, 'maxclust') for k in K], key=lambda l: ch(Xs, l)),
       'kmeans+silhouette': max([KMeans(k, n_init=5, random_state=seed).fit_predict(Xs) for k in K], key=lambda l: silhouette_score(Xs, l)),
       'GMM+BIC': min([GaussianMixture(k, n_init=2, random_state=seed).fit(Xs) for k in range(1, 13)], key=lambda g: g.bic(Xs)).predict(Xs),
       'HDBSCAN': HDBSCAN(min_cluster_size=5).fit_predict(Xs),
       'oracle k-means': KMeans(len(G), n_init=5, random_state=seed).fit_predict(Xs)}
line = [f'{name:8s} findable {find}/{len(G)}']
for m, l in res.items(): c, k, r, f = E.union_score(groups(l), y); line.append(f'{m} {c}/{f}')
for v in ('both', 'both_proj'): R = L.find_levels(X, seed=seed, **E.VARIANTS[v]); c, k, r, f = E.union_score([set(g['items']) for g in R['groups']], y); line.append(f'{v} {c}/{f}')
print(' | '.join(line), flush=True)
