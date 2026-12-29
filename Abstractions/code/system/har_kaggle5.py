"""Loop 5 X79 on Kaggle: transfer as a fourth piece of evidence, on HAR (which has false groups, X64). 10 people; each
group gets evidence (agrees + replicated + island, dip) and 'transfers' = mutual transfer to at least half of the other
9 people. Real = Jaccard >= .8 with any union of activities. Tally real/false by evidence and by transfer."""
import io, sys, time, urllib.request, zipfile, warnings, itertools, numpy as np
from collections import Counter
import levels_v1 as L
warnings.filterwarnings('ignore'); seed = int(sys.argv[1]); t0 = time.time()
z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/240/human+activity+recognition+using+smartphones.zip', timeout=300).read()))
inner = [n for n in z.namelist() if n.endswith('.zip')]; z = zipfile.ZipFile(io.BytesIO(z.read(inner[0]))) if inner else z
rd = lambda part, f: np.loadtxt(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith(f'{part}/{f}_{part}.txt')))))
X = np.vstack([rd('train', 'X'), rd('test', 'X')]); y = np.r_[rd('train', 'y'), rd('test', 'y')].astype(int); s = np.r_[rd('train', 'subject'), rd('test', 'subject')].astype(int)
P = np.unique(s)[:10]; R = {}; I = {}
for p in P:
    I[p] = np.flatnonzero(s == p); R[p] = L.find_levels(X[I[p]], seed=seed, agree=True, replicate=True, island_test='dip')
    print(f'person {p}: {len(R[p]["groups"])} groups ({time.time() - t0:.0f} s)', flush=True)
C = Counter()
for p in P:
    yi = y[I[p]]; T = [set(np.flatnonzero(np.isin(yi, c)).tolist()) for k in range(1, 6) for c in itertools.combinations(range(1, 7), k)]
    hits = np.zeros(len(R[p]['groups']), int)
    for q in P:
        if q != p: hits += np.array([t['transfers'] for t in L.transfer(X[I[p]], R[p], X[I[q]], R[q])], int)
    for g, h in zip(R[p]['groups'], hits):
        G = set(g['items']); real = any(len(G & t) >= .8 * len(G | t) for t in T)
        C[('real' if real else 'false', g['evidence'], 'transfers' if h >= 5 else '-')] += 1
for k in sorted(C): print(k, C[k], flush=True)
print(f'done {time.time() - t0:.0f} s', flush=True)
