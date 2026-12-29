"""look100: text and first sentences for the score; then every old tool alone; then closure and bits on finished groups. Card C61.   look100.py <0> <scale> <processors>   (Kaggle)
A. RECIPE, TEXT, LEAD, SHUFFLED: a table of likenesses, 48 hours, average link, one cut from the other two sets. SMALL, SMALL-NOTEXT: a logistic rule on a few clues, learned on the other two sets; for choosing the cut each of these is judged by a rule from the other one.
B. SMALL is frozen, ONE clue is added (alone and times fading), learned on two sets, error (log-loss) on the third; beside it copies with the clue dealt among pairs of like likeness.
C. Groups of LEAD with 4 or more: closure and bits propose a split. Writes look100.json, read by recount100.py."""
import base64, io, json, lzma, sys, time, warnings, numpy as np, together_numbers as T, tools, zoom as Z, recursive as R
from multiprocessing import get_context
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings('ignore'); SETS = ('old', 'mid', 'fresh'); CUTS = np.round(np.arange(.06, .72, .02), 2); CHANCE = np.round(np.linspace(.02, .92, 46), 3); PLAIN = ('RECIPE', 'TEXT', 'LEAD', 'SHUFFLED'); MORE = ('ladder', 'magnets', 'phrase', 'combination', 'match', 'window', 'sentence'); D = {}; f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1)
def load(data):
    N = np.load(io.BytesIO(lzma.decompress(base64.b85decode(data))))
    for s in SETS:
        y, h = N[s + '_y'].astype(int), N[s + '_h'].astype(float); n = len(y); i, j = np.triu_indices(n, 1); fade = np.exp(-abs(h[i] - h[j]) / 48); S = {}
        for a in PLAIN: v = np.zeros(len(i)); v[np.cumsum(N[f'{s}_{a}_i'].astype(np.int64))] = N[f'{s}_{a}_v'] / 250; S[a] = v * fade
        k = np.cumsum(N[s + '_k'].astype(np.int64)); C = dict(zip(T.NAMES, N[s + '_C'].T / 250.)); D[s] = dict(n=n, y=y, h=h, i=i, j=j, same=y[i] == y[j], S=S, k=k, C=C, t=fade[k])
def graph_clues(s):
    """how early on the entropy ladder, and at how many temperatures, are two articles together?"""
    d = D[s]; K = np.eye(d['n']); K[d['i'], d['j']] = K[d['j'], d['i']] = d['S']['LEAD']; a, b = d['i'][d['k']], d['j'][d['k']]; L = tools.rungs(K); r = np.array([g[a] == g[b] for g in L.values()]); M = tools.magnets(K, steps=60); m = np.array([g[a] == g[b] for g in M.values()]); return s, np.where(r.any(0), 1 - r.argmax(0) / len(r), 0), m.mean(0)
def table(s, text=True):
    c, t = D[s]['C'], D[s]['t']; X = [c['letters'], c['letters'] * t, c['words'], c['names'], c['numbers'], c['glove'], c['paper'], t]
    if text: X += [c['text'], c['lead'], c['lead'] * t, c['both_text'], c['both_text'] * c['letters']]
    return np.column_stack(X)
rule = lambda X, y: make_pipeline(StandardScaler(), LogisticRegression(C=.1, max_iter=2000)).fit(X, y)
hit = lambda s: D[s]['same'][D[s]['k']]
def groups(v, cuts): t = linkage(np.clip(1 - v, 0, 1), 'average'); return {float(c): R.tidy(fcluster(t, 1 - c + 1e-9, 'distance')) for c in cuts}
def count(s, g): d = D[s]; b = g[d['i']] == g[d['j']]; return np.array([(b & d['same']).sum(), b.sum(), d['same'].sum()], float)
def arm(X):
    """X: clue table per set -> groups per set, the cut chosen on the other two"""
    out = {}
    def G(learn, s): v = np.zeros(len(D[s]['i'])); v[D[s]['k']] = rule(np.vstack([X[q] for q in learn]), np.concatenate([hit(q) for q in learn])).predict_proba(X[s])[:, 1]; return groups(v, CHANCE)
    for s in SETS: o = [q for q in SETS if q != s]; a, b, g = G([o[1]], o[0]), G([o[0]], o[1]), G(o, s); c = max(g, key=lambda c: f1(count(o[0], a[c]) + count(o[1], b[c]))); out[s] = dict(cut=c, groups=g[c].tolist(), best=float(max(f1(count(s, x)) for x in g.values())))
    return out
def loss(X, s): o = [q for q in SETS if q != s]; p = rule(np.vstack([X[q] for q in o]), np.concatenate([hit(q) for q in o])).predict_proba(X[s])[:, 1]; y = hit(s); return float(-np.log(np.clip(np.where(y, p, 1 - p), 1e-9, 1)).sum())
def test(q):
    """one clue, one copy (0 = the real clue) -> error on each set"""
    c, copy = q; X = {}
    for s in SETS:
        d = D[s]; v = d['C'][c].copy()
        if copy:
            g = np.random.default_rng(1000 * copy + SETS.index(s)); like = d['S']['LEAD'][d['k']]; b = np.searchsorted(np.quantile(like, np.r_[np.linspace(0, .9, 10), .95, .975, .99, .995]), like)
            for x in np.unique(b): p = np.flatnonzero(b == x); v[p] = v[g.permutation(p)]
        X[s] = np.column_stack([table(s), v, v * d['t']])
    return c, copy, [loss(X, s) for s in SETS]
def splits(s, B, idf, C, g):
    """finished groups of 4 or more: the two branches of the group's own tree with the change of closure; the split by bits"""
    d = D[s]; K = np.eye(d['n']); K[d['i'], d['j']] = K[d['j'], d['i']] = d['S']['LEAD']; g = np.array(g); base = tools.closure(K, g); out = []
    for a in np.flatnonzero(np.bincount(g) >= 4): m = np.flatnonzero(g == a); t = R.tree(K[np.ix_(m, m)]); two = R.tidy(fcluster(t, 2, 'maxclust')); h = g.copy(); h[m[two == 1]] = g.max() + 1; b = Z.split(B[m], np.exp(-idf), C, kind='old', rule='untested')[0]; out.append(dict(members=m.tolist(), halves=two.tolist(), closure=float(tools.closure(K, h) - base), stay=float(tools.stay(K, h) - tools.stay(K, g)), bits=None if b is None else b.tolist()))
    return out
if __name__ == '__main__':
    import rec_numbers
    t0 = time.time(); scale = float(sys.argv[2]); copies = max(3, int(40 * scale)); load(T.DATA); out = dict(scale=scale, sets={s: dict(y=D[s]['y'].tolist(), true=int(D[s]['same'].sum())) for s in SETS})
    with get_context('fork').Pool(int(sys.argv[3])) as p:
        for s, a, b in p.map(graph_clues, SETS): D[s]['C'] |= dict(ladder=a, magnets=b)
    print('ladder and magnets', f'{time.time() - t0:.0f} s', flush=True); G = {(a, s): groups(D[s]['S'][a], CUTS) for a in PLAIN for s in SETS}
    for a in PLAIN:
        for s in SETS: o = [q for q in SETS if q != s]; c = max(CUTS.tolist(), key=lambda c: f1(count(o[0], G[a, o[0]][c]) + count(o[1], G[a, o[1]][c]))); out['sets'][s][a] = dict(cut=c, groups=G[a, s][c].tolist(), best=float(max(f1(count(s, x)) for x in G[a, s].values())))
    A = {'SMALL': {s: table(s) for s in SETS}, 'SMALL-NOTEXT': {s: table(s, False) for s in SETS}} | {f'SMALL+{c}': {s: np.column_stack([table(s), D[s]['C'][c], D[s]['C'][c] * D[s]['t']]) for s in SETS} for c in MORE}; order = list(A)
    with get_context('fork').Pool(int(sys.argv[3])) as p:
        for a, r in zip(order, p.map(arm, [A[a] for a in order], chunksize=1)):
            for s in SETS: out['sets'][s][a] = r[s]
        print('rules', f'{time.time() - t0:.0f} s', flush=True); out['base'] = [loss(A['SMALL'], s) for s in SETS]; out['base_notext'] = [loss(A['SMALL-NOTEXT'], s) for s in SETS]; out['clues'] = p.map(test, [(c, q) for c in MORE for q in range(copies + 1)], chunksize=2)
    out['methods'] = list(PLAIN) + order; print('clues', f'{time.time() - t0:.0f} s', flush=True); N = np.load(io.BytesIO(lzma.decompress(base64.b85decode(rec_numbers.DATA))))
    for s in SETS:
        n = N[s + '_n'].astype(int); idf = N[s + '_idf'].astype(float); B = np.zeros((len(n), len(idf)), bool); B[np.repeat(np.arange(len(n)), n), N[s + '_w'].astype(int)] = True; assert (N[s + '_y'] == D[s]['y']).all(); out['sets'][s]['splits'] = splits(s, B, idf, None, out['sets'][s]['LEAD']['groups'])
    json.dump(out, open('look100.json', 'w')); print('done', f'{time.time() - t0:.0f} s')
