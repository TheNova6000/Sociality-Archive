"""Loop 5 X37 on Kaggle: HAR on all 30 people (levels found per person, share of people per level) and a pooled sample of
60 items per person (1800), raw versus centred by person (person is crossed with activity: X35 rule)."""
import io, sys, time, urllib.request, zipfile, warnings, numpy as np
from collections import Counter
import levels_v1 as L, experiment as E
warnings.filterwarnings('ignore'); seed = int(sys.argv[1]); t0 = time.time()
z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/240/human+activity+recognition+using+smartphones.zip', timeout=300).read()))
inner = [n for n in z.namelist() if n.endswith('.zip')]; z = zipfile.ZipFile(io.BytesIO(z.read(inner[0]))) if inner else z
rd = lambda part, f: np.loadtxt(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith(f'{part}/{f}_{part}.txt')))))
X = np.vstack([rd('train', 'X'), rd('test', 'X')]); y = np.r_[rd('train', 'y'), rd('test', 'y')].astype(int); s = np.r_[rd('train', 'subject'), rd('test', 'subject')].astype(int)
names = {1: 'walk', 2: 'up', 3: 'down', 4: 'sit', 5: 'stand', 6: 'lie'}; moving = np.isin(y, [1, 2, 3]); C = Counter()
for p in np.unique(s):
    i = np.flatnonzero(s == p); G = [set(g['items']) for g in L.find_levels(X[i], seed=seed)['groups']]
    T = {names[a]: set(np.flatnonzero(y[i] == a).tolist()) for a in np.unique(y[i])}; T['MOVING'] = set(np.flatnonzero(moving[i]).tolist()); T['STILL'] = set(np.flatnonzero(~moving[i]).tolist())
    hit = [k for k, t in T.items() if any(len(g & t) >= .8 * len(g | t) for g in G)]; C.update(hit)
    print(f'person {p}: {len(G)} groups, found {hit} ({time.time() - t0:.0f} s)', flush=True)
print('share of 30 people in which each level is found:', dict(C), flush=True)
rng = np.random.default_rng(seed); i = np.concatenate([rng.permutation(np.flatnonzero(s == p))[:60] for p in np.unique(s)]); Xi, yi, si = X[i], y[i], s[i]
Xc = Xi.copy()
for p in np.unique(si): Xc[si == p] = L.standardise(Xi[si == p]) if L.standardise(Xi[si == p]).shape[1] == Xi.shape[1] else Xi[si == p] - Xi[si == p].mean(0)
for nm, Z in (('raw', Xi), ('centred by person', Xc)):
    R = L.find_levels(Z, seed=seed); G = [set(g['items']) for g in R['groups']]
    T = {names[a]: set(np.flatnonzero(yi == a).tolist()) for a in np.unique(yi)}; T['MOVING'] = set(np.flatnonzero(np.isin(yi, [1, 2, 3])).tolist()); T['STILL'] = set(np.flatnonzero(~np.isin(yi, [1, 2, 3])).tolist())
    hit = [k for k, t in T.items() if any(len(g & t) >= .8 * len(g | t) for g in G)]; c, k, r, f = E.union_score(G, yi)
    print(f'pooled 1800, {nm}: {len(G)} groups, found {hit}; activities {c}/6, real {r}, false {f} ({time.time() - t0:.0f} s)', flush=True)
