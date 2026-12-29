"""look95: likeness as a profile over many directions, not one number. Card C57.   look95.py <0> <scale> <processors>   (Kaggle)
Per pair: matched importance in 5 kinds of words and 12 regions of the word space, left-over importance in the 5 kinds. ONE = all kinds added up (the matching of look92). SPREAD, no labels = ONE x root of the number of kinds that really agree (e^entropy of the shares) / 5: agreeing on who AND what AND how many counts more than on one alone.
RULE1 = logistic rule on single numbers (ONE, letters, time). PROFILE = the same rule with the 22 directions, each also with time. A rule is learned on two sets and used on the third; while the cut is chosen each of the two is judged by a rule from the other. Average link, 48 hours. Read by recount_bench.py against LETTERS and against RULE1."""
import base64, io, json, lzma, sys, numpy as np, profile_numbers
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
SETS = ('old', 'mid', 'fresh'); CUTS = np.round(np.arange(.04, .72, .02), 2); CHANCE = np.round(np.linspace(.02, .92, 46), 3); f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1); Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(profile_numbers.DATA)))); D = {}
for s in SETS:
    y, h = Z[s + '_y'].astype(int), Z[s + '_h'].astype(float); n = len(y); i, j = np.triu_indices(n, 1); k = np.cumsum(Z[s + '_i'].astype(np.int64)); F = Z[s + '_F'].T.astype(float) / 250; L = np.zeros(len(i)); L[np.cumsum(Z[s + '_LETTERS_i'].astype(np.int64))] = Z[s + '_LETTERS_v'] / 250; t = np.exp(-abs(h[i] - h[j]) / 48); one = F[:, :5].sum(1); p = F[:, :5] / np.maximum(one, 1e-9)[:, None]; many = np.exp(-(p * np.log(np.maximum(p, 1e-12))).sum(1)); tk = t[k][:, None]; X1 = np.column_stack([one, one * t[k], L[k], L[k] * t[k], t[k]]); D[s] = dict(n=n, y=y, i=i, j=j, same=y[i] == y[j], k=k, L=L * t, one=one * t[k], spread=one * np.sqrt(many / 5) * t[k], X={'RULE1': X1, 'PROFILE': np.hstack([X1, F, F * tk])})
def full(d, v): a = np.zeros(len(d['i'])); a[d['k']] = v; return a
def groups(d, v, cuts): t = linkage(np.clip(1 - v, 0, 1), 'average'); return {float(c): np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1] for c in cuts}
def count(d, g): b = g[d['i']] == g[d['j']]; return np.array([(b & d['same']).sum(), b.sum(), d['same'].sum()], float)
rule = lambda a, ss: make_pipeline(StandardScaler(), LogisticRegression(C=.1, max_iter=2000)).fit(np.vstack([D[s]['X'][a] for s in ss]), np.concatenate([D[s]['same'][D[s]['k']] for s in ss])); out = {s: dict(y=D[s]['y'].tolist(), true=int(D[s]['same'].sum())) for s in SETS}
G = {(a, s): groups(D[s], v, CUTS) for s in SETS for a, v in (('LETTERS', D[s]['L']), ('ONE', full(D[s], D[s]['one'])), ('SPREAD', full(D[s], D[s]['spread'])))}
for a in ('LETTERS', 'ONE', 'SPREAD'):
    for s in SETS: o = [x for x in SETS if x != s]; c = max(G[a, s], key=lambda c: f1(count(D[o[0]], G[a, o[0]][c]) + count(D[o[1]], G[a, o[1]][c]))); out[s][a] = dict(cut=c, groups=G[a, s][c].tolist(), best=float(max(f1(count(D[s], g)) for g in G[a, s].values())))
for a in ('RULE1', 'PROFILE'):
    for s in SETS: o = [x for x in SETS if x != s]; P = lambda ss, x: groups(D[x], full(D[x], rule(a, ss).predict_proba(D[x]['X'][a])[:, 1]), CHANCE); g0, g1, g = P([o[1]], o[0]), P([o[0]], o[1]), P(o, s); c = max(g, key=lambda c: f1(count(D[o[0]], g0[c]) + count(D[o[1]], g1[c]))); out[s][a] = dict(cut=c, groups=g[c].tolist(), best=float(max(f1(count(D[s], x)) for x in g.values())))
w = rule('PROFILE', SETS)[-1].coef_[0]; json.dump(dict(scale=float(sys.argv[2]), methods=['LETTERS', 'ONE', 'SPREAD', 'RULE1', 'PROFILE'], sets=out, weights=w.round(3).tolist()), open('look95.json', 'w')); print('done')
