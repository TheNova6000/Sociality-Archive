"""Level finder, system version 1 (2026-12-22). One entry point that puts together the components that survived loops 1 to 4.
Every choice below names the result that chose it (docs/SYSTEM.md has the full table).

  find_levels(X, units=None, seed=0) -> dict with the kept groups (a tree), a label on every split, and a detection-limit note.

Steps:
  C1 representation  standardise; if `units` given, one point per unit (pseudobulk; R3, Squair 2021)
  C1b directions     keep the directions above the noise edge sN^2 (1 + sqrt(d/n))^2   (R4: limit 5 -> 4 at d >= 10, no added false finds)
  C2 tree            Ward
  C4 luck model      v1.1 data-type switch [experiment]: if every feature has <= 10 distinct values the data are discrete, and the
                     gate uses the copula luck model on the original features (Zoo trace: p 0.0003 vs Gaussian 0.099 at the
                     non-mammal node); otherwise:
                     gate: one Gaussian with the node's eigenvalues (Kimes 2017), on the noise-edge directions
                     label 'margins': the split also passes a Gaussian-copula luck model that keeps each feature's own
                     distribution (Q2: that null removes ring/curve/flat-long/skewed false finds, but as a gate it erases
                     groups that show along one direction, E22; so it is a label and an ambiguous one)
  C7 search          top-down; go below a split only if it passes the luck test at the Meinshausen bar (R1; Kimes 2017)
  C8 labels          every kept split gets labels, never used as gates (R1, R2):
                       bordered      gap5 width >= 1 + sqrt(8/d) and the half lasts >= 0.7   (round 8)
                       change        split height over the taller half's, against the Gaussian luck model (R2, GMYC idea)
                       margins       passes the copula luck model too (not explained by the feature margins alone)
  I15 limit note     the smallest separation (noise units) this n and d can detect, from the R0/R4 measurements
v1.3 additions (loop 5, all [experiment]; docs/experiment-log-loop5.md):
  dirs='both'        each split tested in the node's directions and in all features, kept if either passes at half the bar
  label island       two humps along the split line (an island) or only a shift (a tendency)          X26, X27
  label replicated   find_levels(..., replicate=True): both random halves find the group again          X28-X30
  transfer()         do branch A's levels hold in branch B (mutual nearest-neighbour carrying)           X31-X33
  scale='nn'         per-feature noise scale from nearest neighbours (E29: sd hides one-feature groups) X43-X49
  label agrees       find_levels(..., agree=True): the other feature scale finds the group too        X53
  evidence           agrees + replicated + island (0-3); with agree=True, replicate=True: >= 2 kept 28/47 real, 1/18 false (real panel)  X61-X63
Later loop-5 options (all [experiment], none default; table in docs/SYSTEM.md "Options added during loop 5 after 07:26"):
  scale='mix'|'rank'  X49, X60          igp_transfer()     X87 (card C9)         null='unicopula'   X88 (C10)
  null_rescale=True   X88b, rejected    bar='inherit'      X93 (C13), no gain    stat='gmm'         X95-X97 (C14)
  snap=True           X96b
"""
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import pdist, squareform
from scipy.stats import norm, rankdata

B = 50
DIRECTIONS = True
DISCRETE = False
# Loop 5 switches [experiment]. Defaults = v1.3 (was v1.1 until 06:19). Every variant tried is logged in docs/experiment-log-loop5.md.
DEFAULT = dict(dirs='both',   # v1.3 (loop 5 X6/X13/X19/X24): test each split in the node's directions AND all features; v1.1 = dirs='node'
               bar='meinshausen', B=50, link='ward', null='auto', min_size=10, split='binary', kmax=6, flatten=None, stab=None, stab_B=20, stab_mode='gate', stat='kimes',
               scale='sd', island=True, island_test='onehump', veto=None, kpick=None, null_rescale=False, snap=False)   # X66: every switch must be listed here,
               # or replicate()/agree() (which pass on the switches that differ from DEFAULT) silently drop it
CFG = dict(DEFAULT)

def standardise(X):
    s = X.std(0); keep = s > 1e-12; return (X[:, keep] - X[:, keep].mean(0)) / s[keep]

def nn_scale(X, k=1):
    """Loop 5 X44 [experiment]: per-feature noise scale from nearest-neighbour differences. Each item's nearest neighbour
    (full space, after a first sd scaling) is almost always in its own group, so |x_i - x_nn| measures within-group spread
    only; between-group separation does not inflate the scale (it does inflate the sd: a 50/50 mixture 'sep' apart has
    sd ~ sep/2, which caps every one-feature separation near 2 sd after standardising - X43/X44)."""
    from sklearn.neighbors import NearestNeighbors
    X = np.asarray(X, float); s = X.std(0); keep = s > 1e-12; X = X[:, keep]; Z = (X - X.mean(0)) / s[keep]
    j = NearestNeighbors(n_neighbors=k + 1).fit(Z).kneighbors(Z, return_distance=False)[:, k]
    sc = np.median(np.abs(X - X[j]), 0) * 1.4826 / np.sqrt(2)
    sc = np.where(sc > 1e-12, sc, s[keep])
    if CFG.get('scale') == 'mix': sc = np.sqrt(sc * s[keep])                 # X49: geometric mean of the nn and sd scales
    return (X - X.mean(0)) / sc

def rank_scale(X):
    """Loop 5 X60 [experiment]: each feature replaced by its normal scores (rank -> normal quantile): another reasonable
    weighting, which removes skew and outliers but keeps the order of items."""
    from scipy.stats import norm, rankdata
    X = np.asarray(X, float); keep = X.std(0) > 1e-12; X = X[:, keep]
    return norm.ppf((rankdata(X, axis=0) - .5) / len(X))

def noise_edge_directions(X):
    """C1b: principal components whose variance is above the noise edge (spiked-covariance rule)."""
    C = X - X.mean(0); n, d = C.shape; U, s, Vt = np.linalg.svd(C, full_matrices=False); lam = s ** 2 / n
    sN2 = (np.median(np.abs(C - np.median(C))) / .6745) ** 2; q = max(1, int((lam > sN2 * (1 + np.sqrt(d / n)) ** 2).sum()))   # v1.2 allowed 0 here: rejected (E24)
    return (U * s)[:, :q], q

def copula_luck(Y):
    """C4: one population with the right margins and correlation (Gaussian copula, empirical margins)."""
    n, d = Y.shape; S = np.column_stack([norm.ppf((rankdata(y) - .5) / n) for y in Y.T])
    R = np.corrcoef(S, rowvar=False) if d > 1 else np.ones((1, 1)); R = np.nan_to_num(R) * .99 + np.eye(d) * .01
    L = np.linalg.cholesky(R + 1e-9 * np.eye(d)); Q = np.sort(Y, 0)
    return lambda rng: Q[np.minimum((norm.cdf(rng.normal(size=(n, d)) @ L.T) * n).astype(int), n - 1), np.arange(d)]

def unimodal_margin(y, grid=256, steps=200):
    """C10 (Hennig & Lin 2015, sec. 3.5): a feature's margin smoothed to one hump - Gaussian KDE, Silverman bandwidth h0,
    widened by h0/20 until the density on the grid has one mode. Returns (grid points, CDF) for inverse-CDF sampling.
    Features with <= 10 distinct values keep their empirical margin (discrete margins carry no group evidence)."""
    y = np.asarray(y, float); n = len(y)
    if len(np.unique(y)) <= 10: return None
    sd = y.std(); iqr = np.subtract(*np.percentile(y, [75, 25])); h0 = .9 * min(sd, iqr / 1.34 if iqr > 0 else sd) * n ** -.2
    h0 = max(h0, 1e-6 * max(sd, 1e-12)); h = h0
    for _ in range(steps):
        g = np.linspace(y.min() - 3 * h, y.max() + 3 * h, grid); f = np.exp(-.5 * ((g[:, None] - y[None]) / h) ** 2).sum(1)
        df = np.diff(f); modes = np.sum((df[:-1] > 0) & (df[1:] <= 0))
        if modes <= 1: break
        h += h0 / 20
    F = np.cumsum(f); return g, F / F[-1]

def unicopula_luck(Y):
    """C10, loop 5 X88 [experiment]: one population with the data's rank correlation and each continuous margin smoothed
    to one hump (Hennig & Lin 2015). Unlike copula_luck it does not copy a two-humped margin into the luck model, and
    unlike gauss_luck it keeps skew and heavy tails out of the evidence for groups."""
    n, d = Y.shape; S = np.column_stack([norm.ppf((rankdata(y) - .5) / n) for y in Y.T])
    R = np.corrcoef(S, rowvar=False) if d > 1 else np.ones((1, 1)); R = np.nan_to_num(R) * .99 + np.eye(d) * .01
    L = np.linalg.cholesky(R + 1e-9 * np.eye(d)); Q = np.sort(Y, 0); M = [unimodal_margin(y) for y in Y.T]
    def draw(rng):
        U = norm.cdf(rng.normal(size=(n, d)) @ L.T); out = np.empty((n, d))
        for j in range(d):
            out[:, j] = Q[np.minimum((U[:, j] * n).astype(int), n - 1), j] if M[j] is None else np.interp(U[:, j], M[j][1], M[j][0])
            if M[j] is not None and CFG.get('null_rescale', False):   # X88b: smoothing adds h^2 to the variance; give the margin the data's mean and sd back
                out[:, j] = (out[:, j] - out[:, j].mean()) / max(out[:, j].std(), 1e-12) * Y[:, j].std() + Y[:, j].mean()
        return out
    return draw

def split_stats(Y, stat=None):
    """Spread of the top Ward split (Kimes's statistic) and its change-of-process ratio (R2)."""
    Z = linkage(Y, CFG['link']); n = len(Y); h = Z[-1, 2]; a, b = Z[-1, :2].astype(int)
    kid = max(Z[i - n, 2] if i >= n else 0. for i in (a, b))
    if (stat or CFG.get('stat')) == 'gmm':                            # X95 (card C14): 2n x (mean log-lik, 2 Gaussians - 1), top-5 PCs
        from sklearn.mixture import GaussianMixture
        P = Y - Y.mean(0); q = min(Y.shape[1], 5); P = P @ np.linalg.svd(P, full_matrices=False)[2][:q].T
        ll = [GaussianMixture(k, covariance_type='full', n_init=2, random_state=0, reg_covar=1e-6).fit(P).score(P) for k in (1, 2)]
        return 2 * n * (ll[1] - ll[0]), np.log(h / max(kid, 1e-12)), Z
    if (stat or CFG.get('stat')) == 'proj':                           # X14: spread share along the line through the two halves' centres
        lab = fcluster(Z, 2, 'maxclust'); u = Y[lab == 1].mean(0) - Y[lab == 2].mean(0); t = Y @ (u / max(np.linalg.norm(u), 1e-12))
        tot = ((t - t.mean()) ** 2).sum(); wit = sum(((t[lab == g] - t[lab == g].mean()) ** 2).sum() for g in (1, 2))
        return np.log(max(tot - wit, 1e-12) / max(tot, 1e-12)) - np.log(max(wit, 1e-12) / max(tot, 1e-12)), np.log(h / max(kid, 1e-12)), Z
    return np.log(h * h / 2 / max(((Y - Y.mean(0)) ** 2).sum(), 1e-12)), np.log(h / max(kid, 1e-12)), Z

def gap5_width(Y, rows):
    D = squareform(pdist(Y)); near = np.median((D + np.diag(np.full(len(Y), np.inf))).min(1)); C = D[np.ix_(rows, ~rows)]
    small = C.min(1) if rows.sum() <= len(Y) / 2 else C.min(0); return float(np.quantile(small, .05) / max(near, 1e-12))

def gauss_luck(Y):
    n = len(Y); s = np.linalg.svd(Y - Y.mean(0), compute_uv=False) / np.sqrt(n); return lambda rng: rng.normal(size=(n, len(s))) * s

def scalemix_luck(Y):
    """Loop 5 X23 [experiment]: one population whose tails are as heavy as the node's (never lighter than Gaussian).
    Mardia's kurtosis b2 vs its Gaussian value p(p+2); if heavier, rows are Gaussian (node eigenvalues) times sqrt(w),
    w ~ Gamma(k, 1/k) with E[w^2] = b2 / (p(p+2)). Two groups or a ring are lighter-tailed, so they keep the Gaussian."""
    n, p = Y.shape; C = Y - Y.mean(0); U, s_, Vt = np.linalg.svd(C, full_matrices=False); keep = s_ > 1e-9 * s_[0]
    D = (U[:, keep] * np.sqrt(n)); b2 = float(np.mean((D ** 2).sum(1) ** 2)); q = int(keep.sum()); ratio = b2 / (q * (q + 2))
    sd = s_ / np.sqrt(n)
    if ratio <= 1.02: return lambda rng: rng.normal(size=(n, len(sd))) * sd
    k = 1 / (ratio - 1)
    return lambda rng: rng.normal(size=(n, len(sd))) * sd * np.sqrt(rng.gamma(k, 1 / k, size=(n, 1)))

def sparse_view(Y):
    """Loop 5 X25 [experiment]: keep the ceil(sqrt(d)) features with the largest between-half share of an initial Ward split
    (the idea of sparse hierarchical clustering, Witten and Tibshirani 2010). Redone inside every luck draw."""
    d = Y.shape[1]; m = int(np.ceil(np.sqrt(d)))
    if d <= 3: return Y
    lab = fcluster(linkage(Y, 'ward'), 2, 'maxclust'); tot = ((Y - Y.mean(0)) ** 2).sum(0) + 1e-12
    wit = sum(((Y[lab == g] - Y[lab == g].mean(0)) ** 2).sum(0) for g in (1, 2)); return Y[:, np.argsort((tot - wit) / tot)[-m:]]

def snap_to(Y):
    """Loop 5 X96b [experiment] (card C14 addendum): luck draws get the data's ties. Each feature with < n/2 distinct values
    is snapped to its nearest observed value."""
    grids = [(j, np.unique(Y[:, j])) for j in range(Y.shape[1]) if len(np.unique(Y[:, j])) < len(Y) / 2]
    def f(Z):
        Z = Z.copy()
        for j, g in grids:
            k = np.clip(np.searchsorted(g, Z[:, j]), 1, len(g) - 1); lo, hi = g[k - 1], g[k]; Z[:, j] = np.where(Z[:, j] - lo < hi - Z[:, j], lo, hi)
        return Z
    return f if grids else (lambda Z: Z)

def _p(Y, make, rng, x, stat=None, tf=None):
    if CFG.get('snap'):
        sn = snap_to(Y); make0 = make; make = lambda r: sn(make0(r))
    null = np.array([split_stats(tf(make(rng)) if tf else make(rng), stat)[:2] for _ in range(CFG['B'])]); return norm.sf((np.array(x) - null.mean(0)) / (null.std(0, ddof=1) + 1e-12))

def _descend(rng, X, N, idx, parent, out):
    if len(idx) < CFG['min_size']: return
    Y = X[idx]
    if np.all(Y.std(0) < 1e-12): return
    use_copula = CFG['null'] == 'copula' or (CFG['null'] == 'auto' and DISCRETE)   # v1.1 data-type switch (Zoo trace)
    bar = .05 * (len(idx) - 1) / (N - 1) if CFG['bar'] == 'meinshausen' else .05
    views = [Y]
    if CFG['dirs'] == 'node' and not DISCRETE: views = [noise_edge_directions(Y)[0]]   # per node, as sc-SHC and R4 (root-only directions: E23)
    if CFG['dirs'] == 'both' and not DISCRETE: views = [noise_edge_directions(Y)[0], Y]; bar = bar / 2   # X6: either view, Bonferroni x2
    if CFG['dirs'] == 'three' and not DISCRETE: views = [noise_edge_directions(Y)[0], Y, ('sparse', Y)]; bar = bar / 3   # X25
    stats = ['kimes', 'proj'] if CFG['stat'] == 'either' else [CFG['stat']]
    if len(stats) > 1: bar = bar / 2                       # X21: Bonferroni over the two statistics too
    best = None
    for V in views:
        tf = None
        if isinstance(V, tuple): tf = sparse_view; V = V[1]      # the selection is redone on each luck draw
        for st_ in stats:
            if st_ == 'unimodal':                         # X22: luck = one hump along the held-out split line
                x, last, Zv = split_stats(V, 'kimes'); pv = unimodal_p(V, rng); pc = 1.
            else:
                luck = copula_luck(V) if use_copula else (scalemix_luck(V) if CFG['null'] == 'scalemix' else unicopula_luck(V) if CFG['null'] == 'unicopula' else gauss_luck(V))
                x, last, Zv = split_stats(tf(V) if tf else V, st_); pv, pc = _p(V, luck, rng, [x, last], st_, tf)
                if tf: Zv = linkage(V, CFG['link'])               # groups still come from the full node; only the test is sparse
            if best is None or pv < best[0]: best = (pv, pc, Zv, V)
    p, p_change, Z, Y = best
    if p >= bar: return
    lrng = np.random.default_rng(rng.integers(1 << 62))     # X69 (E31): labels get their own random stream, so a label's test never changes the groups
    if CFG.get('veto') == 'onehump':                       # X26: the split must also show two humps along its own line
        lab0 = fcluster(Z, 2, 'maxclust'); u = Y[lab0 == 1].mean(0) - Y[lab0 == 2].mean(0)
        if onehump_p(Y @ (u / max(np.linalg.norm(u), 1e-12)), lrng) >= .05: return
    p_margin = _p(Y, copula_luck(Y), lrng, [x, last])[0]
    lab = fcluster(Z, 2, 'maxclust'); rows = lab == 1; d = Y.shape[1]; width = gap5_width(Y, rows)   # E27: measured in the winning view; all-features version tried in X16 and was worse
    H = lambda i: Z[i - len(Y), 2] if i >= len(Y) else 1e-12; a, b = Z[-1, :2].astype(int); h = Z[-1, 2]
    lasts = {1: np.log(h / max(H(a), 1e-12)), 2: np.log(h / max(H(b), 1e-12))}      # fcluster label 1 is the first child
    st = _stability(Y, lab, lrng) if CFG['stab'] is not None else {1: np.nan, 2: np.nan}
    u = Y[lab == 1].mean(0) - Y[lab == 2].mean(0)           # X27 label: island (two humps along the split line) or tendency
    t_ = Y @ (u / max(np.linalg.norm(u), 1e-12))
    if CFG.get('island_test') == 'dip':                                   # X40: Hartigan's dip instead of the one-hump test
        import x39_dip; island = bool(x39_dip.dip_p(t_, lrng) < .05) if CFG.get('island', True) else None
    else: island = bool(onehump_p(t_, lrng, B=20) < .05) if CFG.get('island', True) else None
    for g in (1, 2):
        m = idx[lab == g]
        if len(m) < 5: continue
        if CFG['stab'] is not None and CFG['stab_mode'] == 'gate' and st[g] < CFG['stab']: continue      # X12: a group that does not reappear is not kept
        node = len(out); out.append(dict(items=m.tolist(), parent=parent, size=len(m), p=float(p), bar=bar,
            bordered=bool(width >= 1 + np.sqrt(8 / d) and lasts[g] >= .7), change=bool(p_change < bar), margins=bool(p_margin < bar), width=width, lasts=float(lasts[g]), stable=float(st[g]), island=island))
        _descend(rng, X, N, m, node, out)

def inherit(out, N, min_size, alpha=.05):
    """Loop 5 X93 [experiment] (card C13): Goeman & Finos 2012 inheritance procedure on a tree explored at a flat 0.05 bar.
    A node's test p and Bonferroni divisor are stored on its children (p, bar = alpha/m). Leaf weight = size. Returns the groups
    whose parent (or the root) is rejected under inheritance; parents re-indexed."""
    R = -1; kids = {R: []}; size = {R: N}; par = {}
    for i, g in enumerate(out):
        q = R if g['parent'] is None else g['parent']; kids.setdefault(q, []).append(i); kids.setdefault(i, []); size[i] = g['size']; par[i] = q
    pv = {v: (out[k[0]]['p'] * alpha / out[k[0]]['bar'] if k else np.inf) for v, k in kids.items()}   # p x m; reject if <= wealth
    test = {v: size[v] >= min_size for v in kids}; rej = set(); wealth = {v: 0. for v in kids}; wealth[R] = alpha
    def alive(v): return (test[v] and v not in rej) or any(alive(c) for c in kids[v])
    def give(v, a, came=None):
        if test[v] and v not in rej: wealth[v] += a; return
        live = [c for c in kids[v] if c != came and alive(c)]
        if live:
            w = sum(size[c] for c in live)
            for c in live: give(c, a * size[c] / w)
        elif v != R: give(par[v], a, v)
    changed = True
    while changed:
        changed = False
        for v in list(kids):
            if test[v] and v not in rej and wealth[v] > 0 and pv[v] <= wealth[v]:
                rej.add(v); a = wealth[v]; wealth[v] = 0.; give(v, a); changed = True
    keep = [i for i in range(len(out)) if par[i] in rej]; new = {o: n for n, o in enumerate(keep)}
    return [dict(out[i], parent=None if par[i] == R else new[par[i]]) for i in keep]

def _kway(Y, rng, kmax):
    """Loop 5 X3 [experiment]: best k in 2..kmax by k-means; statistic log(within SS / total SS) per k, each against the Gaussian
    luck model with the node's eigenvalues; the k with the largest z wins; p is Bonferroni-corrected over the k tried."""
    from sklearn.cluster import KMeans
    def W(Z, k):
        km = KMeans(k, n_init=2, random_state=0).fit(Z); return np.log(km.inertia_ / max(((Z - Z.mean(0)) ** 2).sum(), 1e-12)), km.labels_
    K = [k for k in range(2, kmax + 1) if k * 5 <= len(Y)]; obs = {k: W(Y, k) for k in K}; make = gauss_luck(Y)
    null = np.array([[W(Zn, k)[0] for k in K] for Zn in (make(rng) for _ in range(CFG['B']))])
    z = [(null[:, i].mean() - obs[k][0]) / (null[:, i].std(ddof=1) + 1e-12) for i, k in enumerate(K)]
    if CFG.get('kpick') == 'first':                         # X3b: smallest k whose own p passes (parsimony)
        bar = CFG['_bar'] / len(K); i = next((j for j, zz in enumerate(z) if norm.sf(zz) < bar), int(np.argmax(z)))
    else: i = int(np.argmax(z))
    return min(1., norm.sf(z[i]) * len(K)), obs[K[i]][1], K[i]

def _descend_kway(rng, X, N, idx, parent, out):
    if len(idx) < CFG['min_size']: return
    Y = X[idx]
    if np.all(Y.std(0) < 1e-12): return
    if CFG['dirs'] == 'node' and not DISCRETE: Y = noise_edge_directions(Y)[0]
    bar = .05 * (len(idx) - 1) / (N - 1) if CFG['bar'] == 'meinshausen' else .05; CFG['_bar'] = bar; p, lab, k = _kway(Y, rng, CFG['kmax'])
    if p >= bar: return
    for g in range(k):
        m = idx[lab == g]
        if len(m) < 5: continue
        node = len(out); out.append(dict(items=m.tolist(), parent=parent, size=len(m), p=float(p), bar=bar, k=k,
                                         bordered=False, change=False, margins=False, width=float('nan')))
        _descend_kway(rng, X, N, m, node, out)

def _stability(Y, lab, rng):
    """Loop 5 X9/X12 [experiment]: mean best Jaccard of each child with a child of the Ward top split on 80% subsamples."""
    out = {1: [], 2: []}; n = len(Y)
    for _ in range(CFG['stab_B']):
        sub = rng.choice(n, int(.8 * n), replace=False); l2 = fcluster(linkage(Y[sub], CFG['link']), 2, 'maxclust')
        for g in (1, 2):
            m = set(np.flatnonzero(lab[sub] == g).tolist())
            out[g].append(max(len(m & set(np.flatnonzero(l2 == c).tolist())) / max(len(m | set(np.flatnonzero(l2 == c).tolist())), 1) for c in (1, 2)))
    return {g: float(np.mean(v)) for g, v in out.items()}

def _modes(t, h, grid):
    f = np.exp(-.5 * ((grid[:, None] - t[None, :]) / h) ** 2).sum(1); return int(((f[1:-1] > f[:-2]) & (f[1:-1] > f[2:])).sum())

def silverman_p(t, rng, B=30):
    """Loop 5 X22 [experiment]: Silverman's (1981) bandwidth test of one mode, smoothed bootstrap with variance correction
    (Efron), Hall and York's factor 1.13 on the critical bandwidth. Small p = more than one hump."""
    t = (t - t.mean()) / max(t.std(), 1e-12); grid = np.linspace(t.min() - 1, t.max() + 1, 256); lo, hi = 1e-3, 3.
    for _ in range(30):
        mid = (lo + hi) / 2
        if _modes(t, mid, grid) > 1: lo = mid
        else: hi = mid
    h = hi * 1.13; n = len(t)
    def hcrit(y):
        g = np.linspace(y.min() - 1, y.max() + 1, 256); a, b = 1e-3, 3.
        for _ in range(20):
            m = (a + b) / 2
            if _modes(y, m, g) > 1: a = m
            else: b = m
        return b
    null = []
    for _ in range(B):                                  # X22b: normal fit to the bootstrap critical bandwidths (no p floor, E17 lesson)
        y = t[rng.integers(0, n, n)] + h * rng.normal(size=n); null.append(np.log(hcrit(y / np.sqrt(1 + h * h))))
    null = np.array(null); return float(norm.sf((np.log(hi) - null.mean()) / (null.std(ddof=1) + 1e-12)))

def unimodal_p(Y, rng):
    """Split the node's items in two random halves; learn the Ward split direction on one, test one mode on the other."""
    n = len(Y); perm = rng.permutation(n); A, Bh = perm[: n // 2], perm[n // 2:]
    lab = fcluster(linkage(Y[A], CFG['link']), 2, 'maxclust'); u = Y[A][lab == 1].mean(0) - Y[A][lab == 2].mean(0)
    if min((lab == 1).sum(), (lab == 2).sum()) < 3: return 1.
    return silverman_p(Y[Bh] @ (u / max(np.linalg.norm(u), 1e-12)), rng)

def _unifit(c):
    """Best one-hump fit to bin counts c: for every mode bin, increasing isotonic fit on the left, decreasing on the right."""
    from sklearn.isotonic import IsotonicRegression
    best = (np.inf, None); k = np.arange(len(c))
    for m in range(len(c)):
        L_ = IsotonicRegression(increasing=True).fit_transform(k[:m + 1], c[:m + 1]) if m > 0 else c[:1]
        R_ = IsotonicRegression(increasing=False).fit_transform(k[m:], c[m:])
        f = np.r_[L_, R_[1:]]; e = np.abs(c - f).sum()
        if e < best[0]: best = (e, f)
    return best

def onehump_p(t, rng, B=40):
    """Loop 5 X26 [experiment]: misfit of the best one-hump histogram, against draws from that fit itself (so the luck is
    shaped like the data: skewed, flat or heavy-tailed, but with one hump). Small p = more than one hump."""
    n = len(t); nb = max(8, int(2 * np.sqrt(n))); edges = np.linspace(t.min(), t.max() + 1e-9, nb + 1)
    c = np.histogram(t, edges)[0].astype(float); e0, f = _unifit(c); prob = np.clip(f, 0, None); prob = prob / prob.sum()
    null = [_unifit(rng.multinomial(n, prob).astype(float))[0] for _ in range(B)]
    return float(norm.sf((e0 - np.mean(null)) / (np.std(null, ddof=1) + 1e-12)))

def flatten(groups, thr, key='lasts'):
    """Loop 5 X8 [experiment]: drop kept groups that do not last (log of parent height over own height < thr): they are
    intermediate binary merges of a k-way level (E16). Their children move up to the dropped group's parent."""
    drop = {i for i, g in enumerate(groups) if g.get(key, np.inf) < thr}
    def up(p):
        while p is not None and p in drop: p = groups[p]['parent']
        return p
    keep = [i for i in range(len(groups)) if i not in drop]; new = {o: n for n, o in enumerate(keep)}
    return [dict(groups[i], parent=None if up(groups[i]['parent']) is None else new[up(groups[i]['parent'])]) for i in keep]

def transfer(XA, RA, XB, RB, bar=.7, scale='sd'):
    """Loop 5 X31-X33 [experiment]: do branch A's levels hold in branch B? Each branch is standardised on its own (per-branch
    scaling: levels relative to their branch). A's group g is carried to B (each B item takes the group of its nearest A
    item); it transfers if its best B match reaches Jaccard >= bar AND that B group, carried back to A, matches g again
    (mutual; chance rate 14% on made-up branches with different levels, 95% kept when levels are shared).
    Returns one dict per A group: transfers (bool), match (index of the B group or None), jaccard.
    scale: 'sd' (default) or the find_levels scale ('nn', 'mix', 'rank'); E32 (C9 card): the default sd scaling here can
    differ from the scale the levels were found with."""
    from sklearn.neighbors import NearestNeighbors
    f = nn_scale if scale in ('nn', 'mix') else rank_scale if scale == 'rank' else standardise
    ZA, ZB = f(np.asarray(XA, float)), f(np.asarray(XB, float))
    nn = NearestNeighbors(n_neighbors=1).fit(ZA).kneighbors(ZB, return_distance=False)[:, 0]
    mm = NearestNeighbors(n_neighbors=1).fit(ZB).kneighbors(ZA, return_distance=False)[:, 0]
    GB = [set(g['items']) for g in RB['groups']]; out = []
    for g in RA['groups']:
        S = set(np.flatnonzero(np.isin(nn, g['items'])).tolist()); j = [len(S & h) / max(len(S | h), 1) for h in GB]
        if not j or max(j) < bar: out.append(dict(transfers=False, match=None, jaccard=max(j) if j else 0.)); continue
        k = int(np.argmax(j)); back = set(np.flatnonzero(np.isin(mm, RB['groups'][k]['items'])).tolist()); A_ = set(g['items'])
        out.append(dict(transfers=bool(len(back & A_) >= bar * len(back | A_)), match=k, jaccard=float(j[k])))
    return out

def igp_transfer(XA, RA, XB, scale='sd', B=99, seed=0, alpha=.05, min_size=5, null='gauss'):
    """Loop 5 X87 [experiment], after Kapp & Tibshirani 2007 (card C9): does each of branch A's groups hold in branch B,
    WITHOUT finding B's own groups? Each B item takes the group membership of its nearest A item (the carry). The
    in-group proportion IGP of group g in B = share of its carried B items whose nearest B neighbour is also carried.
    Luck model (adapted; theirs permutes centroids): B is replaced by Gaussian data with B's mean and covariance, carried
    with the same A, B times; p = (1 + #(null IGP >= real IGP)) / (B + 1). Returns per A group: igp, p, size_in_B, holds."""
    from sklearn.neighbors import NearestNeighbors
    f = nn_scale if scale in ('nn', 'mix') else rank_scale if scale == 'rank' else standardise
    ZA, ZB = f(np.asarray(XA, float)), f(np.asarray(XB, float)); d = min(ZA.shape[1], ZB.shape[1]); ZA, ZB = ZA[:, :d], ZB[:, :d]
    fitA = NearestNeighbors(n_neighbors=1).fit(ZA); G = [np.asarray(g['items']) for g in RA['groups']]
    def igps(Z):
        a = fitA.kneighbors(Z, return_distance=False)[:, 0]; nb = NearestNeighbors(n_neighbors=2).fit(Z).kneighbors(Z, return_distance=False)[:, 1]
        out = []
        for g in G:
            m = np.isin(a, g); n = int(m.sum()); out.append((m[nb][m].mean() if n else 0., n))
        return out
    real = igps(ZB); rng = np.random.default_rng(seed)
    if null == 'region':   # X87b, as Kapp & Tibshirani: keep B; random groups of the same size = the m B items nearest a random point in B's PC box
        nb = NearestNeighbors(n_neighbors=2).fit(ZB).kneighbors(ZB, return_distance=False)[:, 1]; Bc = ZB - ZB.mean(0)
        U, S_, Vt = np.linalg.svd(Bc, full_matrices=False); P = Bc @ Vt.T; lo, hi = P.min(0), P.max(0); fitB = NearestNeighbors().fit(ZB)
        nullv = np.zeros((B, len(G)))
        for b in range(B):
            c = (rng.uniform(lo, hi) @ Vt + ZB.mean(0))[None]
            for k, (_, n) in enumerate(real):
                if n == 0: continue
                ii = fitB.kneighbors(c, n_neighbors=n, return_distance=False)[0]; m = np.zeros(len(ZB), bool); m[ii] = True; nullv[b, k] = m[nb][m].mean()
        null = nullv
    else:
        mu, C = ZB.mean(0), np.cov(ZB.T) + 1e-9 * np.eye(d)
        null = np.array([[v for v, _ in igps(rng.multivariate_normal(mu, C, len(ZB)))] for _ in range(B)])
    res = []
    for k, (v, n) in enumerate(real):
        p = (1 + np.sum(null[:, k] >= v)) / (B + 1)
        res.append(dict(igp=float(v), p=float(p), size_in_B=n, holds=bool(n >= min_size and p < alpha)))
    return res

def detection_limit(n, d):
    """Smallest centre distance (noise units) found in >= 80% for two equal Gaussian groups, from R0 (V5) and R4 (pca rule).
    Rough table: 4 when d <= 5 or n >= 240 with the noise-edge directions, else 5; 6 for n <= 60 and d >= 10 without them."""
    return 4. if (d <= 5 or n >= 240) else 5.

def replicate_labels(X, groups, seed, cfg):
    """Loop 5 X28-X30 [experiment]: run the system on two random halves of the items; a full-data group is 'replicated' if its
    part in each half matches a group found in that half (Jaccard >= 0.7). Fresh data finding the same group is the
    measurable meaning of a level that holds (real panel: real 65%, false 12%; made-up: real 94-97%, shape artefacts 37%)."""
    rng = np.random.default_rng([seed, 99]); perm = rng.permutation(len(X)); halves = [np.sort(perm[: len(X) // 2]), np.sort(perm[len(X) // 2:])]
    found = []
    for h in halves:
        R = find_levels(X[h], seed=seed, replicate=False, **cfg); found.append((h, [set(h[g['items']].tolist()) for g in R['groups']]))
    for g in groups:
        G = set(g['items']); ok = True
        for h, F in found:
            part = G & set(h.tolist()); ok &= bool(part) and any(len(part & f) >= .7 * len(part | f) for f in F)
        g['replicated'] = bool(ok)
    return groups

def find_levels(X, units=None, seed=0, directions=True, replicate=False, agree=False, **cfg):
    CFG.clear(); CFG.update(DEFAULT); CFG.update(cfg)
    if not directions: CFG['dirs'] = 'none'
    rng = np.random.default_rng(seed); X = np.asarray(X, float)
    if units is not None:
        u = np.unique(units, return_inverse=True)[1]; X = np.array([X[u == k].mean(0) for k in range(u.max() + 1)])
    global DIRECTIONS, DISCRETE; DIRECTIONS = CFG['dirs'] != 'none'
    DISCRETE = bool(all(len(np.unique(c)) <= 10 for c in np.asarray(X, float).T))   # v1.1: every feature has <= 10 values -> discrete data
    X = nn_scale(X) if CFG.get('scale') in ('nn', 'mix') else rank_scale(X) if CFG.get('scale') == 'rank' else standardise(X); q = max(1, noise_edge_directions(X)[1]) if DIRECTIONS else X.shape[1]
    out = []; (_descend_kway if CFG['split'] == 'kway' else _descend)(rng, X, len(X), np.arange(len(X)), None, out)
    if CFG['bar'] == 'inherit': out = inherit(out, len(X), CFG['min_size'])
    if CFG['flatten'] is not None: out = flatten(out, CFG['flatten'])
    if CFG['stab'] is not None and CFG['stab_mode'] == 'drop': out = flatten(out, CFG['stab'], key='stable')   # X12b: drop, keep looking inside
    if agree:                                                              # X53 [experiment]: does the other feature scale find it too?
        keep_cfg = dict(CFG); oc = {k: v for k, v in keep_cfg.items() if k in DEFAULT and v != DEFAULT[k]}
        oc['scale'] = 'sd' if keep_cfg.get('scale') in ('nn', 'mix') else 'nn'
        other = [set(g['items']) for g in find_levels(np.asarray(X), seed=seed, **oc)['groups']]
        for g in out: G = set(g['items']); g['agrees'] = any(len(G & h) >= .8 * len(G | h) for h in other)
        CFG.clear(); CFG.update(keep_cfg)
    if replicate:
        keep_cfg = dict(CFG); out = replicate_labels(np.asarray(X), out, seed, {k: v for k, v in keep_cfg.items() if k in DEFAULT and v != DEFAULT[k]})
        CFG.clear(); CFG.update(keep_cfg)
    for g in out:                                                           # X61-X63 [experiment]: how many pieces of evidence the level carries
        g['evidence'] = int(bool(g.get('agrees'))) + int(bool(g.get('replicated'))) + int(bool(g.get('island')))
    return dict(groups=out, n=len(X), directions=q, discrete=DISCRETE, limit=detection_limit(len(X), q),
                note=f'groups closer than about {detection_limit(len(X), q):.0f} noise units cannot be found reliably at n={len(X)}, {q} directions')
