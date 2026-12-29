"""Loop 5 X64 on Kaggle: the evidence count on HAR, 10 people. Each kept group: evidence (agrees + replicated + island) and
whether it is 'real' (Jaccard >= .8 with an activity, MOVING, STILL, or a union of activities)."""
import io, sys, time, urllib.request, zipfile, warnings, itertools, numpy as np
from collections import Counter
import levels_v1 as L
warnings.filterwarnings('ignore'); seed = int(sys.argv[1]); t0 = time.time()
z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/240/human+activity+recognition+using+smartphones.zip', timeout=300).read()))
inner = [n for n in z.namelist() if n.endswith('.zip')]; z = zipfile.ZipFile(io.BytesIO(z.read(inner[0]))) if inner else z
rd = lambda part, f: np.loadtxt(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith(f'{part}/{f}_{part}.txt')))))
X = np.vstack([rd('train', 'X'), rd('test', 'X')]); y = np.r_[rd('train', 'y'), rd('test', 'y')].astype(int); s = np.r_[rd('train', 'subject'), rd('test', 'subject')].astype(int)
C = Counter()
for p in np.unique(s)[:10]:
    i = np.flatnonzero(s == p); yi = y[i]
    T = [set(np.flatnonzero(np.isin(yi, c)).tolist()) for k in range(1, 6) for c in itertools.combinations(range(1, 7), k)]   # every union of activities
    R = L.find_levels(X[i], seed=seed, agree=True, replicate=True)
    for g in R['groups']:
        G = set(g['items']); real = any(len(G & t) >= .8 * len(G | t) for t in T); C[('real' if real else 'false', g['evidence'])] += 1
    print(f'person {p}: {len(R["groups"])} groups ({time.time() - t0:.0f} s)', flush=True)
for c in range(4): print(f'evidence {c}: real {C[("real", c)]}, false {C[("false", c)]}', flush=True)
