"""Loop 5 X34 on Kaggle: Human Activity Recognition (UCI 240, CC BY 4.0). Branches = people, levels = activities nested in
moving / still. v1.3 inside each of 6 people; activities and the moving/still level found; mutual transfer between people."""
import io, sys, time, urllib.request, zipfile, warnings, numpy as np
from collections import Counter
from sklearn.neighbors import NearestNeighbors
import levels_v1 as L
warnings.filterwarnings('ignore'); seed = int(sys.argv[1]); t0 = time.time()
z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/240/human+activity+recognition+using+smartphones.zip', timeout=300).read()))
inner = [n for n in z.namelist() if n.endswith('.zip')]; z = zipfile.ZipFile(io.BytesIO(z.read(inner[0]))) if inner else z
rd = lambda part, f: np.loadtxt(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith(f'{part}/{f}_{part}.txt')))))
X = np.vstack([rd('train', 'X'), rd('test', 'X')]); y = np.r_[rd('train', 'y'), rd('test', 'y')].astype(int); s = np.r_[rd('train', 'subject'), rd('test', 'subject')].astype(int)
names = {1: 'walk', 2: 'up', 3: 'down', 4: 'sit', 5: 'stand', 6: 'lie'}; moving = np.isin(y, [1, 2, 3])
print(f'loaded {X.shape}, {len(np.unique(s))} people, {time.time() - t0:.0f} s', flush=True)
people = np.unique(s)[:6]; res = {}
for p in people:
    i = np.flatnonzero(s == p); R = L.find_levels(X[i], seed=seed); res[p] = (i, R['groups'])
    T = {names[a]: set(np.flatnonzero(y[i] == a).tolist()) for a in np.unique(y[i])}; T['MOVING'] = set(np.flatnonzero(moving[i]).tolist()); T['STILL'] = set(np.flatnonzero(~moving[i]).tolist())
    G = [set(g['items']) for g in R['groups']]; hit = [k for k, t in T.items() if any(len(g & t) >= .8 * len(g | t) for g in G)]
    print(f'person {p}: {len(i)} items, {len(G)} groups; found {hit}; ' + ' '.join(f'[{g["size"]} {dict(Counter(names[a] for a in y[i][g["items"]]).most_common(3))} isl={int(bool(g["island"]))}]' for g in R['groups'][:10]) + f'  ({time.time() - t0:.0f} s)', flush=True)
for a in people:
    row = []
    for w in people:
        if a == w: row.append('  -  '); continue
        ia, Ga = res[a]; iw, Gw = res[w]; ZA, ZW = L.standardise(X[ia]), L.standardise(X[iw])
        nn = NearestNeighbors(n_neighbors=1).fit(ZA).kneighbors(ZW, return_distance=False)[:, 0]; mm = NearestNeighbors(n_neighbors=1).fit(ZW).kneighbors(ZA, return_distance=False)[:, 0]
        GW = [set(g['items']) for g in Gw]; mu = 0
        for g in Ga:
            S = set(np.flatnonzero(np.isin(nn, g['items'])).tolist()); j = [len(S & h) / max(len(S | h), 1) for h in GW]
            if j and max(j) >= .7:
                h = Gw[int(np.argmax(j))]; Sb = set(np.flatnonzero(np.isin(mm, h['items'])).tolist()); A_ = set(g['items']); mu += len(Sb & A_) >= .7 * len(Sb | A_)
        row.append(f'{mu}/{len(Ga)}')
    print(f'transfer from person {a}: ' + ' '.join(row), flush=True)
print(f'done {time.time() - t0:.0f} s', flush=True)
