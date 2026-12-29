"""Loop 2, V6: does Ward's top split separate a tight group from a diffuse one?   unequal.py <seed> <reps>"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '2'
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score as ari

D, N1 = 10, 80

def make(rng, s2, n2, dist):
    u = rng.normal(size=D); u /= np.linalg.norm(u)
    X = np.vstack([rng.normal(size=(N1, D)), dist * u + s2 * rng.normal(size=(n2, D))]); return X, np.r_[np.zeros(N1), np.ones(n2)]

def self_check():
    rng = np.random.default_rng(0); X, y = make(rng, 3., 160, 6.)
    assert X.shape == (240, D) and abs((X[y == 1] - X[y == 1].mean(0)).std() - 3) < .3 and abs(np.linalg.norm(X[y == 1].mean(0) - X[y == 0].mean(0)) - 6) < 1.5
    print('self-check ok', flush=True)

if __name__ == '__main__':
    self_check(); seed, reps = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed)
    print('diffuse size  sd   dist | top split matches (ARI >= 0.9): ward  2-means  average')
    for n2 in (40, 160):
        for s2 in (1., 2., 3., 4.):
            for dist in (4., 6., 8.):
                w = k = a = 0
                for _ in range(reps):
                    X, y = make(rng, s2, n2, dist)
                    w += ari(y, fcluster(linkage(X, 'ward'), 2, 'maxclust')) >= .9
                    k += ari(y, KMeans(2, n_init=5, random_state=0).fit_predict(X)) >= .9
                    a += ari(y, fcluster(linkage(X, 'average'), 2, 'maxclust')) >= .9
                print(f'{n2:6d}      {s2:3.0f}  {dist:4.0f}  | {w:4d}/{reps}  {k:4d}/{reps}  {a:4d}/{reps}', flush=True)
