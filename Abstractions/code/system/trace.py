"""Force the top-down descent on a real data set and print, per node, its class make-up, the luck p, the bar and the directions used.
   trace.py <dataset> <seed> <variant> [depth]"""
import sys, json, warnings
from collections import Counter
import numpy as np
from scipy.cluster.hierarchy import fcluster
import levels_v1 as L, panel
warnings.filterwarnings('ignore')
name, seed, v = sys.argv[1], int(sys.argv[2]), sys.argv[3]; depth = int(sys.argv[4]) if len(sys.argv) > 4 else 4
cfg = json.load(open('variants.json'))[v]; L.CFG.clear(); L.CFG.update(L.DEFAULT); L.CFG.update(cfg)
X, y = panel.load(name, seed); X = L.standardise(X); rng = np.random.default_rng(seed); N = len(X)
def show(idx, d):
    if len(idx) < 10 or d > depth: return
    Y = X[idx]; Y = L.noise_edge_directions(Y)[0] if L.CFG['dirs'] == 'node' else Y
    if L.CFG['dirs'] == 'both':
        A = L.noise_edge_directions(Y)[0]; pa = L._p(A, L.gauss_luck(A), rng, list(L.split_stats(A)[:2]))[0]; pb = L._p(Y, L.gauss_luck(Y), rng, list(L.split_stats(Y)[:2]))[0]; print('  ' * d + f'[both: directions({A.shape[1]}) p={pa:.2g}, all({Y.shape[1]}) p={pb:.2g}]')
    x, last, Z = L.split_stats(Y); p = L._p(Y, L.gauss_luck(Y), rng, [x, last])[0]
    bar = .05 * (len(idx) - 1) / (N - 1) if L.CFG['bar'] == 'meinshausen' else .05; lab = fcluster(Z, 2, 'maxclust')
    print('  ' * d + f'n={len(idx)} dims={Y.shape[1]} p={p:.2g} bar={bar:.3f} {"PASS" if p < bar else "stop"} | ' + ' || '.join(str(dict(Counter(y[idx[lab == g]].tolist()).most_common(5))) for g in (1, 2)))
    for g in (1, 2): show(idx[lab == g], d + 1)
show(np.arange(N), 0)
