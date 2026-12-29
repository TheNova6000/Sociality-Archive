"""A12: the system (not told k) and baselines on the DEVELOPMENT half of the Gagolewski battery, with every failure traced to a component.

    battery.py <seed> <scale> <processors>      scale 1 = the real run (downloads the data); scale 0 = stand-in on made-up data, no download

Plan: experiments/A12-benchmark-battery/PREREGISTRATION.md. Data: github.com/gagolews/clustering-data-v1 v1.1.0 (AGPL-3, research use).
Writes a12-battery.json (one record per set and seed) and prints one line per record."""
import gzip, io, json, os, sys, time, traceback, urllib.request, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
from collections import Counter
from multiprocessing import Pool
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics import adjusted_rand_score
import levels_v1 as L
warnings.filterwarnings('ignore')

DEV = dict(fcps='target engytime chainlink atom twodiamonds', sipu='a1 a2 a3 s1 s2 s3 s4', graves='ring ring_noisy ring_outliers parabolic',
           other='square chameleon_t4_8k chameleon_t5_8k chameleon_t8_8k', wut='labirynth stripes windows mk1 mk2 mk3 mk4 graph isolation x1 x2 x3')
DEV = {n: b for b, s in DEV.items() for n in s.split()}
DATA = 'https://raw.githubusercontent.com/gagolews/clustering-data-v1/v1.1.0/{}/{}.{}.gz'
RES = 'https://raw.githubusercontent.com/gagolews/clustering-results-v1/master/original/{}/{}/{}.result{}.gz'
KMAX = 60

def get(url):
    for i in range(4):
        try: return gzip.decompress(urllib.request.urlopen(url, timeout=120).read())
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(3 * (i + 1))
        except OSError: time.sleep(3 * (i + 1))
    raise OSError('could not download ' + url)

def load(name):
    if name not in DEV: raise SystemExit(f'{name} is held out')
    b = DEV[name]; X = np.loadtxt(io.BytesIO(get(DATA.format(b, name, 'data'))), ndmin=2); labs = []
    for i in range(10):
        t = get(DATA.format(b, name, f'labels{i}'))
        if t is None: break
        labs.append(np.loadtxt(io.BytesIO(t)).astype(int))
    pub = {}
    for m, want in (('Genie', 'Genie_G0.3'), ('Lumbermark', None)):
        for k in sorted({len(set(y[y > 0])) for y in labs}):
            t = get(RES.format(m, b, name, k))
            if t is None: continue
            rows = t.decode().splitlines(); head = [h.strip('"') for h in rows[0].split(',')]
            P = np.array([[float(v) for v in r.split(',')] for r in rows[1:] if r.strip()])
            if len(P) != len(X): print(f'  {name} {m} k={k}: {len(P)} rows for {len(X)} items, skipped', flush=True); continue
            for j, h in enumerate(head):
                if want is None or h.startswith(want): pub.setdefault(h, {})[k] = P[:, j].astype(int)
    return X, labs, pub

def standin(name, seed):
    """Made-up sets with the shapes and label format of the real ones (noise = 0, several labellings)."""
    r = np.random.default_rng(seed)
    if name == 'blobs': y = np.repeat(np.arange(1, 5), 60); X = r.normal(size=(240, 2)) + 9 * np.array([[0, 0], [0, 1], [1, 0], [1, 1]])[y - 1]
    elif name == 'ring': y = np.repeat([1, 2], 150); a = r.uniform(0, 2 * np.pi, 300); R = np.where(y == 1, 8, 1) + r.normal(0, .3, 300); X = np.c_[R * np.cos(a), R * np.sin(a)]
    elif name == 'noisy': y = np.repeat([1, 2, 0], [100, 100, 10]); X = np.c_[r.normal(size=210) + 12 * (y == 1), r.normal(size=210), r.normal(size=210)]; X[y == 0] = r.uniform(-20, 20, (10, 3))
    else: y = np.ones(200, int); y[100:] = 2; X = r.normal(size=(200, 2)) * [1, 50]; X[y == 2, 0] += 9      # needs per-feature scaling
    labs = [y] + ([np.where(y > 2, 2, y)] if name == 'blobs' else []); return X, labs, {'fake': {len(set(q[q > 0])): q for q in labs}}

def ar(y, p): m = y > 0; return float(adjusted_rand_score(y[m], np.asarray(p)[m]))
def best(labs, p): return max(ar(y, p) for y in labs)

def leaves(groups, n):
    """Each item's deepest kept group (0 = in none). Children are stored after their parents, so later groups overwrite."""
    lab = np.zeros(n, int); assert all(g['parent'] is None or g['parent'] < i for i, g in enumerate(groups))
    for i, g in enumerate(groups): lab[g['items']] = i + 1
    return lab
def top(groups, n): return leaves([g if g['parent'] is None else dict(g, items=[]) for g in groups], n)

def held(Z, y):
    """Mean over true groups of the best Jaccard with any node of the tree Z; noise (0) left out."""
    ks = np.unique(y[y > 0]); n = len(y); C = np.zeros((2 * n - 1, len(ks)))
    C[:n] = y[:, None] == ks
    for i, (a, b) in enumerate(Z[:, :2].astype(int)): C[n + i] = C[a] + C[b]
    s = C.sum(1, keepdims=True); return float((C / np.maximum(s + C[-1] - C, 1)).max(0).mean())

def pick(scores): return max(scores, key=scores.get)

def baselines(X, labs, Zw):
    from sklearn.cluster import HDBSCAN, KMeans
    from sklearn.metrics import calinski_harabasz_score, silhouette_score
    from sklearn.mixture import GaussianMixture
    from sklearn.neighbors import NearestNeighbors, kneighbors_graph
    from scipy.sparse import diags, identity
    from scipy.sparse.linalg import eigsh
    n = len(X); km = min(KMAX, n // 5); out = {}
    def fill(p):
        if (p >= 0).any() and (p < 0).any(): p = p.copy(); j = NearestNeighbors(n_neighbors=1).fit(X[p >= 0]).kneighbors(X[p < 0], return_distance=False)[:, 0]; p[p < 0] = p[p >= 0][j]
        return p
    out['hdbscan'] = fill(HDBSCAN(copy=True).fit_predict(X)); out['hdbscan-1pc'] = fill(HDBSCAN(min_cluster_size=max(5, n // 100), copy=True).fit_predict(X))
    P = {k: fcluster(Zw, k, 'maxclust') for k in range(2, km + 1)}; out['ward-ch'] = P[pick({k: calinski_harabasz_score(X, p) for k, p in P.items() if len(set(p)) > 1})]
    P = {k: KMeans(k, n_init=5, random_state=0).fit_predict(X) for k in range(2, km + 1)}
    out['kmeans-sil'] = P[pick({k: silhouette_score(X, p, sample_size=min(n, 3000), random_state=0) for k, p in P.items()})]
    bic, lab, since = np.inf, None, 0
    for k in range(1, km + 1):                                    # stops once 10 more groups have not improved BIC
        g = GaussianMixture(k, n_init=2, random_state=0).fit(X); b = g.bic(X)
        if b < bic: bic, lab, since = b, g.predict(X), 0
        else: since += 1
        if since >= 10: break
    out['gmm-bic'] = lab
    A = kneighbors_graph(X, 10); A = .5 * (A + A.T); D = diags(1 / np.sqrt(np.asarray(A.sum(1)).ravel())); q = min(km + 1, n - 2)
    w, V = eigsh(identity(n) + D @ A @ D, k=q, which='LA', v0=np.ones(n)); o = np.argsort(-w); lam = 2 - w[o]; lam = np.maximum(lam, 0)
    for m, k in (('spectral-gap', int(np.argmax(np.diff(lam))) + 1), ('spectral-ratio', int(np.argmax((lam[1:] + 1e-3) / (lam[:-1] + 1e-3))) + 1)):   # largest gap; largest relative gap
        U = V[:, o[:k]]; U = U / np.maximum(np.linalg.norm(U, axis=1, keepdims=True), 1e-12); out[m] = KMeans(k, n_init=5, random_state=0).fit_predict(U)
    return out

def one(job):
    name, seed, scale, full = job; t = time.time()
    try:
        X, labs, pub = load(name) if scale else standin(name, seed)
        X = X[:, X.var(0) > 0]; n = len(X); r = dict(name=name, seed=seed, n=n, d=X.shape[1], ks=[len(set(y[y > 0])) for y in labs], noise=int((labs[0] == 0).sum()))
        G = L.find_levels(X, seed=seed, island=False)['groups']; p, tp = leaves(G, n), top(G, n)
        y = max(labs, key=lambda q: ar(q, p)); k = len(set(y[y > 0]))
        r.update(ours=best(labs, p), ours_top=best(labs, tp), k_ours=len(set(p)), k_true=k, seconds_ours=time.time() - t, partition=p.tolist())
        r['groups'] = [dict(size=g['size'], parent=g['parent'], p=g['p'], bar=g['bar'], bordered=g['bordered']) for g in G]
        if full:
            Xc = (X - X.mean(0)) / X.std(); Xs = L.standardise(X); T = {'ward-std': linkage(Xs, 'ward')}
            for m in ('ward', 'single', 'average', 'complete'): T[m] = linkage(Xc, m)
            r['held'] = {m: held(Z, y) for m, Z in T.items()}
            r['told_k'] = {f'{m} told k': max(ar(q, fcluster(Z, len(set(q[q > 0])), 'maxclust')) for q in labs) for m, Z in T.items()}
            for h, by in pub.items(): r['told_k'][h] = max((ar(q, by[c]) for q in labs if (c := len(set(q[q > 0]))) in by), default=None)
            B = baselines(Xc, labs, T['ward']); r['free'] = {m: best(labs, q) for m, q in B.items()}; r['k_free'] = {m: len(set(q)) for m, q in B.items()}
            J = r['held']; others = max(J[m] for m in ('single', 'average', 'complete'))
            r['cls'] = ('F0' if r['ours'] >= .95 else 'F1' if J['ward-std'] < .9 <= J['ward'] else 'F2' if J['ward-std'] < .9 <= others else 'F3' if J['ward-std'] < .9
                        else 'F4' if r['k_ours'] < k else 'F5')
        r['seconds'] = time.time() - t; return r
    except Exception: return dict(name=name, seed=seed, error=traceback.format_exc())

def wilson(k, n, z=1.96):
    p = k / n; c = (p + z * z / 2 / n) / (1 + z * z / n); h = z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / (1 + z * z / n); return f'{k}/{n} = {p:.0%} (95% CI {c - h:.0%} to {c + h:.0%})'

def report(R):
    M = [r for r in R if 'cls' in r]; S = {'v1.3 leaves': [r['ours'] for r in M], 'v1.3 first split': [r['ours_top'] for r in M]}
    for part in ('free', 'told_k'):
        for m in sorted({m for r in M for m in r[part]}): S[m] = [v for r in M if (v := r[part].get(m)) is not None]
    print('\nMETHOD, sets, solved (AR >= .95), below .8, median, mean')
    for m, v in S.items(): print(f'{m:28s} {len(v):3d}  {wilson(sum(x >= .95 for x in v), len(v)):38s} {sum(x < .8 for x in v):3d}  {np.median(v):.2f}  {np.mean(v):.2f}')
    print('failure classes', dict(sorted(Counter(r['cls'] for r in M).items())))

if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
    if seed >= 9000: raise SystemExit('this program is development only')
    import scipy, sklearn
    ver = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__); print(ver, flush=True)
    jobs = [(n, seed, scale, True) for n in (DEV if scale else ('blobs', 'ring', 'noisy', 'stretched'))]
    small = 'target atom chainlink twodiamonds ring ring_noisy ring_outliers parabolic square mk1 mk2 mk3 mk4 x1 x2 x3'.split() if scale else ['blobs']
    jobs += [(n, seed + i, scale, False) for i in (1, 2) for n in small]; big = ('chameleon', 'isolation', 'a3', 'a2', 's'); jobs.sort(key=lambda j: not j[0].startswith(big))
    R = []; t0 = time.time()
    with Pool(procs) as pool:
        for r in pool.imap_unordered(one, jobs, chunksize=1):
            R.append(r); json.dump(dict(versions=ver, records=R), open('a12-battery.json', 'w'))
            if 'error' in r: print(r['name'], r['seed'], 'ERROR', r['error'], flush=True); continue
            x = f" {r['cls']} held {r['held']['ward-std']:.2f} | free " + ' '.join(f'{m} {v:.2f}(k{r["k_free"][m]})' for m, v in r['free'].items()) + ' | told k ' + ' '.join(f'{m[:14]} {v:.2f}' for m, v in r['told_k'].items() if v is not None) if 'cls' in r else ''
            print(f"{r['name']} s{r['seed']} n{r['n']} k{r['k_true']}: ours {r['ours']:.2f} (k {r['k_ours']}, first split {r['ours_top']:.2f}){x} [{r['seconds']:.0f} s, at {time.time() - t0:.0f} s]", flush=True)
    report(R); print('errors:', [r['name'] for r in R if 'error' in r])
