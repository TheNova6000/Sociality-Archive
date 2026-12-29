"""Card C36, 6d: simple picking rules from papers, side by side, on every kind of practice set.   look58.py <design seed> <scale> <processors>   (scale 1 = 20 sets of each of 15 kinds)
vote = DISCOTEC, binary (Ohl & Lindsten, arXiv 2505.04464): over all answers, how often are two points together? Pairs above the mean count as "together"; the answer that differs from this in the fewest pairs wins. even = the same, every kind of method has one vote in total.
wg = Wemmert-Gancarski: distance to the own centre against the nearest other centre (among the best in arXiv 2006.08530 and 2511.05983). agree = mean agreement (AR) with all other answers. repeat = card C36, 6b.
Sums of places: four = sil + path + dunn + vote; agr+sil, agr+path; jud+... = the judge's place plus the rule's place.
Explains, claims nothing: plan and expectations in the card. The judge is small (40 trees, a third of EX15's shapes); the tested family is always left out."""
import glob, json, os, sys, time, numpy as np, answers as Q, answers2 as Q2, choosing, worlds, worlds3
from multiprocessing import get_context
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.metrics import adjusted_rand_score as ar
c = Q2.COLUMNS.index; KINDS = [(0, f) for f in worlds.FAMILIES] + [(1, f) for f in worlds3.TABLES]; KINDS = [x for x in KINDS if x[1] in os.environ.get('ONLY', x[1]).split()]
def vote(P, names, s, even=False):
    L = [P[p][s] for p in names]; fam = [p.split()[0] for p in names]; w = np.array([1 / fam.count(f) if even else 1. for f in fam]); w /= w.sum(); C = np.zeros((len(s), len(s)), np.float32)
    for y, v in zip(L, w): C += np.float32(v) * (y[:, None] == y)
    B = C >= C.mean(); return -np.array([np.mean(B != (y[:, None] == y)) for y in L])
def wg(X, y):
    n = np.bincount(y); M = np.zeros((len(n), X.shape[1])); np.add.at(M, y, X); M /= n[:, None]; D = Q.dist(np.r_[X, M])[:len(X), len(X):].astype(float); i = np.arange(len(X)); own = D[i, y]; D[i, y] = np.inf; r = own / np.maximum(D.min(1), 1e-12); return float((n * np.maximum(0, 1 - np.bincount(y, r) / n)).sum() / len(X))
rk = lambda z: np.argsort(np.argsort(z)) / max(len(z) - 1, 1)
def one(a):
    w, f, i, seed = a; W = worlds3 if w else worlds; X, y = W.make(f, np.random.default_rng([seed, i, 60 + worlds3.TABLES.index(f) if w else W.FAMILIES.index(f)])); t = y > 0
    if len(set(y[t])) < 2 or len(X) > 2500: return None
    X = Q.scaled(X); P, *G = Q2.propose(X); N, F = Q2.measure(X, P, *G); q = np.array([a != 'one' for a in N]); names = [a for a in N if a != 'one']; v = np.array([ar(y[t], P[a][t]) for a in names]); s = np.sort(np.random.default_rng(0).choice(len(X), min(len(X), 900), replace=False)); F = F[q]
    M = {a: F[:, c(a)] for a in ('sil', 'path', 'dunn', 'agree', 'agree_fam', 'cross', 'bicf')}; M['cross'], M['bicf'] = -M['cross'], -M['bicf']; M['wg'] = np.array([wg(X, P[a]) for a in names]); M['vote'] = vote(P, names, s); M['even'] = vote(P, names, s, True); M['repeat'] = choosing.repeat(X, P)[[list(P).index(a) for a in names], 0]
    return dict(kind=f, i=i, F=F, v=v, M=M, k=[int(P[a].max()) + 1 for a in names], true=len(set(y[t])))
if __name__ == '__main__':
    y = np.repeat(range(3), 40); P = {'a 3': y, 'b 3': y, 'c 2': np.minimum(y, 1), 'a 1': y * 0}; assert vote(P, list(P), np.arange(120)).argmax() == 0 and vote(P, list(P), np.arange(120))[0] == 0
    r = np.random.default_rng(0); X = r.normal(size=(120, 2)) + 9 * np.c_[y == 1, y == 2]; assert wg(X, y) > .7 > wg(X, r.permutation(y)) + .5      # self-checks
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); m = max(1, round(20 * scale)); t0 = time.time(); Z = np.load((glob.glob('/kaggle/input/**/ex15-table.npz', recursive=True) or ['results/ex/kaggle-ex15-table.npz'])[0]); Z = {k: Z[k] for k in Z.files}; at = np.r_[0, np.cumsum(Z['rows'])]; S = [s.split('|') for s in Z['sets']]; assert list(Z['columns']) == Q2.COLUMNS
    with get_context('spawn').Pool(max(1, procs)) as pool: R = [x for x in pool.imap(one, [(w, f, i, seed) for w, f in KINDS for i in range(m)]) if x]
    print('measured', len(R), f'at {time.time() - t0:.0f} s', flush=True); out = []
    def judge(f):
        g = np.random.default_rng(1); I = [i for i, s in enumerate(S) if s[0] == 'T' and s[1] != f and g.random() < 1 / 3]; q = np.concatenate([np.arange(at[i], at[i + 1]) for i in I]); return ExtraTreesRegressor(int(os.environ.get('TREES', 40)), min_samples_leaf=5, max_features=.4, n_jobs=procs, random_state=0).fit(Z['F'][q], Z['ar'][q], sample_weight=np.concatenate([np.full(Z['rows'][i], 1 / Z['rows'][i]) for i in I]))
    tab = None
    for w, f in KINDS:
        if w: tab = tab or judge('none')
        J = tab if w else judge(f)
        for x in (x for x in R if x['kind'] == f):
            M, v = x['M'], x['v']; a = {n: rk(z) for n, z in M.items()}; M['four'] = a['sil'] + a['path'] + a['dunn'] + a['vote']; M['agr+sil'] = a['agree'] + a['sil']; M['agr+path'] = a['agree'] + a['path']; M['judge'] = J.predict(x['F']); j = rk(M['judge'])
            for n in ('agree', 'vote', 'wg', 'repeat'): M['jud+' + n] = j + a[n]
            K = list(M); out.append(dict(kind=f, i=x['i'], true=x['true'], best=float(v.max()), pick=[float(v[z.argmax()]) for z in M.values()], k=[x['k'][int(z.argmax())] for z in M.values()], order=[float(np.corrcoef(rk(z), rk(v))[0, 1]) if np.ptp(z) > 0 else 0. for z in M.values()]))
        z = np.array([o['pick'] for o in out if o['kind'] == f])
        if len(z): print(f'{f:8s} {len(z)} best {np.mean([o["best"] for o in out if o["kind"] == f]):.2f} | ' + ' '.join(f'{a} {b:.2f}' for a, b in zip(K, z.mean(0))), f'| {time.time() - t0:.0f} s', flush=True)
    z = np.array([o['pick'] for o in out]); g = np.random.default_rng(0); ci = lambda d: '%+.3f (%+.3f to %+.3f)' % (d.mean(), *np.quantile(d[g.integers(0, len(d), (4000, len(d)))].mean(1), [.025, .975])); p = lambda a: z[:, K.index(a)]
    print('ALL', len(z), f'best {np.mean([o["best"] for o in out]):.3f}'); [print(f'  {a:10s} pick {p(a).mean():.3f} order {np.mean([o["order"][i] for o in out]):.2f}', '| minus agree', ci(p(a) - p('agree')), '| minus judge', ci(p(a) - p('judge'))) for i, a in enumerate(K)]
    json.dump(dict(seed=seed, scale=scale, rules=K, sets=out, seconds=time.time() - t0), open('look58.json', 'w'))
