"""X92: k = number of leaf groups in our tree, then spectral clustering into k (10-NN).   x92_ours_k_spectral.py <dataset> <seed>"""
import sys, warnings, numpy as np
from sklearn.cluster import SpectralClustering
import levels_v1 as L, panel, experiment as E
warnings.filterwarnings('ignore'); name, seed = sys.argv[1], int(sys.argv[2])
X, y = panel.load(name, seed); Xs = L.standardise(X); K = len(np.unique(y)); R = L.find_levels(X, seed=seed); G = R['groups']
parents = {g['parent'] for g in G}; k = max(1, sum(1 for i in range(len(G)) if i not in parents))
ours = E.union_score([set(g['items']) for g in G], y)
if k == 1: sp = (0, K, 0, 0)
else:
    lab = SpectralClustering(k, affinity='nearest_neighbors', n_neighbors=10, random_state=seed).fit_predict(Xs)
    sp = E.union_score([set(np.flatnonzero(lab == c).tolist()) for c in np.unique(lab)], y)
print(f'{name:8s} leaves k={k} (true {K}) | ours+spectral: {sp[0]}/{K} false {sp[3]} | ours tree: {ours[0]}/{K} false {ours[3]}', flush=True)
