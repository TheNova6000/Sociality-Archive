"""Loop 5 X5: which separation measure predicts how findable groups are? For each real set, per pair of groups:
  plain    = distance between means / sqrt(mean within-group variance per feature)            (used so far)
  whitened = Mahalanobis distance with the pooled within-group covariance (Ledoit-Wolf shrinkage)
  pair-acc = accuracy of 2-means on that pair alone (ARI); a 'findable' pair should be near 1
   separation_check.py <dataset...>"""
import sys, warnings, numpy as np
from sklearn.covariance import LedoitWolf
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score as ari
from scipy.stats import spearmanr
import levels_v1 as L, panel
warnings.filterwarnings('ignore'); rows = []
for name in sys.argv[1:]:
    X, y = panel.load(name, 8100); X = L.standardise(X); G = [g for g in np.unique(y) if (y == g).sum() >= 10]
    Wc = LedoitWolf().fit(np.vstack([X[y == g] - X[y == g].mean(0) for g in G])).covariance_; Wi = np.linalg.inv(Wc)
    sd = np.sqrt(np.mean([X[y == g].var(0, ddof=1).mean() for g in G]))
    for a in range(len(G)):
        for b in range(a + 1, len(G)):
            m = X[y == G[a]].mean(0) - X[y == G[b]].mean(0); i = np.isin(y, [G[a], G[b]])
            acc = ari(y[i], KMeans(2, n_init=5, random_state=0).fit_predict(X[i]))
            rows.append((name, np.linalg.norm(m) / sd, np.sqrt(m @ Wi @ m), acc))
R = np.array([r[1:] for r in rows])
for name in sys.argv[1:]:
    r = np.array([x[1:] for x in rows if x[0] == name]); print(f'{name:7s} pairs {len(r):3d} | plain {np.median(r[:,0]):5.1f} whitened {np.median(r[:,1]):5.1f} | pair 2-means ARI median {np.median(r[:,2]):.2f}')
print(f'rank correlation with pair 2-means ARI over all {len(R)} pairs: plain {spearmanr(R[:,0], R[:,2])[0]:.2f}, whitened {spearmanr(R[:,1], R[:,2])[0]:.2f}')
for lo, hi in ((0, 3), (3, 4), (4, 5), (5, 6), (6, 8), (8, 99)):
    for j, nm in ((0, 'plain'), (1, 'whitened')):
        s = R[(R[:, j] >= lo) & (R[:, j] < hi), 2]
        if len(s): print(f'  {nm:8s} {lo}-{hi}: {len(s):3d} pairs, 2-means ARI median {np.median(s):.2f}')
