"""Loop 5 X85 (+ X86: transfer scale sd vs nn) on Kaggle (gas drift).
X84: are the within-batch groups concentration bands rather than gases? For batches 1, 9, 10: each group's gas purity,
     and its purity in log-concentration bands (4 quantile bands of the batch).
X85: per-batch correction for drift: each batch's features are ranked within the batch (rank scale per batch removes
     monotone drift of each sensor), then the X83 tally (real/false x transfers) is repeated."""
import io, sys, time, urllib.request, zipfile, warnings, numpy as np
from collections import Counter
from scipy.stats import rankdata
import levels_v1 as L
warnings.filterwarnings('ignore'); seed = int(sys.argv[1]); t0 = time.time()
z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/224/gas+sensor+array+drift+dataset.zip', timeout=600).read()))
inner = [n for n in z.namelist() if n.endswith('.zip')]
if inner: z = zipfile.ZipFile(io.BytesIO(z.read(inner[0])))
names = sorted([n for n in z.namelist() if n.lower().endswith('.dat')], key=lambda n: int(''.join(c for c in n.split('/')[-1] if c.isdigit()) or 0))
rng = np.random.default_rng(seed); X, y, c, s = [], [], [], []
for b, n in enumerate(names, 1):
    rows = [l.split() for l in z.read(n).decode('latin-1').splitlines() if l.strip()]
    lab = np.array([int(float(r[0].split(';')[0])) for r in rows]); con = np.array([float(r[0].split(';')[1]) if ';' in r[0] and r[0].split(';')[1] else np.nan for r in rows])
    print(f'batch {b}: first token {rows[0][0]!r}, rows without concentration {int(np.isnan(con).sum())} of {len(rows)}', flush=True)
    F = np.array([[float(t.split(':')[1]) for t in r[1:]] for r in rows])
    for g in np.unique(lab):
        i = np.flatnonzero(lab == g); i = rng.choice(i, min(50, len(i)), replace=False)
        X.append(F[i]); y += [g] * len(i); c += con[i].tolist(); s += [b] * len(i)
X, y, c, s = np.vstack(X), np.array(y), np.array(c), np.array(s)
J = lambda A, B: len(A & B) / max(len(A | B), 1)
def is_real(G, yi):
    T = [set(np.flatnonzero(yi == k).tolist()) for k in np.unique(yi)]
    if any(J(G, t) >= .8 for t in T): return True
    inside = [t for t in T if len(G & t) >= .8 * len(t)]; U = set().union(*inside) if inside else set()
    return bool(inside) and J(G, U) >= .8 and len(U) < .9 * len(yi)
# X84 removed: the UCI files carry no concentration (every row: label only), so it cannot be run.
print(f'--- X85: rank within each batch, then transfer ({time.time() - t0:.0f} s) ---', flush=True)
Xr = X.copy()
for b in np.unique(s):
    i = s == b; Xr[i] = np.apply_along_axis(lambda v: rankdata(v) / len(v), 0, X[i])
P = np.unique(s); R = {}; I = {}
for p in P:
    I[p] = np.flatnonzero(s == p); R[p] = L.find_levels(Xr[I[p]], seed=seed, agree=True, replicate=True, island_test='dip', scale='nn')
    print(f'batch {p}: {len(R[p]["groups"])} groups ({time.time() - t0:.0f} s)', flush=True)
for tsc in ('sd', 'nn'):
    C = Counter()
    for p in P:
        hits = np.zeros(len(R[p]['groups']), int)
        for q in P:
            if q != p: hits += np.array([t['transfers'] for t in L.transfer(Xr[I[p]], R[p], Xr[I[q]], R[q], scale=tsc)], int)
        for g, h in zip(R[p]['groups'], hits): C[('real' if is_real(set(g['items']), y[I[p]]) else 'false', g['evidence'], 'transfers' if h >= 5 else '-')] += 1
    print(f'transfer scale {tsc}:', flush=True)
    for k in sorted(C): print('  ', k, C[k], flush=True)
print(f'done {time.time() - t0:.0f} s', flush=True)
