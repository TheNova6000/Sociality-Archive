"""Loop 5, X1: real-data panel. For each labelled real data set: how far apart are the true groups (noise units, the same measure as
R3 / log-binary-separation), what does system v1.1 find, and what do Ward + CH and oracle k-means get.
   panel.py <name> <seed> [variant]      names: iris wine cancer digits (bundled with scikit-learn; no download)"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(v, '1')
here = os.path.dirname(os.path.abspath(__file__))
for f in ('a09', 'a10', 'a13', 'a14'): sys.path.insert(1, os.path.join(here, '..', f))
import time, warnings
from collections import Counter
import numpy as np, sklearn.datasets as D
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score as ari, calinski_harabasz_score as ch
import levels_v1 as L
warnings.filterwarnings('ignore')

REMOTE = {   # UCI id, file, separator, columns to drop, label column (loop 5 X4; licence is printed from the UCI API on Kaggle)
    'seeds': (236, 'seeds_dataset.txt', r'\s+', [], -1), 'glass': (42, 'glass.data', ',', [0], -1), 'glass+identification': (42, 'glass.data', ',', [0], -1),
    'ecoli': (39, 'ecoli.data', r'\s+', [0], -1), 'yeast': (110, 'yeast.data', r'\s+', [0], -1)}

def licence(uci_id):
    import json, urllib.request
    try: return json.loads(urllib.request.urlopen(f'https://archive.ics.uci.edu/api/dataset?id={uci_id}', timeout=60).read())['data'].get('license', '?')
    except Exception as e: return f'? ({e.__class__.__name__})'

def load(name, seed):
    import os
    f = os.path.join(here, '..', '..', 'results', 'loop5', 'panel-data', f'kaggle-{name}_X.npy')
    if os.path.exists(f):                                    # fetched from the Kaggle run (licences checked: experiment log X4)
        X = np.load(f, allow_pickle=False); y = np.load(f.replace('_X.npy', '_y.npy'), allow_pickle=False)
        keep = np.isin(y, [g for g in np.unique(y) if (y == g).sum() >= 10]); return X[keep], y[keep]
    if name == 'penguins':                                   # palmerpenguins, CC0 (Horst, Hill and Gorman 2020)
        import pandas as pd
        P = pd.read_csv('https://raw.githubusercontent.com/allisonhorst/palmerpenguins/main/inst/extdata/penguins.csv').dropna()
        return P[['bill_length_mm', 'bill_depth_mm', 'flipper_length_mm', 'body_mass_g']].to_numpy(float), P['species'].to_numpy()
    if name in REMOTE:
        import io, urllib.request, zipfile, pandas as pd
        uid, f, sep, drop, lab = REMOTE[name]; z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f'https://archive.ics.uci.edu/static/public/{uid}/{name}.zip'.replace('/glass.zip', '/glass+identification.zip'), timeout=120).read()))
        f = next(x for x in z.namelist() if x.endswith(f)); T = pd.read_csv(io.BytesIO(z.read(f)), sep=sep, header=None, engine='python')
        y = T.iloc[:, lab].to_numpy(); T = T.drop(columns=T.columns[drop + [lab % T.shape[1]]]); return T.to_numpy(float), y
    d = {'iris': D.load_iris, 'wine': D.load_wine, 'cancer': D.load_breast_cancer, 'digits': D.load_digits}[name]()
    X, y = d.data.astype(float), d.target
    if name == 'digits':                                       # 60 per digit, for speed (600 items)
        rng = np.random.default_rng(seed); i = np.concatenate([rng.permutation(np.flatnonzero(y == g))[:60] for g in range(10)]); X, y = X[i], y[i]
    return X, y

def separation(X, y):
    """Nearest other group, in noise units: distance between means / sqrt(mean within-group variance per feature)."""
    X = L.standardise(X); G = np.unique(y); M = np.array([X[y == g].mean(0) for g in G])
    W = np.sqrt(np.mean([X[y == g].var(0, ddof=1).mean() for g in G]))
    return {g: min(np.linalg.norm(M[a] - M[b]) for b in range(len(G)) if b != a) / W for a, g in enumerate(G)}

def found(groups, y, need=.8):
    T = {g: set(np.flatnonzero(y == g).tolist()) for g in np.unique(y)}
    hit = {g: any(len(B & t) >= need * len(B | t) for B in groups) for g, t in T.items()}
    real = sum(any(len(B & t) >= need * len(B | t) for t in T.values()) for B in groups)
    return hit, real, len(groups) - real

if __name__ == '__main__':
    name, seed = sys.argv[1], int(sys.argv[2]); t = time.time(); X, y = load(name, seed); Xs = L.standardise(X)
    sep = separation(X, y); out = [f'=== {name}: {len(X)} items, {X.shape[1]} features, {len(np.unique(y))} groups']
    out.append('  separation (noise units) per group: ' + ', '.join(f'{g}:{s:.1f}' for g, s in sep.items()))
    R = L.find_levels(X, seed=seed); B = [set(g['items']) for g in R['groups']]; hit, real, false = found(B, y)
    out.append(f'  v1.1: {len(B)} groups kept, matching a true group {real}, not matching {false}; true groups found: '
               + ', '.join(f'{g}({sep[g]:.1f}){"Y" if h else "-"}' for g, h in hit.items()) + f'  | {R["note"]}')
    for g in R['groups']: out.append(f'      size {g["size"]:4d} parent {str(g["parent"]):4s} p {g["p"]:.3g} bar {g["bar"]:.3g} b/c/m {g["bordered"]:d}{g["change"]:d}{g["margins"]:d} labels {dict(Counter(y[g["items"]].tolist()).most_common(4))}')
    Z = linkage(Xs, 'ward'); labs = [fcluster(Z, k, 'maxclust') for k in range(2, 13)]; w = max(labs, key=lambda l: ch(Xs, l))
    hw, _, _ = found([set(np.flatnonzero(w == c).tolist()) for c in np.unique(w)], y)
    k = len(np.unique(y)); o = KMeans(k, n_init=5, random_state=seed).fit_predict(Xs)
    out.append(f'  Ward+CH: k={len(np.unique(w))} ARI {ari(y, w):.2f} found {sum(hw.values())}/{k} | oracle k-means ARI {ari(y, o):.2f}')
    out.append(f'  ({time.time() - t:.0f} s)'); print('\n'.join(out), flush=True)
