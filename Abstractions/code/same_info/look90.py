"""look90: do learned "same information" pairs help grouping? Card C54.   look90.py <0> <scale> <processors>   (Kaggle)
LETTERS = recipe. CONCEPTS = cosine of concepts. INFO = the same with concepts that stand in for each other counted as near. MIXC, MIXI = mean of LETTERS with either. 48 hours, average link, one cut chosen on two sets, used on the third. Writes look90.json, read by recount_bench.py against LETTERS and, for what the learned pairs add, against MIXC."""
import base64, io, json, lzma, sys, numpy as np, info_numbers
from scipy.cluster.hierarchy import fcluster, linkage
SETS = ('old', 'mid', 'fresh'); CUTS = np.round(np.arange(.04, .62, .02), 2); f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1)
Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(info_numbers.DATA)))); out, C, G = {}, {}, {}
for s in SETS:
    y, h = Z[s + '_y'].astype(int), Z[s + '_h'].astype(float); i, j = np.triu_indices(len(y), 1); same = y[i] == y[j]; T = {}
    for a in ('LETTERS', 'CONCEPTS', 'INFO'): T[a] = np.zeros(len(i)); T[a][np.cumsum(Z[f'{s}_{a}_i'].astype(np.int64))] = Z[f'{s}_{a}_v'] / 250
    T['MIXC'], T['MIXI'] = (T['LETTERS'] + T['CONCEPTS']) / 2, (T['LETTERS'] + T['INFO']) / 2; out[s] = dict(y=y.tolist(), true=int(same.sum()))
    for a, v in T.items(): t = linkage(np.clip(1 - v * np.exp(-abs(h[i] - h[j]) / 48), 0, 1), 'average'); G[a, s] = {float(c): np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1] for c in CUTS}; C[a, s] = {c: (lambda b: np.array([(b & same).sum(), b.sum(), same.sum()], float))(g[i] == g[j]) for c, g in G[a, s].items()}
for a in T:
    for s in SETS: o = [x for x in SETS if x != s]; t = max(G[a, s], key=lambda t: f1(C[a, o[0]][t] + C[a, o[1]][t])); out[s][a] = dict(cut=t, groups=G[a, s][t].tolist(), best=float(max(map(f1, C[a, s].values()))))
json.dump(dict(scale=float(sys.argv[2]), methods=list(T), sets=out), open('look90.json', 'w')); print('done')
