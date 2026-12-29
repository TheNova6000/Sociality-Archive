"""Loop 5 X81b on Kaggle (nn scale after X82): transfer as evidence on Daily and Sports Activities (UCI 256, CC BY 4.0). Predictions in the log."""
import io, sys, time, urllib.request, zipfile, warnings, numpy as np
from collections import Counter
import levels_v1 as L
warnings.filterwarnings('ignore'); seed = int(sys.argv[1]); t0 = time.time()
z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/256/daily+and+sports+activities.zip', timeout=600).read()))
inner = [n for n in z.namelist() if n.endswith('.zip')]; z = zipfile.ZipFile(io.BytesIO(z.read(inner[0]))) if inner else z
names = [n for n in z.namelist() if n.endswith('.txt') and '/a' in n and '/p' in n]
print(len(names), names[:2], f'({time.time() - t0:.0f} s)', flush=True)
rng = np.random.default_rng(seed); rows = []
for n in names:
    parts = n.split('/'); a = int([p for p in parts if p.startswith('a') and p[1:].isdigit()][0][1:]); pp = int([p for p in parts if p.startswith('p') and p[1:].isdigit()][0][1:])
    rows.append((a, pp, n))
X, y, s = [], [], []
for a in sorted({r[0] for r in rows}):
    for pp in sorted({r[1] for r in rows}):
        segs = [r[2] for r in rows if r[0] == a and r[1] == pp]; pick = rng.choice(len(segs), min(30, len(segs)), replace=False)
        for k in pick:
            M = np.loadtxt(io.BytesIO(z.read(segs[k])), delimiter=','); X.append(np.r_[M.mean(0), M.std(0)]); y.append(a); s.append(pp)
X, y, s = np.array(X), np.array(y), np.array(s); print('data', X.shape, f'({time.time() - t0:.0f} s)', flush=True)
J = lambda A, B: len(A & B) / max(len(A | B), 1)
def is_real(G, yi):
    T = [set(np.flatnonzero(yi == c).tolist()) for c in np.unique(yi)]
    if any(J(G, t) >= .8 for t in T): return True
    inside = [t for t in T if len(G & t) >= .8 * len(t)]; U = set().union(*inside) if inside else set()
    return bool(inside) and J(G, U) >= .8 and len(U) < .9 * len(yi)
P = np.unique(s); R = {}; I = {}
for p in P:
    I[p] = np.flatnonzero(s == p); R[p] = L.find_levels(X[I[p]], seed=seed, agree=True, replicate=True, island_test='dip', scale='nn')
    print(f'person {p}: {len(R[p]["groups"])} groups ({time.time() - t0:.0f} s)', flush=True)
C = Counter()
for p in P:
    hits = np.zeros(len(R[p]['groups']), int)
    for q in P:
        if q != p: hits += np.array([t['transfers'] for t in L.transfer(X[I[p]], R[p], X[I[q]], R[q])], int)
    for g, h in zip(R[p]['groups'], hits): C[('real' if is_real(set(g['items']), y[I[p]]) else 'false', g['evidence'], 'transfers' if h >= 4 else '-')] += 1
for k in sorted(C): print(k, C[k], flush=True)
print(f'done {time.time() - t0:.0f} s', flush=True)
