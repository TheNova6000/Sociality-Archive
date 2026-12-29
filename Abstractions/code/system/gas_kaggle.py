"""Loop 5 X83 on Kaggle: transfer across time on Gas Sensor Array Drift (UCI 224). Predictions in the log."""
import io, sys, time, urllib.request, zipfile, warnings, numpy as np
from collections import Counter
import levels_v1 as L
warnings.filterwarnings('ignore'); seed = int(sys.argv[1]); t0 = time.time()
z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/224/gas+sensor+array+drift+dataset.zip', timeout=600).read()))
inner = [n for n in z.namelist() if n.endswith('.zip')]
if inner: z = zipfile.ZipFile(io.BytesIO(z.read(inner[0])))
names = sorted([n for n in z.namelist() if n.lower().endswith('.dat')], key=lambda n: int(''.join(c for c in n.split('/')[-1] if c.isdigit()) or 0))
print(names, flush=True)
rng = np.random.default_rng(seed); X, y, s = [], [], []
for b, n in enumerate(names, 1):
    rows = [l.split() for l in z.read(n).decode('latin-1').splitlines() if l.strip()]
    lab = np.array([int(float(r[0].split(';')[0])) for r in rows])
    F = np.array([[float(t.split(':')[1]) for t in r[1:]] for r in rows])
    for g in np.unique(lab):
        i = np.flatnonzero(lab == g); i = rng.choice(i, min(50, len(i)), replace=False)
        X.append(F[i]); y += [g] * len(i); s += [b] * len(i)
    print(f'batch {b}: {len(rows)} rows, gases {dict(Counter(lab))}', flush=True)
X, y, s = np.vstack(X), np.array(y), np.array(s); print('data', X.shape, f'({time.time() - t0:.0f} s)', flush=True)
J = lambda A, B: len(A & B) / max(len(A | B), 1)
def is_real(G, yi):
    T = [set(np.flatnonzero(yi == c).tolist()) for c in np.unique(yi)]
    if any(J(G, t) >= .8 for t in T): return True
    inside = [t for t in T if len(G & t) >= .8 * len(t)]; U = set().union(*inside) if inside else set()
    return bool(inside) and J(G, U) >= .8 and len(U) < .9 * len(yi)
P = np.unique(s); R = {}; I = {}
for p in P:
    I[p] = np.flatnonzero(s == p); R[p] = L.find_levels(X[I[p]], seed=seed, agree=True, replicate=True, island_test='dip', scale='nn')
    print(f'batch {p}: {len(I[p])} items, {len(R[p]["groups"])} groups ({time.time() - t0:.0f} s)', flush=True)
C = Counter()
for p in P:
    hits = np.zeros(len(R[p]['groups']), int)
    for q in P:
        if q != p: hits += np.array([t['transfers'] for t in L.transfer(X[I[p]], R[p], X[I[q]], R[q])], int)
    for g, h in zip(R[p]['groups'], hits): C[('real' if is_real(set(g['items']), y[I[p]]) else 'false', g['evidence'], 'transfers' if h >= 5 else '-')] += 1
for k in sorted(C): print(k, C[k], flush=True)
print(f'done {time.time() - t0:.0f} s', flush=True)
