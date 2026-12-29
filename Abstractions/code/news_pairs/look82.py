"""look82: does a pair rule learned on public headlines group our news better? Card C46.   look82.py <0> <scale> <processors>   (Kaggle, internet)
Public: HLGD, 20,056 headline pairs, Laban et al. 2021, github.com/tingofurro/headline_grouping release 0.1, Apache-2.0. Ours: three labelled sets as numbers.
One setting only, the cut, chosen on two of our sets and used on the third, for every method alike. All: average link, whole window.
BASE = the recipe of EX27 (letters of headline and excerpt, 48 hours). PUBLIC = the rule learned on HLGD alone. OWN = the same kind of rule learned on our two other sets (with the excerpt clue). BOTH = OWN with PUBLIC's opinion as one more clue. While the cut is chosen, OWN and BOTH judge each of the two sets by a rule from the other one. Writes look82.json."""
import base64, io, json, lzma, sys, time, urllib.request, zipfile, numpy as np, clues, ours_numbers
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
URL = 'https://github.com/tingofurro/headline_grouping/releases/download/0.1/hlgd_classification_0.1.zip'; SETS = ('old', 'mid', 'fresh'); CUT = {'BASE': np.round(np.arange(.10, .52, .02), 2), 'rule': np.round(np.linspace(.02, .90, 45), 3)}
rule = lambda X, y: make_pipeline(StandardScaler(), LogisticRegression(C=1., max_iter=3000)).fit(X, y); logit = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))
def shape(F): return np.column_stack([F, F[:, 0] * F[:, 1], np.minimum(F[:, 5], 4)])      # one product, and days beyond four count as four (HLGD keeps no pair further apart)
def public():
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(URL, timeout=120).read())); out = {}; rows = {s: json.loads(z.read(next(n for n in z.namelist() if n.endswith(s + '.json')))) for s in ('train', 'dev', 'test')}; every = [r for v in rows.values() for r in v]; day = lambda t: np.datetime64(t[:10]).astype(int); key = sorted({(r['headline_' + c], r['date_' + c]) for r in every for c in 'ab'}); at = {k: i for i, k in enumerate(key)}; T, D = [k[0] for k in key], [day(k[1]) for k in key]
    for s, v in rows.items(): i, j = ([at[r['headline_' + c], r['date_' + c]] for r in v] for c in 'ab'); out[s] = shape(clues.pairs(T, D, i, j)), np.array([int(r['label']) for r in v])
    return out
def ours():
    Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(ours_numbers.DATA)))); D = {}
    for s in SETS: y = Z[f'{s}_y'].astype(int); n = len(y); i, j = np.triu_indices(n, 1); h = Z[f'{s}_h'].astype(float); gap = abs(h[i] - h[j]); E = Z[f'{s}_E'] / 1000; near = Z[f'{s}_near']; D[s] = dict(n=n, y=y, same=y[i] == y[j], near=near, BASE=E * np.exp(-gap / 48), F=shape(Z[f'{s}_F'] / 1000), E=np.column_stack([E[near], E[near] * np.exp(-gap[near] / 48)]))
    return D
def full(d, p): v = np.zeros(len(d['same'])); v[d['near']] = p; return v
def group(d, S, cuts): t = linkage(np.clip(1 - S, 0, 1), 'average'); return {float(c): fcluster(t, 1 - c + 1e-9, 'distance') for c in cuts}
def count(d, g): i, j = np.triu_indices(d['n'], 1); b = g[i] == g[j]; return np.array([(b & d['same']).sum(), b.sum(), d['same'].sum()], float)
f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1)
if __name__ == '__main__':
    t0 = time.time(); H = public(); R = rule(np.concatenate([H['train'][0], H['dev'][0]]), np.concatenate([H['train'][1], H['dev'][1]])); q = R.predict_proba(H['test'][0])[:, 1]; dev = rule(*H['train']).predict_proba(H['dev'][0])[:, 1]; cut = max(np.linspace(.05, .9, 60), key=lambda c: f1_score(H['dev'][1], dev >= c)); note = dict(pairs={s: [len(v[1]), int(v[1].sum())] for s, v in H.items()}, hlgd_test_f1=float(f1_score(H['test'][1], q >= cut)), hlgd_test_ap=float(average_precision_score(H['test'][1], q)), weights=R[-1].coef_[0].round(3).tolist()); print('HLGD', note, f'at {time.time() - t0:.0f} s', flush=True)
    D = ours(); pub = {s: R.predict_proba(D[s]['F'])[:, 1] for s in SETS}; X = {'OWN': {s: np.column_stack([D[s]['F'], D[s]['E']]) for s in SETS}}; X['BOTH'] = {s: np.column_stack([X['OWN'][s], logit(pub[s])]) for s in SETS}; out = {}
    for t in SETS:
        o = [s for s in SETS if s != t]; r = dict(n=D[t]['n'], y=D[t]['y'].tolist(), true=int(D[t]['same'].sum())); S = {'BASE': {s: D[s]['BASE'] for s in SETS}, 'PUBLIC': {s: full(D[s], pub[s]) for s in SETS}}
        for a in ('OWN', 'BOTH'): L = lambda ss: rule(np.concatenate([X[a][s] for s in ss]), np.concatenate([D[s]['same'][D[s]['near']] for s in ss])); S[a] = {o[0]: full(D[o[0]], L([o[1]]).predict_proba(X[a][o[0]])[:, 1]), o[1]: full(D[o[1]], L([o[0]]).predict_proba(X[a][o[1]])[:, 1]), t: full(D[t], L(o).predict_proba(X[a][t])[:, 1])}
        for a in S:
            c = CUT['BASE' if a == 'BASE' else 'rule']; G = {s: group(D[s], S[a][s], c) for s in SETS}; V = {k: count(D[o[0]], G[o[0]][k]) + count(D[o[1]], G[o[1]][k]) for k in G[t]}; k = max(V, key=lambda k: f1(V[k])); r[a] = dict(cut=k, groups=np.unique(G[t][k], return_inverse=True)[1].tolist(), ap=float(average_precision_score(D[t]['same'], S[a][t])), best=max(f1(count(D[t], g)) for g in G[t].values()))
        r['FIXED'] = dict(cut=.24, groups=np.unique(group(D[t], S['BASE'][t], [.24])[.24], return_inverse=True)[1].tolist()); out[t] = r; print(t, 'done', f'at {time.time() - t0:.0f} s', flush=True)
    json.dump(dict(scale=float(sys.argv[2]), hlgd=note, sets=out), open('look82.json', 'w')); print('done', f'{time.time() - t0:.0f} s')
