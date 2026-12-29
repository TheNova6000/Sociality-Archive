"""Two more measures of an answer, for the judge (card C36, 6b). They see no labels.   Self-check and first look: choosing.py [sets per kind]
repeat: all methods run again on random parts of the data; an answer's mark is its mean agreement (AR) with the same method and number on each part. After CARVE (arXiv 2606.00327: two parts of .618, 100 rounds, compared where they overlap); ours compares each part with the whole, few rounds, at most 1,000 points.
fsil: silhouette after each column is multiplied by 1 / its squared spread inside the groups (FIR, arXiv 2503.00379). Once: done a second time on its own result, the weights cancel exactly."""
import numpy as np
import answers as Q, answers2 as Q2
from judges import dist

def repeat(X, P, rounds=4, share=.618, top=1000, seed=0):
    n = len(X); r = np.random.default_rng(seed); S = {a: [] for a in P}
    for _ in range(rounds):
        s = np.sort(r.choice(n, min(int(share * n), top), replace=False)); N = Q2.propose(X[s])[0]; new = {t: N[a] for a, v in Q2.TWINS.items() for t in v}
        for a, p in P.items():
            if a in new: u, v = Q.tidy(p[s]), Q.tidy(new[a]); S[a].append(Q.rand(u, v, u.max() + 1, v.max() + 1))
    return np.array([[np.mean(S[a]), np.min(S[a])] if S[a] else [0., 0.] for a in P])      # the number was too large for the part: not repeatable

def fsil(X, P, seed=0, top=900):
    s = np.sort(np.random.default_rng(seed).choice(len(X), min(len(X), top), replace=False)); out = []; low = 1e-3 * X.var(0) * len(X) + 1e-12
    for p in P.values():
        if p.max() == 0: out.append(0.); continue
        c = np.bincount(p); M = np.zeros((len(c), X.shape[1])); np.add.at(M, p, X); M /= c[:, None]; D = np.maximum(((X - M[p]) ** 2).sum(0), low); Z = X * (D.min() / D)
        out.append(Q2.silhouette(dist(Z[s]).astype(float), p[s]))
    return np.array(out)

if __name__ == '__main__':
    import sys, time, worlds, worlds3
    from sklearn.metrics import adjusted_rand_score as ar
    r = np.random.default_rng(0); y = np.repeat(range(3), 150); X = Q.scaled(np.c_[r.normal(size=(450, 2)) + 6 * np.c_[y == 1, y == 2], r.normal(size=(450, 20))]); P = {'true': y, 'mixed': r.permutation(y)}; f = fsil(X, P); g = Q2.silhouette(dist(X).astype(float), y); print('20 useless columns: silhouette of the true groups %.2f, after weighting %.2f, of random groups %.2f' % (g, f[0], f[1])); assert f[0] > .3 > f[1]
    m = int(sys.argv[1]) if len(sys.argv) > 1 else 0; R = []
    kinds = [(worlds, f) for f in ('rings', 'curves', 'boxes', 'gauss')] + [(worlds3, f) for f in worlds3.TABLES]
    for W, f in kinds:
        for i in range(m):
            X, y = W.make(f, np.random.default_rng([7777, i, 60 + worlds3.TABLES.index(f) if W is worlds3 else W.FAMILIES.index(f)])); X = Q.scaled(X)
            if len(set(y[y > 0])) < 2: continue
            t0 = time.time(); P, *Z = Q2.propose(X); N, F = Q2.measure(X, P, *Z); t1 = time.time(); a = repeat(X, P); t2 = time.time(); b = fsil(X, P); t3 = time.time(); v = np.array([ar(y[y > 0], P[p][y > 0]) for p in N]); q = np.array([p != 'one' for p in N]); C = Q2.COLUMNS
            pick = lambda z: v[np.flatnonzero(q)[np.argmax(z[q])]]; rk = lambda z: np.argsort(np.argsort(z[q])); co = lambda z: np.corrcoef(rk(z), rk(v))[0, 1] if np.ptp(z[q]) > 0 else 0.
            M = dict(sil=F[:, C.index('sil')], path=F[:, C.index('path')], repeat=a[:, 0], fsil=b, both=a[:, 0] + b); R.append((f, v.max(), t1 - t0, t2 - t1, t3 - t2, *[pick(z) for z in M.values()], *[co(z) for z in M.values()]))
        if m: v = np.array([x[1:] for x in R if x[0] == f]); print(f'{f:8s} {len(v):2d} best {v[:, 0].mean():.2f} | AR of the pick by', ' '.join(f'{h} {z:.2f}' for h, z in zip(M, v[:, 4:9].mean(0))), '| order agrees', ' '.join(f'{z:.2f}' for z in v[:, 9:].mean(0)), '| s: now %.1f, repeat %.1f, fsil %.1f' % tuple(v[:, 1:4].mean(0)), flush=True)
    if m: v = np.array([x[1:] for x in R]); print('ALL', len(v), f'best {v[:, 0].mean():.3f} | pick', ' '.join(f'{h} {z:.3f}' for h, z in zip(M, v[:, 4:9].mean(0))), '| order', ' '.join(f'{z:.2f}' for z in v[:, 9:].mean(0)), '| s: now %.1f, repeat %.1f, fsil %.1f' % tuple(v[:, 1:4].mean(0)))
