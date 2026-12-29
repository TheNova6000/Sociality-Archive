"""Loop 5 X87 on Kaggle: IGP transfer (Kapp & Tibshirani 2007 adapted) against mutual transfer, DSA + gas. Predictions in the log."""
import io, sys, time, urllib.request, zipfile, warnings, numpy as np
from collections import Counter
import levels_v1 as L
warnings.filterwarnings('ignore'); t0 = time.time()
J = lambda A, B: len(A & B) / max(len(A | B), 1)
def is_real(G, yi):
    T = [set(np.flatnonzero(yi == c).tolist()) for c in np.unique(yi)]
    if any(J(G, t) >= .8 for t in T): return True
    inside = [t for t in T if len(G & t) >= .8 * len(t)]; U = set().union(*inside) if inside else set()
    return bool(inside) and J(G, U) >= .8 and len(U) < .9 * len(yi)
def dsa(seed=8980):
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/256/daily+and+sports+activities.zip', timeout=600).read()))
    inner = [n for n in z.namelist() if n.endswith('.zip')]; z = zipfile.ZipFile(io.BytesIO(z.read(inner[0]))) if inner else z
    rows = []
    for n in z.namelist():
        if n.endswith('.txt') and '/a' in n and '/p' in n:
            parts = n.split('/'); rows.append((int([p for p in parts if p.startswith('a') and p[1:].isdigit()][0][1:]), int([p for p in parts if p.startswith('p') and p[1:].isdigit()][0][1:]), n))
    rng = np.random.default_rng(seed); X, y, s = [], [], []
    for a in sorted({r[0] for r in rows}):
        for pp in sorted({r[1] for r in rows}):
            segs = [r[2] for r in rows if r[0] == a and r[1] == pp]
            for k in rng.choice(len(segs), min(30, len(segs)), replace=False):
                M = np.loadtxt(io.BytesIO(z.read(segs[k])), delimiter=','); X.append(np.r_[M.mean(0), M.std(0)]); y.append(a); s.append(pp)
    return np.array(X), np.array(y), np.array(s), seed, 4
def gas(seed=8990):
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/224/gas+sensor+array+drift+dataset.zip', timeout=600).read()))
    inner = [n for n in z.namelist() if n.endswith('.zip')]
    if inner: z = zipfile.ZipFile(io.BytesIO(z.read(inner[0])))
    names = sorted([n for n in z.namelist() if n.lower().endswith('.dat')], key=lambda n: int(''.join(c for c in n.split('/')[-1] if c.isdigit()) or 0))
    rng = np.random.default_rng(seed); X, y, s = [], [], []
    for b, n in enumerate(names, 1):
        rows = [l.split() for l in z.read(n).decode('latin-1').splitlines() if l.strip()]
        lab = np.array([int(float(r[0].split(';')[0])) for r in rows]); F = np.array([[float(t.split(':')[1]) for t in r[1:]] for r in rows])
        for g in np.unique(lab):
            i = np.flatnonzero(lab == g); i = rng.choice(i, min(50, len(i)), replace=False); X.append(F[i]); y += [g] * len(i); s += [b] * len(i)
    return np.vstack(X), np.array(y), np.array(s), seed, 5
for name, load in (('dsa', dsa), ('gas', gas)):
    X, y, s, seed, need = load(); P = np.unique(s); R = {}; I = {}
    print(f'== {name}: {X.shape} ({time.time() - t0:.0f} s)', flush=True)
    for p in P:
        I[p] = np.flatnonzero(s == p); R[p] = L.find_levels(X[I[p]], seed=seed, agree=True, replicate=True, island_test='dip', scale='nn')
    print('groups per branch', [len(R[p]['groups']) for p in P], f'({time.time() - t0:.0f} s)', flush=True)
    C = Counter(); nullhold = Counter()
    for p in P:
        if not R[p]['groups']: continue
        mut = np.zeros(len(R[p]['groups']), int); igp = np.zeros(len(R[p]['groups']), int)
        for q in P:
            if q == p: continue
            mut += np.array([t['transfers'] for t in L.transfer(X[I[p]], R[p], X[I[q]], R[q], scale='nn')], int) if R[q]['groups'] else 0
            igp += np.array([t['holds'] for t in L.igp_transfer(X[I[p]], R[p], X[I[q]], scale='nn', seed=int(p * 100 + q))], int)
        rng = np.random.default_rng(int(p)); Xq = X[I[P[P != p][0]]]
        N = rng.multivariate_normal(Xq.mean(0), np.cov(Xq.T) + 1e-9 * np.eye(Xq.shape[1]), len(Xq))
        nh = [t['holds'] for t in L.igp_transfer(X[I[p]], R[p], N, scale='nn', seed=int(p))]; nullhold['held'] += sum(nh); nullhold['groups'] += len(nh)
        for g, m, h in zip(R[p]['groups'], mut, igp):
            C[('real' if is_real(set(g['items']), y[I[p]]) else 'false', 'mutual ' + ('T' if m >= need else '-'), 'igp ' + ('T' if h >= need else '-'))] += 1
        print(f'  branch {p} done ({time.time() - t0:.0f} s)', flush=True)
    for k in sorted(C): print(' ', k, C[k], flush=True)
    print('  null control: groups holding in a Gaussian branch', dict(nullhold), flush=True)
print(f'done {time.time() - t0:.0f} s', flush=True)
