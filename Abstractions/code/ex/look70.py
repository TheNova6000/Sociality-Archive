"""The owner's idea: which columns separate the groups, and do the answers agree on them? Card C39.   look70.py <part> <parts>"""
import json, sys, time, numpy as np, ex18m, ex18
from scipy.stats import rankdata
X17 = ex18m.X; NEW = ('agree', 'share', 'rank', 'across', 'few', 'weak')
cos = lambda a, b: float(a @ b / max(np.linalg.norm(a) * np.linalg.norm(b), 1e-12))
def profile(X, y):
    k = y.max() + 1; n, d = X.shape; c = np.bincount(y, minlength=k); M = np.stack([np.bincount(y, X[:, j], k) for j in range(d)], 1) / c[:, None]; W = ((X - M[y]) ** 2).sum(0); T = ((X - X.mean(0)) ** 2).sum(0)
    return M, c, W, np.clip(1 - W / max(n - k, 1) / (T / (n - 1)), 0, 1)
def measures(X, P, names):
    X = X - X.mean(0); n, d = X.shape; V = np.linalg.svd(X, full_matrices=False)[2]; fam = np.array([a.split()[0] for a in names]); Q = {a: profile(X, P[a]) for a in names if a != 'one'}; mean = {h: np.mean([Q[a][3] for a in Q if a.split()[0] == h], 0) for h in set(fam) - {'one'}}; out = np.full((len(names), 6), np.nan)
    for i, a in enumerate(names):
        if a == 'one': continue
        M, c, W, e = Q[a]; k = len(c); B = np.sqrt(c)[:, None] * M; r = min(k - 1, d); others = np.mean([v for h, v in mean.items() if h != fam[i]], 0); S = (X - M[P[a]]).T @ (X - M[P[a]]) / max(n - k, 1) + 1e-3 * np.eye(d); L = np.linalg.cholesky(np.linalg.inv(S)); s = np.linalg.svd(B @ L, compute_uv=False); Z = M @ L; D = ((Z[:, None] - Z[None]) ** 2).sum(2) if k <= 80 else None
        G = c[:, None] * M ** 2 / (1 - c / n)[:, None] / (W / max(n - k, 1)); G = np.sqrt(G / G.sum(1, keepdims=True)); A = G @ G.T; w = e / max(e.sum(), 1e-12)
        out[i] = cos(e, others), ((B @ V[:r].T) ** 2).sum() / (B ** 2).sum(), (s > np.sqrt(d) + np.sqrt(k - 1)).sum() / r, (A.sum() - k) / (k * k - k), np.exp(-(w[w > 0] * np.log(w[w > 0])).sum()) / d, np.log(np.sqrt(D[~np.eye(k, dtype=bool)].min())) if D is not None else 0
    return out
def rho(F, y): R = np.apply_along_axis(rankdata, 0, F); R = R - R.mean(0); q = rankdata(y); q = q - q.mean(); return R.T @ q / np.maximum(np.linalg.norm(R, axis=0) * np.linalg.norm(q), 1e-12)
def partial(F, y, C):
    C = np.c_[np.ones(len(y)), np.apply_along_axis(rankdata, 0, C)]; R = np.apply_along_axis(rankdata, 0, F); q = rankdata(y); f = lambda v: v - C @ np.linalg.lstsq(C, v, rcond=None)[0]; R, q = f(R), f(q); return R.T @ q / np.maximum(np.linalg.norm(R, axis=0) * np.linalg.norm(q), 1e-9)
if __name__ == '__main__':
    p, q = int(sys.argv[1]), int(sys.argv[2]); t0 = time.time(); COL = list(X17.Q2.COLUMNS); c = [COL.index(h) for h in ('k', 'sil', 'dip_min', 'bicf')]; more = c + [COL.index(h) for h in ('agree', 'agree_top', 'agree_fam', 'agree_near')]; S = {}; out = []
    for t in ('ex15', 'ex16'):
        Z = np.load(f'results/ex/kaggle-{t}-table.npz'); at = np.r_[0, np.cumsum(Z['rows'])]; F, v, a = Z['F'], Z['ar'], Z['names']
        for i, s in enumerate(Z['sets']):
            pt, f, no, n, d, k = s.split('|')
            if pt == 'T' and f in ex18m.KNOWN and int(d) >= 4 and int(n) <= 2000 and int(no) < 60: j = slice(at[i], at[i + 1]); S.setdefault(f, []).append((int(no), json.loads(k)[0], F[j].astype(float), v[j].astype(float), a[j].tolist()))
    jobs = [(f, *r) for f in S for r in sorted(S[f], key=lambda r: r[0])[:14 if f in ex18.TAB else 6]][p::q]; print({f: len(r) for f, r in S.items()}, len(jobs), 'sets', flush=True)
    for f, i, k, F, y, names in jobs:
        D = X17.O.Q.scaled(X17.data('T', f, i)); A = X17.Q2.propose(D)[0]; A = {h: A[g] for g, v in X17.Q2.TWINS.items() for h in v}; ok = [j for j, h in enumerate(names) if h in A and h != 'one']; N = measures(D, A, names)[ok]
        if np.ptp(y[ok]) > .02: out.append(dict(name=f, i=i, k=k, n=len(D), d=D.shape[1], rho=rho(np.c_[N, F[ok][:, c]], y[ok]).tolist(), part=partial(N, y[ok], F[ok][:, c]).tolist(), hard=partial(N, y[ok], F[ok][:, more]).tolist(), old=rho(F[ok][:, more[4:]], y[ok]).tolist(), pick=[float(y[ok][np.argmax(N[:, j])]) for j in range(6)] + [float(y[ok][np.argmax(F[ok][:, c[1]])]), float(y.max())]))
    json.dump(out, open(f'results/ex/look70-{p}.json', 'w')); print('done', len(out), f'{time.time() - t0:.0f} s')
