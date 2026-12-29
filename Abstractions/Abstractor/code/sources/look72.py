"""Magnets: does an answer agree with groups that stay aligned when heated? Card C39, section 10.   look72.py <part> <parts>"""
import json, sys, time, numpy as np, ex18m, ex18, look70
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, minimum_spanning_tree
from scipy.spatial.distance import cdist
from sklearn.metrics import adjusted_rand_score as AR
X17 = ex18m.X; NEW = ('match', 'life', 'bond')
def parts(n, i, j): return connected_components(coo_matrix((np.ones(len(i), np.int8), (i, j)), shape=(n, n)), directed=False)[1]
def magnet(X, q=20, K=10, temps=12, settle=20, steps=100, seed=0):
    n = len(X); g = np.random.default_rng(seed); D = cdist(X, X); o = np.argsort(D, 1)[:, 1:K + 1]; N = np.zeros((n, n), bool); N[np.arange(n)[:, None], o] = True; N &= N.T; t = minimum_spanning_tree(D + 1e-9 * (D == 0)).tocoo(); N[t.row, t.col] = True; N |= N.T; np.fill_diagonal(N, False); i, j = np.nonzero(np.triu(N)); d = D[i, j]; a2 = max(d.mean() ** 2, 1e-18); J = np.exp(-d ** 2 / (2 * a2)) / (2 * len(i) / n)
    top = np.exp(-(d ** 2).mean() / (2 * a2)) / (4 * np.log(1 + np.sqrt(q))); out = []
    for T in top * np.geomspace(.15, 1.6, temps):
        p = 1 - np.exp(-J / T); s = np.zeros(n, int); c = np.zeros(len(i))
        for r in range(settle + steps):
            f = (s[i] == s[j]) & (g.random(len(i)) < p); m = parts(n, i[f], j[f]); s = g.integers(0, q, m.max() + 1)[m]
            if r >= settle: c += m[i] == m[j]
        G = ((q - 1) * c / steps + 1) / q; both = np.r_[i, j]; to = np.r_[j, i]; k = np.lexsort((-np.r_[G, G], both)); first = k[np.unique(both[k], return_index=True)[1]]; keep = G > .5; out.append((G, parts(n, np.r_[i[keep], both[first]], np.r_[j[keep], to[first]])))
    return i, j, out
def measures(M, P, names):
    i, j, out = M; R = np.zeros((len(names), 3))
    for r, a in enumerate(names):
        y = P[a]; k = y.max() + 1; v = [AR(y, m) for _, m in out]; u, w = np.minimum(y[i], y[j]), np.maximum(y[i], y[j]); inside = u == w; code = u * k + w; b = []
        for G, _ in out: n_in = np.bincount(u[inside], minlength=k); low = (np.bincount(u[inside], G[inside], k)[n_in > 0] / n_in[n_in > 0]).min() if inside.any() else 0; c, x = np.unique(code[~inside], return_inverse=True); b.append(low - ((np.bincount(x, G[~inside]) / np.bincount(x)).max() if len(c) else 0))
        R[r] = max(v), np.mean(v), max(b)
    return R
def check():
    g = np.random.default_rng(0); a = g.uniform(0, 2 * np.pi, 600); r = np.repeat([1, 3], 300); X = np.c_[r * np.cos(a), r * np.sin(a)] + g.normal(0, .08, (600, 2)); y = np.repeat([0, 1], 300); h = (X[:, 0] > 0).astype(int); R = measures(magnet(X), {'true': y, 'half': h}, ['true', 'half']); print('two rings, true', R[0].round(2), '| cut in half', R[1].round(2), flush=True); assert (R[0] > R[1]).all()
if __name__ == '__main__':
    check(); p, q = int(sys.argv[1]), int(sys.argv[2]); t0 = time.time(); COL = list(X17.Q2.COLUMNS); c = [COL.index(h) for h in ('k', 'sil', 'dip_min', 'bicf', 'agree', 'agree_top', 'agree_fam', 'agree_near')]; S = {}; out = []; mt = 0
    for t in ('ex15', 'ex16'):
        Z = np.load(f'results/ex/kaggle-{t}-table.npz'); at = np.r_[0, np.cumsum(Z['rows'])]; F, v, a = Z['F'], Z['ar'], Z['names']
        for i, s in enumerate(Z['sets']):
            pt, f, no, n, d, k = s.split('|')
            if pt == 'T' and f in ex18m.KNOWN and int(n) <= 2000 and int(no) < 60 and (int(d) >= 4 or f not in ('gauss', 'highdim', 'tails', 'warp', *ex18.TAB)): j = slice(at[i], at[i + 1]); S.setdefault(f, []).append((int(no), json.loads(k)[0], F[j].astype(float), v[j].astype(float), a[j].tolist()))
    jobs = [(f, *r) for f in S for r in sorted(S[f], key=lambda r: r[0])[:14 if f in ex18.TAB else 6]][p::q]; print(len(jobs), 'sets', flush=True)
    for f, i, k, F, y, names in jobs:
        D = X17.O.Q.scaled(X17.data('T', f, i)); A = X17.Q2.propose(D)[0]; A = {h: A[g] for g, v in X17.Q2.TWINS.items() for h in v}; ok = [j for j, h in enumerate(names) if h in A and h != 'one']
        if np.ptp(y[ok]) <= .02: continue
        t1 = time.time(); N = measures(magnet(D), A, [names[j] for j in ok]); mt += time.time() - t1
        out.append(dict(name=f, i=i, k=k, rho=look70.rho(N, y[ok]).tolist(), hard=look70.partial(N, y[ok], F[ok][:, c]).tolist(), sil=float(look70.rho(F[ok][:, [c[1]]], y[ok])[0]), near=float(look70.rho(F[ok][:, [c[6]]], y[ok])[0]), pick=[float(y[ok][np.argmax(N[:, j])]) for j in range(3)] + [float(y[ok][np.argmax(F[ok][:, c[1]])]), float(y.max())]))
    json.dump(out, open(f'results/ex/look72-{p}.json', 'w')); print('done', len(out), f'{time.time() - t0:.0f} s, magnets {mt:.0f} s')
