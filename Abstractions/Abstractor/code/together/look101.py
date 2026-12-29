"""look101: the suggestion system after HBCL: the judge finishes, then the tools hint. Card C63.   look101.py <0> <scale> <processors>   (Kaggle)
logit P' = logit P + strength x (strongest raise + strongest lowering); lift of a hint = true pairs seen / expected by the judge, learned on the other two sets. Writes look101.json."""
import base64, io, json, lzma, sys, time, numpy as np, look100 as L, tools, zoom as Z, recursive as R
from multiprocessing import get_context
SETS = L.SETS; D = L.D; STRENGTH = (0, .25, .5, .75, 1, 1.5); HINTS = ('ladder', 'magnets', 'phrase', 'combination', 'match', 'window', 'sentence', 'zoom', 'walker', 'descent', 'slow', 'curve'); W = {}
def more(s):
    """hints made from the table of likenesses and from the words, no labels"""
    d = D[s]; a, b = d['i'][d['k']], d['j'][d['k']]; K = np.eye(d['n']); K[d['i'], d['j']] = K[d['j'], d['i']] = d['S']['LEAD']; _, lad, mag = L.graph_clues(s); pi, P = tools._walk(K); Q = np.eye(d['n'])
    for _ in range(4): Q = Q @ (P + np.eye(d['n'])) / 2
    walk = np.sqrt(Q[a, b] * Q[b, a]); g = list(tools.pushpull(K, (.1, .15, .2, .25, .3)).values()); des = np.mean([x[a] == x[b] for x in g], 0); B, idf = W[s]; r = [np.zeros(d['n'], int)]
    for _ in range(4):
        y = r[-1].copy(); m = 0; new = y * 0
        for q in range(y.max() + 1): i = np.flatnonzero(y == q); z = Z.split(B[i], np.exp(-idf), None, kind='old', rule='untested')[0] if len(i) >= 4 else None; new[i] = m + (0 if z is None else z); m += 1 if z is None else z.max() + 1
        if m == y.max() + 1: break
        r.append(new)
    zo = np.mean([x[a] == x[b] for x in r[1:]], 0) if len(r) > 1 else np.zeros(len(a)); days = -np.log(np.maximum(d['t'], 1e-9)) * 2; like = d['S']['LEAD'][d['k']]; return s, dict(ladder=lad, magnets=mag, walker=walk, descent=des, zoom=zo, slow=like / np.maximum(d['t'], 1e-9) * (1 + days) ** -.5, curve=like)
logit = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / np.clip(1 - p, 1e-6, 1)); prob = lambda x: 1 / (1 + np.exp(-x)); err = lambda p, y: float(-np.log(np.clip(np.where(y, p, 1 - p), 1e-9, 1)).sum())
def learn(H, data):
    """data: [(set, out-of-sample chances)] -> per hint (borders, log-lifts)"""
    out = {}; y = np.concatenate([L.hit(s) for s, _ in data]); e = np.concatenate([p * L.hit(s).sum() / max(p.sum(), 1e-9) for s, p in data])
    for h in H[data[0][0]]: v = np.concatenate([H[s][h] for s, _ in data]); q = np.unique(np.quantile(v, (.5, .75, .9, .95, .975, .99))); b = np.searchsorted(q, v, 'left'); n = len(q) + 1; out[h] = q, np.clip(np.log((np.bincount(b, y, n) + 3) / (np.bincount(b, e, n) + 3)), -2, 2)
    return out
def hint(F, H, s, form, names):
    M = np.array([F[h][1][np.searchsorted(F[h][0], H[s][h], 'left')] for h in names]); return M.sum(0) if form == 'SUM' else np.maximum(M.max(0), 0) if form == 'UP' else np.maximum(M.max(0), 0) + np.minimum(M.min(0), 0)
def kind(s, x, p, cut):
    """half the hint of the pair, half the mean hint between the two groups the judge would make"""
    d = D[s]; v = np.zeros(len(d['i'])); v[d['k']] = p; g = L.groups(v, [cut])[float(cut)]; T = np.zeros((d['n'],) * 2); a, b = d['i'][d['k']], d['j'][d['k']]; T[a, b] = T[b, a] = x; G = np.eye(g.max() + 1)[g]; z = G.sum(0); S = G.T @ T @ G / np.maximum(np.outer(z, z) - np.diag(z), 1); return (x + S[g[a], g[b]]) / 2
def full(s, p): v = np.zeros(len(D[s]['i'])); v[D[s]['k']] = p; return v
def system(H, forms, names=HINTS):
    """-> {form: {set: groups, cut, strength, error}}"""
    out = {f: {} for f in forms}; X = {s: L.table(s) for s in SETS}; fit = lambda ss, s: L.rule(np.vstack([X[q] for q in ss]), np.concatenate([L.hit(q) for q in ss])).predict_proba(X[s])[:, 1]
    for s in SETS:
        o = [q for q in SETS if q != s]; p0, p1, p = fit([o[1]], o[0]), fit([o[0]], o[1]), fit(o, s); inner = {o[0]: p0, o[1]: p1}; F0, F1, F = learn(H, [(o[1], p1)]), learn(H, [(o[0], p0)]), learn(H, [(o[0], p0), (o[1], p1)]); trial = lambda form, nm: ({o[0]: hint(F0, H, o[0], form, nm), o[1]: hint(F1, H, o[1], form, nm)}); loss = lambda T, c: sum(err(prob(logit(inner[q]) + c * T[q]), L.hit(q)) for q in o)
        def cut(P):
            g = {q: L.groups(full(q, P[q]), L.CHANCE) for q in o}; return max(g[o[0]], key=lambda c: L.f1(sum(L.count(q, g[q][c]) for q in o)))
        base = cut(inner)
        for f in forms:
            nm = list(names)
            if f == 'CURVE': nm = ['curve']
            form = f if f in ('UP', 'SUM') else 'BOTH'
            if f == 'DROP':
                while len(nm) > 1:
                    now = min(loss(trial(form, nm), c) for c in STRENGTH); r = {h: min(loss(trial(form, [x for x in nm if x != h]), c) for c in STRENGTH) for h in nm}; h = min(r, key=r.get)
                    if r[h] > now: break
                    nm.remove(h)
            T = trial(form, nm); x = hint(F, H, s, form, nm)
            if f == 'KIND': T = {q: kind(q, T[q], inner[q], base) for q in o}; x = kind(s, x, p, base)
            c = 0 if f == 'JUDGE' else min(STRENGTH, key=lambda c: loss(T, c)); P = {q: prob(logit(inner[q]) + c * T[q]) for q in o}; pick = cut(P); e = prob(logit(p) + c * x); g = L.groups(full(s, e), L.CHANCE); out[f][s] = dict(cut=pick, strength=c, hints=nm, error=err(e, L.hit(s)), groups=g[pick].tolist(), best=float(max(L.f1(L.count(s, y)) for y in g.values())), lifts={h: F[h][1].round(2).tolist() for h in names} if f == 'BOTH' else None)
    return out
def shuffled(c):
    H = {}
    for s in SETS:
        d = D[s]; like = d['S']['LEAD'][d['k']]; b = np.searchsorted(np.quantile(like, np.r_[np.linspace(0, .9, 10), .95, .975, .99, .995]), like); g = np.random.default_rng(500 * c + SETS.index(s)); p = np.arange(len(b))
        for x in np.unique(b): q = np.flatnonzero(b == x); p[q] = g.permutation(q)
        H[s] = {h: v if h == 'curve' else v[p] for h, v in HH[s].items()}
    return system(H, ['BOTH'])['BOTH']
HH = {}
if __name__ == '__main__':
    import rec_numbers
    t0 = time.time(); scale = float(sys.argv[2]); L.load(L.T.DATA); N = np.load(io.BytesIO(lzma.decompress(base64.b85decode(rec_numbers.DATA)))); pool = lambda: get_context('fork').Pool(int(sys.argv[3]))
    for s in SETS: n = N[s + '_n'].astype(int); B = np.zeros((len(n), len(N[s + '_idf'])), bool); B[np.repeat(np.arange(len(n)), n), N[s + '_w'].astype(int)] = True; W[s] = B, N[s + '_idf'].astype(float); assert (N[s + '_y'] == D[s]['y']).all()
    with pool() as p:
        for s, h in p.map(more, SETS): HH[s] = {x: (h[x] if x in h else D[s]['C'][x]) for x in HINTS}
    print('hints', f'{time.time() - t0:.0f} s', flush=True); out = dict(scale=scale, sets={s: dict(y=D[s]['y'].tolist(), true=int(D[s]['same'].sum())) for s in SETS}); A = {'FORCED': {s: np.column_stack([L.table(s)] + [q for h in HINTS for q in (HH[s][h], HH[s][h] * D[s]['t'])]) for s in SETS}, 'LADDER': {s: np.column_stack([L.table(s), HH[s]['ladder'], HH[s]['ladder'] * D[s]['t']]) for s in SETS}}; ex = {a: L.arm(x) for a, x in A.items()}
    for a, x in A.items():
        for s in SETS: ex[a][s]['error'] = L.loss(x, s)
    sy = system(HH, ('JUDGE', 'BOTH', 'UP', 'SUM', 'KIND', 'DROP', 'CURVE')); out['methods'] = list(sy) + list(ex); print('system', f'{time.time() - t0:.0f} s', flush=True)
    for a, r in (sy | ex).items():
        for s in SETS: out['sets'][s][a] = r[s]
    with pool() as p: out['shuffled'] = p.map(shuffled, range(max(2, int(20 * scale))), chunksize=1)
    json.dump(out, open('look101.json', 'w')); print('done', f'{time.time() - t0:.0f} s')
