"""Many finished answers for one data set, and label-free measures of each. Card C27.   Self-check: answers.py
propose(X) -> {name: labels 0..k-1}; measure(X, P) -> (names, table). Nothing here sees the true groups."""
import numpy as np, warnings
from scipy.cluster.hierarchy import cut_tree, linkage
from scipy.sparse import coo_matrix, diags, identity
from scipy.sparse.linalg import eigsh
from sklearn.cluster import HDBSCAN, KMeans
from sklearn.mixture import GaussianMixture
from sklearn.neighbors import NearestNeighbors
from judges import dist
import lumber as U
warnings.filterwarnings('ignore')
tidy = lambda y: np.unique(y, return_inverse=True)[1]
def grid(n):
    g = list(range(2, 16))
    while g[-1] < 55: g.append(max(g[-1] + 1, int(round(g[-1] * 1.08))))
    return [k for k in g if k <= n // 8]
def scaled(X): X = X[:, X.var(0) > 0]; Z = X - X.mean(0); return Z / (Z.std() if X.shape[1] <= 3 else Z.std(0))      # 3 features or fewer: as they are. More: each to equal spread. Fixed before the first run

def fill(X, p):
    if (p >= 0).any() and (p < 0).any(): j = NearestNeighbors(n_neighbors=1).fit(X[p >= 0]).kneighbors(X[p < 0], return_distance=False)[:, 0]; p = p.copy(); p[p < 0] = p[p >= 0][j]
    return tidy(p)

def propose(X, seed=0, raw=False):
    n, d = X.shape; ks = grid(n); r = np.random.default_rng(seed); P = {'one': np.zeros(n, int)}; D = dist(X); E = U.tree(D); s = np.sort(r.choice(n, min(n, 2500), replace=False))
    for k in ks: P[f'kmeans {k}'] = KMeans(k, n_init=3, random_state=0).fit_predict(X)
    for m in ('ward', 'average'):
        C = cut_tree(linkage(X, m), ks); P.update({f'{m} {k}': C[:, i] for i, k in enumerate(ks)})
    for f in (.25, .08):
        cut, par, o = U.cuts(E, kmax=ks[-1] + 1, f=f); P.update({f'tree{f} {k}': U.groups(cut, par, o, k) for k in ks if k <= len(cut) + 1})
    for q in (.005, .01, .02, .05): P[f'hdbscan {q}'] = fill(X, HDBSCAN(min_cluster_size=max(5, int(n * q)), copy=True).fit_predict(X))
    for t in ('full', 'diag') if d <= 15 else ('diag',):
        for k in [k for k in ks if k <= (20 if t == 'full' else 12)]:
            try: P[f'{t} {k}'] = GaussianMixture(k, covariance_type=t, reg_covar=1e-4, random_state=0, max_iter=60).fit(X[s]).predict(X)
            except ValueError: pass
    nb = NearestNeighbors(n_neighbors=min(26, n)).fit(X); dn, jn = nb.kneighbors(X); dn, jn = dn[:, 1:], jn[:, 1:]
    m = min(10, jn.shape[1]); A = coo_matrix((np.ones(n * m), (np.repeat(np.arange(n), m), jn[:, :m].ravel())), (n, n)).tocsr(); A = .5 * (A + A.T); w = diags(1 / np.sqrt(np.asarray(A.sum(1)).ravel()))
    try:
        v, V = eigsh(identity(n) + w @ A @ w, k=min(ks[-1] + 1, n - 2), which='LA', v0=np.ones(n)); V = V[:, np.argsort(-v)]
        for k in ks: Q = V[:, :k]; P[f'spectral {k}'] = KMeans(k, n_init=3, random_state=0).fit_predict(Q / np.maximum(np.linalg.norm(Q, axis=1, keepdims=True), 1e-12))
    except Exception: pass
    if raw: return P, D, E, dn, jn                                    # answers2.py: equal answers are counted there
    seen, out = set(), {}
    for a, p in P.items():
        p = tidy(p); f = p[np.sort(np.unique(p, return_index=True)[1])]; h = np.argsort(f)[p].tobytes()      # the same answer under other numbers is kept once
        if h not in seen: seen.add(h); out[a] = p
    return out, D, E, dn, jn

def rand(a, b, ka, kb):
    C = np.bincount(a * kb + b, minlength=ka * kb).astype(float); C = C.reshape(ka, kb); n = len(a); c = lambda v: (v * (v - 1)).sum() / 2; x, y = c(C.sum(1)), c(C.sum(0)); e = x * y / max(n * (n - 1) / 2, 1); m = (x + y) / 2; return 1. if m == e else (c(C) - e) / (m - e)

NAMES = ['k', 'small', 'large', 'even', 'cross', 'cond', 'dunn', 'sil', 'silmin', 'ch', 'r2', 'db', 'bicf', 'bicd', 'gap_min', 'gap_med', 'gap_max', 'joins', 'left1', 'left2', 'hon', 'dip_min', 'dip_med', 'dip_low', 'dens', 'agree', 'agree_top', 'agree_fam', 'agree_near', 'wide']
def measure(X, P, D, E, dn, jn, seed=0):
    n, d = X.shape; r = np.random.default_rng(seed); s = np.sort(r.choice(n, min(n, 900), replace=False)); Ds = D[np.ix_(s, s)].astype(float); K = min(15, dn.shape[1]); core = np.maximum(dn[:, K - 1], 1e-12); lc = np.log(core); unit = np.median(core); total = ((X - X.mean(0)) ** 2).sum()
    T = np.log(core[:, None] / np.maximum(dn[:, :K - 1], 1e-12)); de = float(np.clip(1 / max(T.mean(), 1e-9), 1, d)); a, b, w = E[:, 0].astype(int), E[:, 1].astype(int), np.log(np.maximum(E[:, 2], 1e-12)); top = np.argsort(-w); ij, jj = np.repeat(np.arange(n), 10), jn[:, :10].ravel(); m25 = np.repeat(np.arange(n), dn.shape[1]); rows = []
    names = list(P); L = np.array([P[p][s] for p in names]); ks = [int(P[p].max()) + 1 for p in names]; q = len(names); AG = np.eye(q)
    for i in range(q):
        for j in range(i): AG[i, j] = AG[j, i] = rand(L[i], L[j], ks[i], ks[j])
    fam = np.array([p.split()[0] for p in names]); sides = np.full(n - 1, 0.); base = np.log(unit)
    for i, p in enumerate(names):
        y, k = P[p], ks[i]; c = np.bincount(y, minlength=k); f = dict.fromkeys(NAMES, 0.); f.update(k=np.log(k), small=np.log(c.min() / n), large=c.max() / n, even=-(c / n * np.log(c / n)).sum() / max(np.log(k), 1e-9) if k > 1 else 1.)
        M = np.zeros((k, d)); np.add.at(M, y, X); M /= c[:, None]; R = X - M[y]; W = (R ** 2).sum(); f['r2'] = 1 - W / total
        V = np.zeros((k, d)); np.add.at(V, y, R ** 2); V = V / c[:, None] + 1e-3; ll = -.5 * (c * np.log(V).sum(1)).sum() + (c * np.log(c / n)).sum(); f['bicd'] = (-2 * ll + (2 * k * d + k) * np.log(n)) / n / d
        if d <= 20:
            S = np.zeros((k, d, d))
            for g in range(k): Q = R[y == g]; S[g] = Q.T @ Q / c[g] + 1e-3 * np.eye(d)
            f['bicf'] = (-(2 * (-.5 * (c * np.linalg.slogdet(S)[1]).sum() + (c * np.log(c / n)).sum())) + (k * (d + d * (d + 1) / 2) + k) * np.log(n)) / n / d
        else: f['bicf'] = f['bicd']
        g = np.array([core[y == t].mean() for t in range(k)]) if k < 61 else core.mean(); lk = np.log(np.maximum(E[:, 2], 1e-12)); crossing = y[a] != y[b]; ok = np.ones(n - 1, bool); inside = ~crossing
        q9 = np.full(k, np.nan); big = np.full(k, np.nan)
        o = np.argsort(y[a][inside], kind='stable'); yi, wi = y[a][inside][o], w[inside][o]; st = np.searchsorted(yi, np.arange(k + 1))
        for t in range(k):
            v = wi[st[t]:st[t + 1]]
            if len(v) > 2: q9[t] = np.quantile(v, .9); z = np.partition(v, len(v) - 2); big[t] = z[-2] - np.median(v)      # the second longest: one stray point is not a gap
        f['wide'] = float(np.nansum(big * c) / n) if np.isfinite(big).any() else 0.; f['left1'] = float(np.nanmax(big)) if np.isfinite(big).any() else 0.
        z = top[:3 * k + 10]; un = z[inside[z]]; f['left2'] = float(w[un[min(2, len(un) - 1)]] - base) if len(un) else -3.; f['hon'] = float(np.mean(crossing[top[:max(k - 1, 1)]]))
        if k > 1:
            x = y[ij] != y[jj]; f['cross'] = x.mean(); cg = np.bincount(y[ij], x, minlength=k) / (10 * c); f['cond'] = cg.max()
            gp = w[crossing] - np.nanmax(np.c_[q9[y[a[crossing]]], q9[y[b[crossing]]], np.full(crossing.sum(), -50.)], axis=1); gp = np.minimum(gp, 5); f.update(gap_min=gp.min(), gap_med=np.median(gp), gap_max=gp.max(), joins=np.log(crossing.sum() / (k - 1)))
            near = dn.ravel()[y[m25] != y[jn.ravel()]]; near = np.sort(near)[:15]; f['dunn'] = min(np.log(np.average(near, weights=np.exp(-.5 * (np.arange(len(near)) / 5) ** 2)) / unit), 4) if len(near) else 4.
            ys = y[s]; cs = np.bincount(ys, minlength=k); H = np.zeros((len(s), k)); H[np.arange(len(s)), ys] = 1; O = Ds @ H; own = O[np.arange(len(s)), ys] / np.maximum(cs[ys] - 1, 1); O = O / np.maximum(cs, 1); O[:, cs == 0] = np.inf; O[np.arange(len(s)), ys] = np.inf; oth = O.min(1); sl = np.where(cs[ys] > 1, (oth - own) / np.maximum(np.maximum(oth, own), 1e-12), 0); f['sil'] = sl.mean(); f['silmin'] = min(sl[ys == t].mean() for t in range(k) if cs[t])
            f['ch'] = np.log(max((total - W) / (k - 1), 1e-12) / max(W / max(n - k, 1), 1e-12)); sg = np.sqrt((V.sum(1))); MD = dist(M) + np.eye(k) * 1e9; f['db'] = np.log(np.mean(((sg[:, None] + sg[None]) / np.maximum(MD, 1e-9)).max(1)) + 1e-9)
            pk = np.array([np.quantile(lc[y == t], .05) for t in range(k)]); e1, e2 = ij[x], jj[x]                       # dip at each border: thinnest point on the best crossing against the lower of the two peaks (Burman & Polonik; SigMA)
            if len(e1):
                key = np.minimum(y[e1], y[e2]) * k + np.maximum(y[e1], y[e2]); sad = np.maximum(lc[e1], lc[e2]); o = np.lexsort((sad, key)); kk, first, cnt = np.unique(key[o], return_index=True, return_counts=True); so = sad[o][first + np.minimum(2, cnt - 1)]; dp = de * np.sqrt(K / 2) * (so - np.maximum(pk[kk // k], pk[kk % k])); f.update(dip_min=float(dp.min()), dip_med=float(np.median(dp)), dip_low=float((dp < 1.64).sum() / k))
            else: f.update(dip_min=30., dip_med=30.)
        f['dens'] = float(np.sqrt(np.bincount(y, (lc - np.bincount(y, lc)[y] / c[y]) ** 2).sum() / n))
        other = fam != fam[i]; v = AG[i].copy(); v[i] = np.nan; f['agree'] = np.nanmean(v); f['agree_top'] = np.max(v[other]); f['agree_fam'] = np.mean([v[fam == h].max() for h in set(fam) if h not in (fam[i], 'one')]); near = np.array([abs(np.log(ks[j] / k)) < .3 and other[j] for j in range(q)]); f['agree_near'] = v[near].mean() if near.any() else 0.
        rows.append([f[h] for h in NAMES])
    F = np.nan_to_num(np.array(rows, float), nan=0., posinf=30., neginf=-30.); H = [h for h in NAMES if h != 'k']; J = [NAMES.index(h) for h in H]; real = np.array(ks) > 1; B = F[real] if real.any() else F      # beside each measure: its place among this data set's answers
    rank = np.array([[(B[:, j] < v[j]).mean() for j in J] for v in F]); fams = ('one', 'kmeans', 'ward', 'average', 'tree0.25', 'tree0.08', 'hdbscan', 'full', 'diag', 'spectral'); hot = np.array([[g == h for h in fams] for g in fam], float); whole = np.tile([np.log(n), np.log(d), de, B[:, NAMES.index('sil')].max(), B[:, NAMES.index('dunn')].max(), B[:, NAMES.index('dip_min')].max(), B[:, NAMES.index('agree_fam')].max(), w[top[min(2, n - 2)]] - base, lc.std()], (q, 1))
    return names, np.hstack([F, rank, hot, whole]).astype(np.float32)
COLUMNS = NAMES + ['rank ' + h for h in NAMES if h != 'k'] + ['is one', 'is kmeans', 'is ward', 'is average', 'is tree.25', 'is tree.08', 'is hdbscan', 'is full', 'is diag', 'is spectral', 'log n', 'log d', 'dimension', 'best sil', 'best dunn', 'best dip', 'best agree', 'third longest edge', 'density spread']

if __name__ == '__main__':
    import time; from sklearn.metrics import adjusted_rand_score as ar, silhouette_score
    r = np.random.default_rng(0); y = np.repeat(range(3), 200); X = scaled(r.normal(size=(600, 2)) + 9 * np.c_[y == 1, y == 2]); t = time.time(); P, *Q = propose(X); t1 = time.time(); N, F = measure(X, P, *Q); print(len(P), 'answers', f'{t1 - t:.1f} s, measures {time.time() - t1:.1f} s'); assert F.shape == (len(P), len(COLUMNS)) and np.isfinite(F).all()
    i = N.index('kmeans 3'); assert ar(P['kmeans 3'], y) > .98 and F[i, COLUMNS.index('dip_min')] > F[N.index('kmeans 4'), COLUMNS.index('dip_min')]; a, b = P['kmeans 3'], P['ward 5']; assert abs(rand(a, b, 3, 5) - ar(a, b)) < 1e-9
    assert abs(F[i, COLUMNS.index('sil')] - silhouette_score(Q[0], a, metric='precomputed')) < .01
    for Z in (r.normal(size=(60, 3)), r.normal(size=(200, 40)), np.repeat(r.normal(size=(50, 2)), 4, 0)): Z = scaled(Z); P, *Q = propose(Z); assert np.isfinite(measure(Z, P, *Q)[1]).all()
    print('answers: all checks pass')
