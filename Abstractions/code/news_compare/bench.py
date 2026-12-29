"""look85: published ways to compare articles, one recipe around them. Card C49.   bench.py <0> <scale> <processors>   (Kaggle)
Scores from compare_prepare.py, faded over 48 hours, average link, whole window. One setting, the cut, chosen on two sets and used on the third. Writes look85.json, read by recount_bench.py."""
import base64, io, json, lzma, sys, numpy as np, compared_numbers
from scipy.cluster.hierarchy import fcluster, linkage
CUTS = np.round(np.arange(.08, .62, .02), 2); SETS = ('old', 'mid', 'fresh')
def load():
    Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(compared_numbers.DATA)))); D = {}
    for s in SETS:
        y, h = Z[f'{s}_y'].astype(int), Z[f'{s}_h'].astype(float); n = len(y); i, j = np.triu_indices(n, 1); T = {}
        for k in Z.files:
            if k.startswith(s + '_') and k.endswith('_v'): a = k[len(s) + 1:-2]; v = np.zeros(len(i)); v[np.cumsum(Z[f'{s}_{a}_i'].astype(np.int64))] = Z[k] / 250; T[a] = v
        D[s] = dict(n=n, y=y, h=h, i=i, j=j, same=y[i] == y[j], fade=np.exp(-abs(h[i] - h[j]) / 48), T=T)
    return D
def groups(S, n, cuts=CUTS): t = linkage(np.clip(1 - S, 0, 1), 'average'); return {float(c): np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1] for c in cuts}
def count(d, g): b = g[d['i']] == g[d['j']]; return np.array([(b & d['same']).sum(), b.sum(), d['same'].sum()], float)
f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1)
def run(D, S, scale, name):
    """S: {method: {set: scores per pair, faded}}"""
    out = {s: dict(y=D[s]['y'].tolist(), true=int(D[s]['same'].sum())) for s in SETS}
    for a in S:
        G = {s: groups(S[a][s], D[s]['n']) for s in SETS}; C = {s: {t: count(D[s], g) for t, g in G[s].items()} for s in SETS}
        for s in SETS: o = [x for x in SETS if x != s]; t = max(G[s], key=lambda t: f1(C[o[0]][t] + C[o[1]][t])); out[s][a] = dict(cut=t, groups=G[s][t].tolist(), best=max(map(f1, C[s].values())))
    json.dump(dict(scale=scale, methods=list(S), sets=out), open(name, 'w'))
if __name__ == '__main__': D = load(); run(D, {a: {s: D[s]['T'][a] * D[s]['fade'] for s in SETS} for a in D['old']['T']}, float(sys.argv[2]), 'look85.json'); print('done')
