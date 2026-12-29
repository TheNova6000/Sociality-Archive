"""X91: top-down spectral splits tested with our Gaussian luck model (card C12).   x91_spectral_shc.py <dataset|gauss1|ring|gauss2> <seed>"""
import sys, warnings, numpy as np
from sklearn.cluster import SpectralClustering
import levels_v1 as L, panel, experiment as E
sys.path.insert(1, '../a09'); import data, validate_v1 as V
warnings.filterwarnings('ignore'); name, seed = sys.argv[1], int(sys.argv[2]); B = 30
def split(Y, rs):
    nn = min(10, len(Y) - 1)
    lab = SpectralClustering(2, affinity='nearest_neighbors', n_neighbors=nn, random_state=rs, assign_labels='cluster_qr').fit_predict(Y)
    tot = ((Y - Y.mean(0)) ** 2).sum(); wit = sum(((Y[lab == g] - Y[lab == g].mean(0)) ** 2).sum() for g in (0, 1) if (lab == g).any())
    if __import__('os').environ.get('STAT') == 'lambda2':   # X91b: the graph's own cut quality
        from scipy.sparse.csgraph import laplacian
        from sklearn.neighbors import kneighbors_graph
        A = kneighbors_graph(Y, nn, include_self=False); A = .5 * (A + A.T); ev = np.linalg.eigvalsh(laplacian(A, normed=True).toarray())
        return lab, float(np.sort(ev)[1])
    return lab, wit / max(tot, 1e-12)
def shc(X, rng):
    N = len(X); out = []
    def go(idx):
        if len(idx) < 10: return
        Y = X[idx]; lab, ci = split(Y, int(rng.integers(1 << 30))); luck = L.gauss_luck(Y)
        null = np.array([split(luck(rng), int(rng.integers(1 << 30)))[1] for _ in range(B)])
        p = (1 + np.sum(null <= ci)) / (B + 1); bar = .05 * (len(idx) - 1) / (N - 1)
        if p >= bar or min((lab == 0).sum(), (lab == 1).sum()) < 5: return
        for g in (0, 1): out.append(set(idx[lab == g].tolist())); go(idx[lab == g])
    go(np.arange(N)); return out
rng = np.random.default_rng(seed)
if name in ('gauss1', 'ring', 'gauss2'):
    for r in range(3):
        for d in (2, 10):
            r2 = np.random.default_rng([8900, r, d])
            X = r2.normal(size=(240, d)) if name == 'gauss1' else data.empty(r2, 'ring', 240, d) if name == 'ring' else V.two(r2, d, 5.)[0]
            print(f'{name} r{r} d{d}: spectral+luck {len(shc(L.standardise(X), rng))} groups', flush=True)
else:
    X, y = panel.load(name, seed); K = len(np.unique(y)); G = shc(L.standardise(X), rng); c, _, r, f = E.union_score(G, y)
    print(f'{name:8s} spectral+luck: {c}/{K} false {f} ({len(G)} groups)', flush=True)
