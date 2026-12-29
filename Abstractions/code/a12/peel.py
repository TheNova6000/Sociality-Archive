"""Loop 2, V3: peeling two crossing groupings. Find A (told 3 groups) with Ward, subtract the found groups' means,
then cut the rest into 2 and compare with B.   peel.py <seed> <data sets per setting>"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '2'
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics import adjusted_rand_score as ari

N, D = 240, 10

def centres(rng, k, dist, dims):
    """k centres, all pairwise distances = dist, living in the given features."""
    Q = np.linalg.qr(rng.normal(size=(len(dims), k)))[0][:, :k].T * dist / np.sqrt(2)
    C = np.zeros((k, D)); C[:, dims] = Q; return C

def world(rng, b_dist, layout):
    a, b = rng.integers(0, 3, N), rng.integers(0, 2, N)
    da, db = (range(5), range(5, 10)) if layout == 'separate' else (range(D), range(D))
    X = centres(rng, 3, 6., list(da))[a] + centres(rng, 2, b_dist, list(db))[b] + rng.normal(size=(N, D)); return X, a, b

def cut(X, k): return fcluster(linkage(X, 'ward'), k, 'maxclust')

def peel(X, lab):
    R = X.copy()
    for g in np.unique(lab): R[lab == g] -= R[lab == g].mean(0)
    return R

def self_check():
    rng = np.random.default_rng(0)
    for lay in ('separate', 'shared'):
        for bd in (4., 2.):
            X, a, b = world(rng, bd, lay); assert X.shape == (N, D) and set(a) == {0, 1, 2} and set(b) == {0, 1}
            C = centres(rng, 3, 6., list(range(D))); assert np.allclose(np.linalg.norm(C[0] - C[1]), 6)
            R = peel(X, a); assert all(np.allclose(R[a == g].mean(0), 0) for g in range(3))
    print('self-check ok')

if __name__ == '__main__':
    self_check(); seed, reps = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed)
    print('layout    B apart | first cut 3 vs A | cut 2, no peel, vs B | cut 2 after peel, vs B   (median ARI, [25%, 75%])')
    for lay in ('separate', 'shared'):
        for bd in (4., 2.):
            r = []
            for _ in range(reps):
                X, a, b = world(rng, bd, lay); fA = cut(X, 3)
                r.append((ari(a, fA), ari(b, cut(X, 2)), ari(b, cut(peel(X, fA), 2))))
            r = np.array(r); q = lambda c: f'{np.median(r[:, c]):5.2f} [{np.quantile(r[:, c], .25):.2f}, {np.quantile(r[:, c], .75):.2f}]'
            print(f'{lay:9s} {bd:4.0f}    | {q(0)}  | {q(1)}      | {q(2)}', flush=True)
