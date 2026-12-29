"""Heat: how long does a grouping live between splitting and melting? Card C39, section 7.   look71.py <part> <parts>"""
import json, sys, time, numpy as np, ex18m, ex18, look70
X17 = ex18m.X; NEW = ('range', 'last', 'line')
def heat(X, P, names):
    n, d = X.shape; out = np.zeros((len(names), 3)); split = {}
    for i, a in enumerate(names):
        y = P[a]; k = y.max() + 1; c = np.bincount(y, minlength=k); M = np.stack([np.bincount(y, X[:, j], k) for j in range(d)], 1) / c[:, None]; C = np.zeros((k, d, d))
        for g in range(k): R = X[y == g] - M[g]; C[g] = R.T @ R / c[g]
        top = np.maximum(np.linalg.eigvalsh(C)[:, -1], 1e-6); split[a] = np.log(top.max())
        if k == 1: continue
        D = ((M[:, None] - M[None]) ** 2).sum(2) + np.eye(k) * 1e18; near = np.argsort(D, 1)[:, :3 if k > 3 else k - 1]; low, line = [], []
        for g in range(k):
            for h in near[g]:
                p = c[g] / (c[g] + c[h]); v = M[g] - M[h]; both = p * C[g] + (1 - p) * C[h] + p * (1 - p) * np.outer(v, v); low.append(np.linalg.eigvalsh(both)[-1]); u = v / max(np.linalg.norm(v), 1e-12); line.append(np.log(u @ both @ u / max(u @ C[g] @ u, u @ C[h] @ u, 1e-9)))
        out[i, 0] = np.log(max(min(low), 1e-9)) - split[a]; out[i, 2] = min(line)
    for fam in {a.split()[0] for a in names}:      # v(k) inside one method's series: from the next smaller number of groups
        S = sorted((P[a].max() + 1, i, a) for i, a in enumerate(names) if a.split()[0] == fam and P[a].max() > 0); before = (1, split.get('one', np.log(np.linalg.eigvalsh(np.cov(X.T, bias=True).reshape(d, d))[-1])))
        for k, i, a in S:
            if k > before[0]: value = (before[1] - split[a]) / np.log(k / before[0]); before = (k, split[a])
            out[i, 1] = value
    return out
def check():
    g = np.random.default_rng(0); Z = np.r_[g.normal(size=(400, 2)), g.normal(size=(400, 2)) + [12, 0]]; y = np.repeat([0, 1], 400); z = y + (Z[:, 0] > 12) * (y == 1); o = heat(Z, {'one': 0 * y, 'a 2': y, 'a 3': z}, ['one', 'a 2', 'a 3']); print('true two groups', o[1].round(2), '| one cut in half', o[2].round(2)); assert (o[1] > o[2]).all()
if __name__ == '__main__':
    check(); p, q = int(sys.argv[1]), int(sys.argv[2]); t0 = time.time(); COL = list(X17.Q2.COLUMNS); c = [COL.index(h) for h in ('k', 'sil', 'dip_min', 'bicf', 'agree', 'agree_top', 'agree_fam', 'agree_near')]; S = {}; out = []
    for t in ('ex15', 'ex16'):
        Z = np.load(f'results/ex/kaggle-{t}-table.npz'); at = np.r_[0, np.cumsum(Z['rows'])]; F, v, a = Z['F'], Z['ar'], Z['names']
        for i, s in enumerate(Z['sets']):
            pt, f, no, n, d, k = s.split('|')
            if pt == 'T' and f in ex18m.KNOWN and int(n) <= 2000 and int(no) < 60 and (int(d) >= 4 or f not in ('gauss', 'highdim', 'tails', 'warp', *ex18.TAB)): j = slice(at[i], at[i + 1]); S.setdefault(f, []).append((int(no), json.loads(k)[0], F[j].astype(float), v[j].astype(float), a[j].tolist()))
    jobs = [(f, *r) for f in S for r in sorted(S[f], key=lambda r: r[0])[:14 if f in ex18.TAB else 6]][p::q]; print(len(jobs), 'sets', flush=True)
    for f, i, k, F, y, names in jobs:
        D = X17.O.Q.scaled(X17.data('T', f, i)); A = X17.Q2.propose(D)[0]; A = {h: A[g] for g, v in X17.Q2.TWINS.items() for h in v}; ok = [j for j, h in enumerate(names) if h in A and h != 'one']; N = heat(D, {h: A[h] for h in names if h in A}, [h for h in names if h in A]); at = [h for h in names if h in A]; N = N[[at.index(names[j]) for j in ok]]
        if np.ptp(y[ok]) > .02: out.append(dict(name=f, i=i, k=k, rho=look70.rho(N, y[ok]).tolist(), hard=look70.partial(N, y[ok], F[ok][:, c]).tolist(), sil=float(look70.rho(F[ok][:, [c[1]]], y[ok])[0]), pick=[float(y[ok][np.argmax(N[:, j])]) for j in range(3)] + [float(y[ok][np.argmax(F[ok][:, c[1]])]), float(y.max())]))
    json.dump(out, open(f'results/ex/look71-{p}.json', 'w')); print('done', len(out), f'{time.time() - t0:.0f} s')
