"""Idea I63, cheap form: the smallest number of groups that could have made the data. Card C38, section 4.   look65.py <part> <parts> <sets per kind> <folder> [first set: also ask about twice as many groups]
For k = 1, 2, ...: fit k Gaussian groups, note how much k + 1 groups improve the fit; draw ROUNDS data sets from the fitted groups, treat them alike; stop at the first k whose improvement is not above the drawn ones (mean + 2 sd).
Two ways to draw: 'round' (Gaussian groups) and 'skew' (each axis of each group keeps its own lean and tails: Tukey's g and h, always one hump). Explains, claims nothing."""
import sys, time, warnings, numpy as np
from sklearn.mixture import GaussianMixture
from sklearn.metrics import adjusted_rand_score as AR
warnings.filterwarnings('ignore'); KINDS = ('bent', 'overlap', 'long', 'skewed', 'steps', 'gauss', 'tails', 'many'); ROUNDS, TOP, N, DIM = 10, 12, 500, 8; Zq = 1.2816
def fit(X, k): return GaussianMixture(k, covariance_type='full' if X.shape[1] <= 5 else 'diag', reg_covar=1e-3, random_state=0, max_iter=50, n_init=1).fit(X)
def gh(v):
    """Centre, scale, lean g and tail h of one column, from its quantiles."""
    a, b, m, c, d = np.quantile(v, (.025, .1, .5, .9, .975)); lo, hi = max(m - b, 1e-6), max(c - m, 1e-6); g = np.clip(np.log(hi / lo) / Zq, -1, 1); t = lambda z: z if abs(g) < 1e-3 else (np.exp(g * z) - 1) / g; h = np.clip(np.log(max(d - a, 1e-9) / (hi + lo) * (t(Zq) - t(-Zq)) / (t(1.96) - t(-1.96))) * 2 / (1.96 ** 2 - Zq ** 2), 0, .4); s = (hi + lo) / ((t(Zq) - t(-Zq)) * np.exp(h * Zq ** 2 / 2)); return m, s, g, h
def draw(X, y, how, r):
    out = []
    for j in np.unique(y):
        G = X[y == j]; n = len(G)
        if n < 8: out.append(G[r.integers(0, n, n)]); continue
        m = G.mean(0); V = np.linalg.svd(G - m, full_matrices=False)[2]; S = (G - m) @ V.T; Z = r.standard_normal(S.shape)
        if how == 'round': S = Z * S.std(0)
        else:
            for i in range(S.shape[1]): c, s, g, h = gh(S[:, i]); z = np.clip(Z[:, i], -4, 4); S[:, i] = c + s * (z if abs(g) < 1e-3 else (np.exp(g * z) - 1) / g) * np.exp(h * z * z / 2)
        out.append(S @ V + m)
    return np.concatenate(out)
def number(X, how, M, r, twice=False):
    for k in range(1, TOP):
        more = sorted({k + 1, 2 * k}) if twice else [k + 1]; go = False
        for q in (k, *more):
            if M.get(q) is None: M[q] = fit(X, q)
        y = M[k].predict(X); G = []
        for _ in range(ROUNDS): D = draw(X, y, how, r); base = fit(D, k).score(D); G.append([fit(D, q).score(D) - base for q in more])
        G = np.array(G); gain = np.array([M[q].score(X) - M[k].score(X) for q in more])
        if (gain <= G.mean(0) + 2 * G.std(0)).all(): return k
    return TOP
if __name__ == '__main__':
    import ex16, ex14; W = ex14.O.W; a, b, m, to = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; t0 = time.time(); R = []; first = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    for u, (i, f) in enumerate([(i, f) for i in range(first, first + m) for f in KINDS]):
        if u % b != a: continue
        X, y = W.make(f, np.random.default_rng([8902 if f in KINDS[:5] else 8901, i, W.FAMILIES.index(f)])); X = (X - X.mean(0)) / (X.std(0) + 1e-12); s = np.random.default_rng(1).permutation(len(X))[:N]; X, y = X[s], y[s]
        if X.shape[1] > DIM: V = np.linalg.svd(X - X.mean(0), full_matrices=False)[2][:DIM]; X = (X - X.mean(0)) @ V.T
        M = {}; r = np.random.default_rng(0); v = [number(X, h, M, r, first > 0) for h in ('round', 'skew')]
        for k in range(1, 21): M.setdefault(k, None); M[k] = M[k] or fit(X, k)
        bic = 1 + int(np.argmin([M[k].bic(X) for k in range(1, 21)])); true = len(set(y[y > 0])); score = lambda k: AR(y[y > 0], M[k].predict(X)[y > 0]); R.append([KINDS.index(f), i, true, *v, bic, *map(score, (*v, bic)), max(score(k) for k in range(1, 21))])
    np.save(f'{to}/l65-{a}.npy', np.array(R, float)); print(len(R), 'sets', f'{time.time() - t0:.0f} s')
