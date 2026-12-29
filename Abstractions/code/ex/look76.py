"""The guide: how good is every group of a tree, then the best cut by recursion. Card C41.   look76.py measure <part> <parts> [sets per kind]  |  look76.py judge <parts>"""
import glob, json, pickle, sys, time, numpy as np, ex18, ex18m, look72, look73, look75
from answers import fill
from dip import dip
from scipy.cluster.hierarchy import linkage
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.metrics import adjusted_rand_score as AR
X17 = ex18m.X; KINDS = (*ex18.SHAPES, *ex18.TAB); ent = look73.ent
SPLIT = ('cut', 'links', 'closure', 'predict', 'stay', 'magnet', 'clouds', 'dip', 'thin', 'apart', 'balance'); OWN = ('ward', 'share', 'size', 'columns', 'points', 'life', 'depth', 'leaving', 'leaf', 'beside')
def merges(X, A):
    """Two trees as rows (left, right, height), nodes numbered as in scipy."""
    n = len(X); L = []; out = []; look75.ladder(A, log=L); now = np.arange(n); rows = []
    for i, j, T in L: rows.append((now[i], now[j], T)); now[i] = n + len(rows) - 1; now[j] = -1
    left = now[now >= 0]
    if len(left) > 1:      # pieces without links: joined last, nearest centres first
        M = [[i] for i in range(n)]
        for a, b, _ in rows: M.append(M[a] + M[b])
        Z = linkage(np.array([X[M[r]].mean(0) for r in left]), 'average'); ids = list(left)
        for a, b, _, _ in Z: rows.append((ids[int(a)], ids[int(b)], 2000.)); ids.append(n + len(rows) - 1)
    return np.array(rows, float), linkage(X, 'ward')[:, :3]
def condense(Z, n, m):
    """Groups of at least m points: dict(members, parent, kids, height when made). Smaller pieces fall away from their group."""
    M = [np.array([i]) for i in range(n)]
    for a, b, _ in Z: M.append(np.r_[M[int(a)], M[int(b)]])
    G = []; stack = [(len(M) - 1, -1)]
    while stack:
        v, up = stack.pop(); top = v; g = len(G); G.append(dict(S=M[top], up=up, kids=(), h=Z[top - n, 2] if top >= n else 0., split=0.)); up >= 0 and G[up].update(kids=(*G[up]['kids'], g))
        while v >= n:
            a, b = int(Z[v - n, 0]), int(Z[v - n, 1]); la, lb = len(M[a]), len(M[b])
            if min(la, lb) >= m: G[g]['split'] = Z[v - n, 2]; stack += [(a, g), (b, g)]; break
            if max(la, lb) < m: break
            v = a if la > lb else b
    return G
def cloud(E): k = E.shape[1]; S = np.cov(E.T, bias=True).reshape(k, k) + 1e-3 * np.eye(k); return -.5 * len(E) * (np.linalg.slogdet(S)[1] + k)
def split(a, b, X, E, W, deg, s, mag, n):
    ia, ib = np.zeros(n), np.zeros(n); ia[a] = 1; ib[b] = 1; on = ia + ib; S = np.r_[a, b]; to_a, to_b = W @ ia, W @ ib; cut = to_b[a].sum(); inside = np.maximum(to_a + to_b, 1e-12); va, vb = inside[a].sum(), inside[b].sum(); vol = va + vb; x = ia.copy()
    for _ in range(8): x = on * (W @ x) / inside
    pi = on * inside / vol; q = np.c_[x, on - x][S]; p = pi[S]; z = np.array([va, vb]) / vol; T = np.stack([(p[:len(a), None] * q[:len(a)]).sum(0) / max(z[0], 1e-12), (p[len(a):, None] * q[len(a):]).sum(0) / max(z[1], 1e-12)]); low = z @ ent(T); gap = low - p @ ent(q); info = ent(z) - low
    i, j, C = mag; k = ia[i] * ib[j] + ib[i] * ia[j] > 0; c = X[a].mean(0) - X[b].mean(0); t = X[S] @ c; ta, tb = t[:len(a)], t[len(a):]; edge = np.r_[a[to_b[a] > 0], b[to_a[b] > 0]]; d = E.shape[1]
    return [cut / max(min(va, vb), 1e-12), 1 - 2 * cut / vol - (z ** 2).sum(), -gap, info - gap, min(T[0, 0], T[1, 1]), C[k].mean() if k.any() else 0., (cloud(E[a]) + cloud(E[b]) - cloud(E[S]) + len(S) * -ent(z) - .5 * (d + d * (d + 1) / 2 + 1) * np.log(len(S))) / len(S), dip(t) * np.sqrt(len(S)), np.log(np.median(s[edge]) / np.median(s[S])) if len(edge) else 3., abs(ta.mean() - tb.mean()) / max(np.sqrt((ta.var() + tb.var()) / 2), 1e-9), min(len(a), len(b)) / len(S)]
def table(G, X, E, W, deg, s, mag, ward):
    n, d = X.shape; B = [split(G[g['kids'][0]]['S'], G[g['kids'][1]]['S'], X, E, W, deg, s, mag, n) if g['kids'] else [-9.] * len(SPLIT) for g in G]; F = []; depth = []
    for g in G:
        S = g['S']; i = np.zeros(n); i[S] = 1; u = g['up']; depth.append(0 if u < 0 else depth[u] + 1); F.append([ward, len(S) / n, np.log(len(S)), d, np.log(n), np.log(max(G[u]['split'], 1e-9) / max(g['split'] or g['h'], 1e-9)) if u >= 0 else 9., depth[-1], 1 - (W @ i)[S].sum() / max(deg[S].sum(), 1e-12), not g['kids'], len(S) / len(G[u]['S']) if u >= 0 else 1.])
    return np.array([[*f, *b, *(B[g['up']] if g['up'] >= 0 else [-9.] * len(SPLIT))] for f, b, g in zip(F, B, G)], np.float32)
def overlap(G, y): c = np.bincount(y); return np.array([(lambda k: (k / (len(g['S']) + c - k)).max())(np.bincount(y[g['S']], minlength=len(c))) for g in G])
def best(G, q, X):
    """value = larger of size x quality and the sum of the halves."""
    n = len(X); V = np.zeros(len(G)); keep = np.zeros(len(G), bool)
    for v in range(len(G) - 1, -1, -1): own = len(G[v]['S']) * q[v]; kids = sum(V[k] for k in G[v]['kids']); keep[v] = own >= kids; V[v] = max(own, kids)
    y = np.full(n, -1); stack = [0]; c = 0
    while stack:
        v = stack.pop()
        if keep[v]: y[G[v]['S']] = c; c += 1
        else: stack += G[v]['kids']
    return fill(X, y), V[0] / n
def truth(f, i): r = np.random.default_rng([X17.TABLES if f in ex18.TAB else X17.SHAPES, i, X17.index(f)]); return np.unique((X17.worlds3.make(f, r) if f in ex18.TAB else X17.E.shapes(f, r))[1], return_inverse=True)[1]
def measure(f, i):
    X = X17.O.Q.scaled(X17.data('T', f, i)); n = len(X); y = truth(f, i); lil = look75.graph(X); W = lil.tocsr(); deg = np.asarray(W.sum(1)).ravel(); d, _ = look73.NearestNeighbors(n_neighbors=11).fit(X).kneighbors(X); s = np.maximum(d[:, -1], 1e-12); a, b, M = look72.magnet(X); mag = a, b, np.mean([g for g, _ in M], 0); E = (X - X.mean(0)) @ np.linalg.svd(X - X.mean(0), full_matrices=False)[2][:8].T; out = dict(name=f, i=i, n=n, X=X.astype(np.float32), y=y, G=[], F=[], q=[])
    for w, Z in enumerate(merges(X, lil)): G = condense(Z, n, max(5, int(np.ceil(.01 * n)))); out['G'].append(G); out['F'].append(table(G, X, E, W, deg, s, mag, w)); out['q'].append(overlap(G, y))
    out['stable'] = look75.answers(look75.ladder(lil))[1]; return out
def check():
    G = [dict(S=np.arange(10), kids=(1, 2)), dict(S=np.arange(5), kids=()), dict(S=np.arange(5, 10), kids=())]; X = np.arange(10.)[:, None]; assert best(G, np.array([.5, 1, 1]), X)[0].max() == 1 and best(G, np.array([.9, .8, .8]), X)[0].max() == 0
if __name__ == '__main__':
    check(); t0 = time.time()
    if sys.argv[1] == 'measure':
        p, q = int(sys.argv[2]), int(sys.argv[3]); m = int(sys.argv[4]) if len(sys.argv) > 4 else 12; J = []
        for f in KINDS:
            n = {}
            for s in np.load(f"results/ex/kaggle-{'ex16' if f in ex18.TAB else 'ex15'}-table.npz")['sets']:
                a = s.split('|')
                if a[0] == 'T' and a[1] == f and int(a[2]) < 60: n[int(a[2])] = int(a[3])
            J += [(f, i) for i in sorted(n) if n[i] <= 1500][:m]
        R = [measure(*j) for j in J[p::q]]; pickle.dump(R, open(f'results/ex/look76-measure-{p}.pkl', 'wb')); print('done', len(R), 'groups', sum(len(f) for r in R for f in r['F']), f'{time.time() - t0:.0f} s')
    else:
        R = [r for p in range(int(sys.argv[2])) for r in pickle.load(open(f'results/ex/look76-measure-{p}.pkl', 'rb'))]; O = {(r['name'], r['i']): r for h in (0, 1) for r in json.load(open(f'results/ex18/kaggle-ex18-{h}.json'))['records']}; out = []; imp = []
        for away in ex18.PAIRS + tuple((f,) for f in ex18.TAB):
            L = [r for r in R if r['name'] not in away]; w = np.concatenate([(lambda s: s / s.sum())(np.array([len(g['S']) for g in G], float)) for r in L for G in r['G']]); m = ExtraTreesRegressor(200, min_samples_leaf=5, max_features=.4, n_jobs=2, random_state=0).fit(np.concatenate([f for r in L for f in r['F']]), np.concatenate([q for r in L for q in r['q']]), sample_weight=w); imp.append(m.feature_importances_)
            for r in [r for r in R if r['name'] in away]:
                Q = [m.predict(f) for f in r['F']]; C = [best(G, q, r['X']) for G, q in zip(r['G'], Q)]; T = [best(G, q, r['X']) for G, q in zip(r['G'], r['q'])]; o = O[r['name'], r['i']]; a = [AR(r['y'], c[0]) for c in C]; j = int(C[1][1] > C[0][1]); out.append(dict(name=r['name'], i=r['i'], k=o['k'], guide=a[j], groups=int(C[j][0].max()) + 1, tree=j, ladder=a[0], ward=a[1], value=C[j][1], right=float(np.corrcoef(np.concatenate(Q), np.concatenate(r['q']))[0, 1]), top=max(AR(r['y'], t[0]) for t in T), top_ladder=AR(r['y'], T[0][0]), top_ward=AR(r['y'], T[1][0]), stable=AR(r['y'], r['stable']), hdb=o['hdb'], best=o['best'], **{h + e: o[h + e] for h in ('A', 'C', 'D') for e in ('', '_groups')}))
        json.dump(dict(records=out, important=np.mean(imp, 0).round(4).tolist(), columns=[*OWN, *SPLIT, *('made by: ' + h for h in SPLIT)]), open('results/ex/look76.json', 'w')); print('judged', len(out), f'{time.time() - t0:.0f} s')
