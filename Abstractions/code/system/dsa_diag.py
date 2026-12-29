"""Loop 5 X82 on Kaggle: why do some DSA people give 0 groups? For persons 1, 2 (empty) and 3 (31 groups): feature
scales, Ward top split sizes, and the result under other scales."""
import io, sys, time, urllib.request, zipfile, warnings, numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
import levels_v1 as L
warnings.filterwarnings('ignore'); seed = 8980; t0 = time.time()
z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/256/daily+and+sports+activities.zip', timeout=600).read()))
rows = []
for n in z.namelist():
    if n.endswith('.txt') and '/a' in n and '/p' in n:
        parts = n.split('/'); rows.append((int([p for p in parts if p.startswith('a') and p[1:].isdigit()][0][1:]), int([p for p in parts if p.startswith('p') and p[1:].isdigit()][0][1:]), n))
rng = np.random.default_rng(seed)
for pp in (1, 2, 3):
    X, y = [], []
    for a in sorted({r[0] for r in rows}):
        segs = [r[2] for r in rows if r[0] == a and r[1] == pp]
        for k in rng.choice(len(segs), 30, replace=False):
            M = np.loadtxt(io.BytesIO(z.read(segs[k])), delimiter=','); X.append(np.r_[M.mean(0), M.std(0)]); y.append(a)
    X, y = np.array(X), np.array(y); Z = L.standardise(X)
    print(f'person {pp}: X {X.shape}, features kept {Z.shape[1]}, max |z| {np.abs(Z).max():.1f}, nonfinite {np.sum(~np.isfinite(X))}', flush=True)
    for k in (2, 3, 4): lab = fcluster(linkage(Z, 'ward'), k, 'maxclust'); print(f'   Ward top {k} sizes {np.bincount(lab)[1:].tolist()}', flush=True)
    for cfg in ({}, {'scale': 'nn'}, {'scale': 'rank'}, {'dirs': 'node'}, {'dirs': 'none'}):
        try:
            R = L.find_levels(X, seed=seed, **cfg); print(f'   {cfg}: {len(R["groups"])} groups, sizes {[g["size"] for g in R["groups"]][:8]} ({time.time() - t0:.0f} s)', flush=True)
        except Exception as e: print(f'   {cfg}: ERROR {e!r}', flush=True)
