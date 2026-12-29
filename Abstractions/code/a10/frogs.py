"""A10 development on the frog calls (UCI 406, CC BY 4.0). Downloads the data where it runs.   frogs.py <seed> <luck runs> <processes>
Asks: which known levels does any cut of the tree match, and which levels does the A09 rule pick?"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import io, json, sys, time, urllib.request, zipfile
from multiprocessing import Pool
import numpy as np, pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score as ari, homogeneity_completeness_v_measure as hcv
from sklearn.neighbors import NearestNeighbors
import trees, levels
from baselines import gap
URL = 'https://archive.ics.uci.edu/static/public/406/anuran+calls+mfccs.zip'; LEVELS = ['Family', 'Genus', 'Species', 'RecordID']; CUTOFF = .85

def load():
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(URL, timeout=120).read()))
    d = pd.read_csv(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith('.csv')))))
    return d[[c for c in d if c.startswith('MFCC')]].to_numpy(float), {l: pd.factorize(d[l])[0] for l in LEVELS}

def scale(X): s = X.std(0); return (X - X.mean(0))[:, s > 1e-9] / s[s > 1e-9]

def null_one(a):
    seed, X, q, trees.KMAX = a; return q, trees.build(levels.surrogate(np.random.default_rng(seed), X, q), 'ward')[0]

def shuffled(rng, y, above):
    """Shuffle a label inside each group of the level above, so only the finer split is random."""
    y = y.copy()
    for g in np.unique(above): i = np.flatnonzero(above == g); y[i] = y[rng.permutation(i)]
    return y

def carries(X, Y):
    """Is the label in the measurements at all? Nearest neighbour from ANOTHER recording: how often does it share the label?"""
    rec = Y['RecordID']; out = {}
    pred = np.full(len(X), -1)
    for r in np.unique(rec):
        i, o = np.flatnonzero(rec == r), np.flatnonzero(rec != r); pred[i] = o[NearestNeighbors(n_neighbors=1).fit(X[o]).kneighbors(X[i], return_distance=False)[:, 0]]
    for l in LEVELS[:3]:
        y = Y[l]; can = np.array([len(np.unique(rec[y == g])) > 1 for g in range(y.max() + 1)])[y]
        ok = y[pred] == y; per = [ok[(y == g) & can].mean() for g in np.unique(y[can])]
        out[l] = dict(items_that_could_match=int(can.sum()), right=round(float(ok[can].mean()), 3), right_mean_of_groups=round(float(np.mean(per)), 3))
    return out

def study(pool, X, Y, seed, B):
    rng = np.random.default_rng(seed); n = len(X); top = trees.KMAX = min(100, n - 2)      # look finer than A09 did (its range is reported separately), but never past the number of items
    v, cut = trees.build(X, 'ward'); C = {k: cut(k) for k in range(2, top)}
    N = {}
    for q, w in pool.imap_unordered(null_one, [(int(rng.integers(1 << 31)), X, q, top) for q in ('gauss', 'flat') for _ in range(B)]): N.setdefault(q, []).append(w)
    N = {q: np.array(w) for q, w in N.items()}; out = dict(n=n, features=X.shape[1], strengths={int(k): round(float(v[k]), 3) for k in np.argsort(-v)[:12] if k > 1})
    for name, K in (('A09 range', 32), ('to 100', top)):
        levels.KMAX = K; luck = [k for k in levels.decide(v, N, 'raw', .05)]; big = [k for k in range(2, K - 1) if v[k] > CUTOFF]
        out[name] = dict(luck=[int(k) for k in luck], cutoff=big, both=[int(k) for k in luck if k in big])
    out['gap one'], out['gap many'] = [[int(k) for k in f] for f in gap(rng, X, method='ward')[:2]]
    out['labels'] = {}
    for i, l in enumerate(LEVELS):
        y = Y[l]; a = {k: ari(y, c) for k, c in C.items()}; best = max(a, key=a.get); true = int(y.max()) + 1; above = Y[LEVELS[i - 1]] if i else np.zeros(n, int)
        chance = [max(ari(s, c) for c in C.values()) for s in (shuffled(rng, y, above) for _ in range(20))]
        out['labels'][l] = dict(groups=true, best_cut=int(best), best_ari=round(float(a[best]), 3), ari_at_true_number=round(float(a.get(true, np.nan)), 3), chance_best_ari=round(float(np.max(chance)), 3),
                                kmeans_told_number=round(float(ari(y, KMeans(true, n_init=5, random_state=0).fit_predict(X))), 3) if true < n else None)
    picked = sorted(set(out['to 100']['luck']) | set(out['to 100']['cutoff']) | {k for k in out['strengths']})[:20]
    out['what each strong cut groups by'] = {int(k): {l: dict(ari=round(float(ari(Y[l], C[k])), 3), same_label_inside_box=round(float(hcv(Y[l], C[k])[0]), 3), label_kept_together=round(float(hcv(Y[l], C[k])[1]), 3)) for l in LEVELS} for k in picked if k in C}
    return out

if __name__ == '__main__':
    seed, B, procs = int(sys.argv[1]), int(float(sys.argv[2])), int(sys.argv[3]); t = time.time(); X, Y = load(); rng = np.random.default_rng(seed); R = {}
    P = {l: Y[l] for l in LEVELS}; print('loaded', X.shape, {l: int(y.max()) + 1 for l, y in P.items()}, flush=True)
    for a, b in zip(LEVELS[::-1], LEVELS[-2::-1]): print(f'{a} nested in {b}:', all(len(set(P[b][P[a] == g])) == 1 for g in range(P[a].max() + 1)))
    R['recordings per species'] = sorted((int(len(set(Y['RecordID'][Y['Species'] == s]))) for s in range(Y['Species'].max() + 1)), reverse=True)
    S = scale(X); R['label carried by the measurements (nearest other recording)'] = carries(S, Y); print(R, flush=True)
    even = np.concatenate([rng.permutation(np.flatnonzero(Y['Species'] == s))[:68] for s in range(Y['Species'].max() + 1)])
    rec = np.unique(Y['RecordID']); M = np.array([X[Y['RecordID'] == r].mean(0) for r in rec]); YM = {l: np.array([Y[l][Y['RecordID'] == r][0] for r in rec]) for l in LEVELS}
    with Pool(procs) as pool:
        for name, A, L in (('one point per recording', scale(M), YM), ('68 per species', scale(X[even]), {l: pd.factorize(y[even])[0] for l, y in Y.items()}), ('all syllables', S, Y)):
            R[name] = study(pool, A, L, seed, B); print('##', name, f'{time.time()-t:.0f}s', json.dumps(R[name]), flush=True)
    R['seconds'] = round(time.time() - t); json.dump(R, open(f'dev-frogs-{seed}.json', 'w'), indent=1)
