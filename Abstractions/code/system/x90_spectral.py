"""X90: spectral clustering on a kNN graph (eigengap k, von Luxburg 2007 sec. 8) against ours.   x90_spectral.py <dataset|made-up family> <seed>"""
import sys, warnings, numpy as np
from scipy.sparse.csgraph import laplacian
from sklearn.neighbors import kneighbors_graph
from sklearn.cluster import SpectralClustering
import levels_v1 as L, panel, experiment as E
sys.path.insert(1, '../a09'); import data, validate_v1 as V
warnings.filterwarnings('ignore'); name, seed = sys.argv[1], int(sys.argv[2])
groups = lambda l: [set(np.flatnonzero(l == c).tolist()) for c in np.unique(l)]
def eigengap_k(Xs, nn, kmax=12):
    A = kneighbors_graph(Xs, nn, include_self=False); A = .5 * (A + A.T); Lp = laplacian(A, normed=True).toarray()
    ev = np.sort(np.linalg.eigvalsh(Lp))[: kmax + 1]; return int(np.argmax(np.diff(ev)) + 1)
def spectral(Xs, k, nn): return np.zeros(len(Xs), int) if k == 1 else SpectralClustering(k, affinity='nearest_neighbors', n_neighbors=nn, random_state=seed).fit_predict(Xs)
if name in ('gauss1', 'ring', 'gauss2'):
    for r in range(3):
        for d in (2, 10):
            rng = np.random.default_rng([9000 - 100, r, d])   # development seeds (below 9000)
            X = rng.normal(size=(240, d)) if name == 'gauss1' else data.empty(rng, 'ring', 240, d) if name == 'ring' else V.two(rng, d, 5.)[0]
            Xs = L.standardise(X); k10 = eigengap_k(Xs, 10); R = L.find_levels(X, seed=seed + r)
            top = len([g for g in R['groups'] if g.get('parent') in (None, -1)]) if R['groups'] else 0
            print(f'{name} r{r} d{d}: spectral eigengap k = {k10} (logn graph: {eigengap_k(Xs, int(round(np.log(len(Xs)))) + 1)}) | ours: {len(R["groups"])} groups', flush=True)
else:
    X, y = panel.load(name, seed); Xs = L.standardise(X); K = len(np.unique(y)); line = [f'{name:8s}']
    for nn in (10, int(round(np.log(len(Xs)))) + 1):
        k = eigengap_k(Xs, nn); c, _, r, f = E.union_score(groups(spectral(Xs, k, nn)), y); line.append(f'spectral nn{nn} k={k}: {c}/{K} false {f}')
    c, _, r, f = E.union_score(groups(spectral(Xs, K, 10)), y); line.append(f'spectral true k: {c}/{K} false {f}')
    R = L.find_levels(X, seed=seed); c, _, r, f = E.union_score([set(g['items']) for g in R['groups']], y); line.append(f'ours v1.3: {c}/{K} false {f}')
    print(' | '.join(line), flush=True)
