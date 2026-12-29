"""Closure on the judge's own answers. Card C39, section 17.   look74.py <part> <parts>"""
import json, sys, time, numpy as np, ex18m, ex18, look70, look72, look73
X17 = ex18m.X; NEW = ('closure', 'predict', 'closed share')
def measures(G, P, names):
    A, W = G; deg = np.asarray(A.sum(1)).ravel(); pi = deg / deg.sum(); out = np.zeros((len(names), 3)); ent = look73.ent
    for r, a in enumerate(names):
        y = P[a]; k = y.max() + 1
        if k < 2: continue
        H = np.eye(k)[y]; Q = H
        for _ in range(8): Q = W @ Q
        z = np.maximum(np.bincount(y, pi, k), 1e-300); low = z @ ent((H.T * pi) @ Q / z[:, None]); gap = low - pi @ ent(Q); info = ent(pi @ Q) - low; out[r] = -gap, info - gap, 1 - gap / max(info, 1e-6)
    return np.clip(out, -20, 20)
if __name__ == '__main__':
    p, q = int(sys.argv[1]), int(sys.argv[2]); t0 = time.time(); COL = list(X17.Q2.COLUMNS); c = [COL.index(h) for h in ('k', 'sil', 'dip_min', 'bicf', 'agree', 'agree_top', 'agree_fam', 'agree_near')]; S = {}; out = []; mt = 0
    for t in ('ex15', 'ex16'):
        Z = np.load(f'results/ex/kaggle-{t}-table.npz'); at = np.r_[0, np.cumsum(Z['rows'])]; F, v, a = Z['F'], Z['ar'], Z['names']
        for i, s in enumerate(Z['sets']):
            pt, f, no, n, d, k = s.split('|')
            if pt == 'T' and f in ex18m.KNOWN and int(n) <= 2000 and int(no) < 60 and (int(d) >= 4 or f not in ('gauss', 'highdim', 'tails', 'warp', *ex18.TAB)): j = slice(at[i], at[i + 1]); S.setdefault(f, []).append((int(no), json.loads(k)[0], F[j].astype(float), v[j].astype(float), a[j].tolist()))
    jobs = [(f, *r) for f in S for r in sorted(S[f], key=lambda r: r[0])[:14 if f in ex18.TAB else 6]][p::q]; print(len(jobs), 'sets', flush=True)
    for f, i, k, F, y, names in jobs:
        D = X17.O.Q.scaled(X17.data('T', f, i)); A = X17.Q2.propose(D)[0]; A = {h: A[g] for g, v in X17.Q2.TWINS.items() for h in v}; ok = [j for j, h in enumerate(names) if h in A and h != 'one']
        if np.ptp(y[ok]) <= .02: continue
        t1 = time.time(); na = [names[j] for j in ok]; N = measures(look73.walk(D), A, na); mt += time.time() - t1
        C = F[ok][:, c]; L = look72.measures(look72.magnet(D), A, na)[:, 1:2]; big = np.exp(C[:, 0]) + .5 > max(np.atleast_1d(k)); many = look70.partial(N[big], y[ok][big], C[big][:, :2]).tolist() if big.sum() > 20 and np.ptp(y[ok][big]) > .02 else None; out.append(dict(name=f, i=i, k=k, many=many, hard2=look70.partial(N, y[ok], np.c_[C, L]).tolist(), rho=look70.rho(N, y[ok]).tolist(), hard=look70.partial(N, y[ok], F[ok][:, c]).tolist(), sil=float(look70.rho(F[ok][:, [c[1]]], y[ok])[0]), near=float(look70.rho(F[ok][:, [c[6]]], y[ok])[0]), pick=[float(y[ok][np.argmax(N[:, j])]) for j in range(3)] + [float(y[ok][np.argmax(F[ok][:, c[1]])]), float(y.max())]))
    json.dump(out, open(f'results/ex/look74-{p}.json', 'w')); print('done', len(out), f'{time.time() - t0:.0f} s, walks {mt:.0f} s')
