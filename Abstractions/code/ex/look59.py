"""Card C36, 6g: take the answer with the highest expected agreement, not the highest score.   look59.py <design seed> <scale> <processors>   (scale 1 = 30 sets of each of 15 kinds)
The judge's scores become weights over all answers of a set (how likely is each one the right one?); the answer with the highest weighted mean agreement to all answers is taken. Wade & Ghahramani (arXiv 1505.03339); minimum Bayes risk.
Weights: trees = share of the forest's trees that put this answer first (no setting to choose); T = exp(score / T), every kind of method sharing one vote. Agreement: ar = adjusted Rand, vi = minus variation of information (less fond of small extra groups).
The judge: 200 trees, a third of EX15's shapes, the tested family left out; trained twice (two seeds) to see how much of each pick is luck. Explains, claims nothing."""
import glob, json, os, sys, time, numpy as np, answers as Q, answers2 as Q2, worlds, worlds3
from multiprocessing import get_context
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.metrics import adjusted_rand_score as ar
KINDS = [(0, f) for f in worlds.FAMILIES] + [(1, f) for f in worlds3.TABLES]; KINDS = [x for x in KINDS if x[1] in os.environ.get('ONLY', x[1]).split()]; TREES = int(os.environ.get('TREES', 200)); HEAT = (.02, .05, .1)
def both(L):
    """Adjusted Rand and variation of information (bits) between every two answers, from one table of shared points."""
    n = len(L[0]); L = [np.unique(y, return_inverse=True)[1] for y in L]; at = np.r_[0, np.cumsum([y.max() + 1 for y in L])]; Z = np.zeros((n, at[-1]), np.float32)
    for y, a in zip(L, at): Z[np.arange(n), a + y] = 1
    N = (Z.T @ Z).astype(float); add = lambda M: np.add.reduceat(np.add.reduceat(M, at[:-1], 0), at[:-1], 1); S = (add(N * N) - n) / 2; own = np.diag(S); e = own[:, None] * own[None] / (n * (n - 1) / 2); top = (own[:, None] + own[None]) / 2
    with np.errstate(all='ignore'): A = np.where(top - e > 1e-9, (S - e) / (top - e), 1.)
    H = np.log2(n) - add(N * np.log2(np.maximum(N, 1))) / n; h = np.diag(H); return A, 2 * H - h[:, None] - h[None]                                                           # H = joint entropy
def one(a):
    w, f, i, seed = a; W = worlds3 if w else worlds; X, y = W.make(f, np.random.default_rng([seed, i, 60 + worlds3.TABLES.index(f) if w else W.FAMILIES.index(f)])); t = y > 0
    if len(X) > 2500: return None
    X = Q.scaled(X); P, *G = Q2.propose(X); N, F = Q2.measure(X, P, *G); s = np.sort(np.random.default_rng(0).choice(len(X), min(len(X), 900), replace=False)); A, V = both([P[a][s] for a in N])
    return dict(kind=f, i=i, F=F, v=np.array([ar(y[t], P[a][t]) for a in N]), A=A.astype(np.float32), V=V.astype(np.float32), fam=[a.split()[0] for a in N], k=[int(P[a].max()) + 1 for a in N], true=len(set(y[t])))
def picks(J, x):
    each = np.array([t.predict(x['F']) for t in J.estimators_]); p = each.mean(0); top = each >= each.max(1, keepdims=True) - 1e-12; W = {'trees': (top / top.sum(1, keepdims=True)).mean(0)}; share = np.array([1 / x['fam'].count(f) for f in x['fam']])
    for T in HEAT: w = np.exp((p - p.max()) / T) * share; W[f'T{T}'] = w / w.sum()
    out = {'top score': int(p.argmax()), 'most trees': int(W['trees'].argmax())}
    for n, w in W.items(): out[n + ' ar'], out[n + ' vi'] = int((x['A'] @ w).argmax()), int((x['V'] @ w).argmin())
    return out
if __name__ == '__main__':
    r = np.random.default_rng(0); L = [r.integers(0, k, 300) for k in (1, 2, 5, 9)]; L += [L[2] // 2, L[3]]; A, V = both(L); I = lambda a, b: -sum(q * np.log2(q) for q in np.unique(np.c_[a, b], axis=0, return_counts=True)[1] / 300)
    assert all(abs(A[i, j] - ar(a, b)) < 1e-9 and abs(V[i, j] - (2 * I(a, b) - I(a, a) - I(b, b))) < 1e-9 for i, a in enumerate(L) for j, b in enumerate(L))      # self-check against the definitions
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); m = max(1, round(30 * scale)); t0 = time.time(); Z = np.load((glob.glob('/kaggle/input/**/ex15-table.npz', recursive=True) or ['results/ex/kaggle-ex15-table.npz'])[0]); Z = {k: Z[k] for k in Z.files}; at = np.r_[0, np.cumsum(Z['rows'])]; S = [s.split('|') for s in Z['sets']]; assert list(Z['columns']) == Q2.COLUMNS
    def judge(f, s): g = np.random.default_rng(1); I = [i for i, q in enumerate(S) if q[0] == 'T' and q[1] in worlds.FAMILIES and q[1] != f and g.random() < 1 / 3]; q = np.concatenate([np.arange(at[i], at[i + 1]) for i in I]); return ExtraTreesRegressor(TREES, min_samples_leaf=5, max_features=.4, n_jobs=procs, random_state=s).fit(Z['F'][q], Z['ar'][q], sample_weight=np.concatenate([np.full(Z['rows'][i], 1 / Z['rows'][i]) for i in I]))
    with get_context('spawn').Pool(max(1, procs)) as pool:
        R = []
        for x in pool.imap(one, [(w, f, i, seed) for w, f in KINDS for i in range(m)]):
            if x: R.append(x)
            if len(R) % 50 == 0: print('measured', len(R), f'at {time.time() - t0:.0f} s', flush=True)
    print('measured', len(R), f'at {time.time() - t0:.0f} s', flush=True); out = []; tab = None
    for w, f in KINDS:
        if w: tab = tab or [judge('none', s) for s in (0, 1)]
        J = tab if w else [judge(f, s) for s in (0, 1)]
        for x in (x for x in R if x['kind'] == f): p = [picks(q, x) for q in J]; K = list(p[0]); out.append(dict(kind=f, i=x['i'], true=x['true'], best=float(x['v'].max()), pick=[[float(x['v'][q[a]]) for a in K] for q in p], k=[[x['k'][q[a]] for a in K] for q in p]))
        z = np.array([o['pick'] for o in out if o['kind'] == f])
        if len(z): print(f'{f:8s} {len(z)} best {np.mean([o["best"] for o in out if o["kind"] == f]):.2f} | ' + ' '.join(f'{a} {b:.2f}' for a, b in zip(K, z.mean((0, 1)))), f'| {time.time() - t0:.0f} s', flush=True)
        json.dump(dict(seed=seed, scale=scale, trees=TREES, rules=K, sets=out, seconds=time.time() - t0), open('look59.json', 'w'))
    z = np.array([o['pick'] for o in out]); g = np.random.default_rng(0); ci = lambda d: '%+.3f (%+.3f to %+.3f)' % (d.mean(), *np.quantile(d[g.integers(0, len(d), (4000, len(d)))].mean(1), [.025, .975])); k = np.array([o['k'] for o in out]); true = np.array([o['true'] for o in out])[:, None, None]
    print('ALL', len(z), f'best {np.mean([o["best"] for o in out]):.3f}'); [print(f'  {a:10s} {z[:, :, i].mean():.3f} | minus top score', ci((z[:, :, i] - z[:, :, 0]).mean(1)), f'| two seeds differ by {np.abs(z[:, 0, i] - z[:, 1, i]).mean():.3f} | too many groups {(k > true)[:, :, i].mean():.2f} too few {(k < true)[:, :, i].mean():.2f}') for i, a in enumerate(K)]
