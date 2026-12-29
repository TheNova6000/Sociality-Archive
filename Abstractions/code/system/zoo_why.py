"""Why does system v1 stop inside Zoo's 60 non-mammals? Prints, for the forced top-down splits, the composition, the Gaussian-luck p,
the copula p and the Meinshausen bar, with and without per-node directions.   zoo_why.py <seed> <scale> <processes>"""
import io, sys, urllib.request, zipfile
from collections import Counter
import numpy as np, pandas as pd
from scipy.cluster.hierarchy import fcluster
import levels_v1 as L
rng = np.random.default_rng(int(sys.argv[1]))
z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/111/zoo.zip', timeout=120).read()))
Z = pd.read_csv(io.BytesIO(z.read('zoo.data')), header=None); X = L.standardise(Z.iloc[:, 1:17].to_numpy(float)); y = Z[17].to_numpy()
names = {1: 'mammal', 2: 'bird', 3: 'reptile', 4: 'fish', 5: 'amphibian', 6: 'insect', 7: 'invert'}
print('distinct rows:', len(np.unique(X, axis=0)), 'of', len(X))
def show(idx, depth, dirs):
    if len(idx) < 10 or depth > 3: return
    Y = X[idx]; Y = L.noise_edge_directions(Y)[0] if dirs else Y
    x, last, Zt = L.split_stats(Y); pg = L._p(Y, L.gauss_luck(Y), rng, [x, last]); pc = L._p(Y, L.copula_luck(Y), rng, [x, last])
    lab = fcluster(Zt, 2, 'maxclust'); bar = .05 * (len(idx) - 1) / (len(X) - 1)
    print('  ' * depth + f'n={len(idx)} dims={Y.shape[1]} p_gauss={pg[0]:.2g} p_copula={pc[0]:.2g} bar={bar:.3f} | ' + ' || '.join(str({names[k]: v for k, v in Counter(y[idx[lab == g]]).items()}) for g in (1, 2)))
    for g in (1, 2): show(idx[lab == g], depth + 1, dirs)
for dirs in (True, False): print(f'\ndirections={dirs}'); show(np.arange(len(X)), 0, dirs)
