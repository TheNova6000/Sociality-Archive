"""Loop 2, V2: level spectrum of a Ward tree. Drops D_k = log(h_k / h_(k+1)) in sorted merge heights, each checked
against Gaussian luck with the data's own eigenvalues (as Kimes). A called drop at k means k + 1 groups.
   spectrum.py <seed> <data sets per setting>"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '2'
here = os.path.dirname(os.path.abspath(__file__))
for f in ('a09', 'a10'): sys.path.insert(1, os.path.join(here, '..', f))
import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.stats import norm
import data, splits

K, B, ALPHA = 30, 60, .05

def drops(X):
    h = np.sort(linkage(X, 'ward')[:, 2])[::-1][:K + 1]; return np.log(h[:-1] / h[1:])

def called(rng, X):
    C = X - X.mean(0); S = np.linalg.svd(C, compute_uv=False); n = len(X)
    N = np.array([drops(rng.normal(size=C.shape) * S / np.sqrt(n)) for _ in range(B)])
    z = (drops(X) - N.mean(0)) / (N.std(0, ddof=1) + 1e-12)
    return [k + 1 for k in np.flatnonzero(norm.sf(z) < ALPHA / K)]

def groups(labs): return [len(np.unique(y)) for y in labs]

def self_check():
    rng = np.random.default_rng(0)
    for d in (5, 10):
        for L in (1, 2):
            X, labs = data.planted(rng, n=240, d=d, levels=L); assert len(X) == 240 and len(labs) == L
            assert all(g >= 2 for g in groups(labs)) and len(drops(X)) == K
        for s in splits.EMPTY + splits.NEW:
            X = splits.new_shape(rng, s, 240, d) if s in splits.NEW else data.empty(rng, s, n=240, d=d); assert X.shape == (240, d)
    print('self-check ok')

if __name__ == '__main__':
    self_check(); seed, reps = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed)
    for d in (5, 10):
        for L in (1, 2):
            hit = [0] * L; stray = 0
            for _ in range(reps):
                X, labs = data.planted(rng, n=240, d=d, levels=L); want = [g - 1 for g in groups(labs)]; c = called(rng, X)
                for i, w in enumerate(want): hit[i] += w in c
                stray += any(k not in want for k in c)
            print(f'd={d:2d} levels={L}: called at each planted level ' + ', '.join(f'{h}/{reps}' for h in hit) + f' | data sets with a stray drop {stray}/{reps}', flush=True)
        line = []
        for s in splits.EMPTY + splits.NEW:
            got = sum(bool(called(rng, splits.new_shape(rng, s, 240, d) if s in splits.NEW else data.empty(rng, s, n=240, d=d))) for _ in range(reps))
            line.append(f'{s} {got}')
        print(f'd={d:2d} empty shapes with any drop (of {reps}): ' + ', '.join(line), flush=True)
