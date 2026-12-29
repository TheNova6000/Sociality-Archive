"""look88: a news memory from the owner's Bay's lab. Card C53.   look88.py <0> <scale> <processors>   (Kaggle)
LETTERS = recipe (fading e^(-hours/48)). SLOW = letters, forgetting by a power law, (1 + days)^(-1/2), ACT-R's usual 1/2. CONCEPTS = cosine of concepts, 48 h. SUPPORT = concepts and how rare their combination is, 48 h. MEMORY = mean of letters and SUPPORT, power law: all three modules together.
Average link, one cut chosen on two sets, used on the third. Writes look88.json, read by recount_bench.py against LETTERS."""
import base64, io, json, lzma, sys, numpy as np, bay_numbers
from scipy.cluster.hierarchy import fcluster, linkage
SETS = ('old', 'mid', 'fresh'); CUTS = np.round(np.arange(.04, .72, .02), 2); f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1)
if __name__ == '__main__':
    Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(bay_numbers.DATA)))); out, C, G = {}, {}, {}
    for s in SETS:
        y, h = Z[s + '_y'].astype(int), Z[s + '_h'].astype(float); i, j = np.triu_indices(len(y), 1); same = y[i] == y[j]; T = {}
        for a in ('LETTERS', 'CONCEPTS', 'SUPPORT'): T[a] = np.zeros(len(i)); T[a][np.cumsum(Z[f'{s}_{a}_i'].astype(np.int64))] = Z[f'{s}_{a}_v'] / 250
        d = abs(h[i] - h[j]); e, p = np.exp(-d / 48), (1 + d / 24) ** -.5; S = dict(LETTERS=T['LETTERS'] * e, SLOW=T['LETTERS'] * p, CONCEPTS=T['CONCEPTS'] * e, SUPPORT=T['SUPPORT'] * e, MEMORY=(T['LETTERS'] + T['SUPPORT']) / 2 * p); out[s] = dict(y=y.tolist(), true=int(same.sum()))
        for a, v in S.items(): t = linkage(np.clip(1 - v, 0, 1), 'average'); G[a, s] = {float(c): np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1] for c in CUTS}; C[a, s] = {c: (lambda b: np.array([(b & same).sum(), b.sum(), same.sum()], float))(g[i] == g[j]) for c, g in G[a, s].items()}
    for a in S:
        for s in SETS: o = [x for x in SETS if x != s]; t = max(G[a, s], key=lambda t: f1(C[a, o[0]][t] + C[a, o[1]][t])); out[s][a] = dict(cut=t, groups=G[a, s][t].tolist(), best=float(max(map(f1, C[a, s].values()))))
    json.dump(dict(scale=float(sys.argv[2]), methods=list(S), sets=out), open('look88.json', 'w')); print('done')
