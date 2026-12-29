"""Card C36, 6b: noise against removing points, on every kind of practice set.   look57.py [sets per kind]   Design seed 7779 (fresh). One measure alone picks; explains, claims nothing."""
import sys, time, numpy as np, answers as Q, answers2 as Q2, choosing, worlds, worlds3
from sklearn.metrics import adjusted_rand_score as ar
def noisy(X, P, size=.1, rounds=4, seed=0):
    g = np.random.default_rng(seed); S = {a: [] for a in P}; sd = X.std(0)
    for _ in range(rounds):
        N = Q2.propose(X + g.uniform(-size, size, X.shape) * sd)[0]; new = {t: N[a] for a, v in Q2.TWINS.items() if a in N for t in v}
        for a, p in P.items():
            if a in new: u, v = Q.tidy(p), Q.tidy(new[a]); S[a].append(Q.rand(u, v, u.max() + 1, v.max() + 1))
    return np.array([np.mean(S[a]) if S[a] else 0. for a in P])
if __name__ == '__main__':
    m = int(sys.argv[1]); R = []
    for W, f in [(worlds, f) for f in worlds.FAMILIES] + [(worlds3, f) for f in worlds3.TABLES]:
        for i in range(m):
            X, y = W.make(f, np.random.default_rng([7779, i, 60 + worlds3.TABLES.index(f) if W is worlds3 else W.FAMILIES.index(f)])); t = y > 0
            if len(set(y[t])) < 2 or len(X) > 2500: continue
            X = Q.scaled(X); P = Q2.propose(X)[0]; P = {a: P[c] for c, v in Q2.TWINS.items() for a in v}; q = np.array([a != 'one' for a in P]); v = np.array([ar(y[t], p[t]) for p in P.values()])[q]; t0 = time.time(); a = choosing.repeat(X, P)[q, 0]; t1 = time.time(); b = noisy(X, P)[q]; t2 = time.time(); c = lambda z: np.corrcoef(np.argsort(np.argsort(z)), np.argsort(np.argsort(v)))[0, 1]
            R.append((f, v.max(), v[a.argmax()], v[b.argmax()], v[(a + b).argmax()], c(a), c(b), t1 - t0, t2 - t1))
        z = np.array([r[1:] for r in R if r[0] == f]); print(f'{f:8s} {len(z)}', 'best %.2f | pick: parts %.2f noise %.2f both %.2f | order: %.2f %.2f | s %.1f %.1f' % tuple(z.mean(0)) if len(z) else '', flush=True)
    z = np.array([r[1:] for r in R]); g = np.random.default_rng(0); d = z[:, 2] - z[:, 1]; print('ALL', len(z), 'best %.3f | pick: parts %.3f noise %.3f both %.3f | order: %.2f %.2f | s %.1f %.1f' % tuple(z.mean(0)), '| noise minus parts %.3f (%.3f to %.3f)' % (d.mean(), *np.quantile(d[g.integers(0, len(d), (4000, len(d)))].mean(1), [.025, .975])))
