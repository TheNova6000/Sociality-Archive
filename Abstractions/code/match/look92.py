"""look92: word-by-word matching, and the entropy ladder on a space of likenesses. Card C56.   look92.py <0> <scale> <processors>   (Kaggle)
LETTERS = the recipe. EXACT, MATCH, MATCHP, AVERAGE: match_prepare.py. MIX = mean of LETTERS and MATCHP. All with 48 hours, average link, one cut chosen on two sets, used on the third.
LADDER-L, LADDER-M: the entropy ladder on LETTERS and on MIX (10 nearest, 48 hours), its time chosen on the other two sets. FREE-L, FREE-M: the ladder at time 1, nothing chosen at all. Read by recount_bench.py against LETTERS."""
import base64, io, json, lzma, sys, numpy as np, match_numbers, ladder as D
from scipy.cluster.hierarchy import fcluster, linkage
from multiprocessing import get_context
SETS = ('old', 'mid', 'fresh'); CUTS = np.round(np.arange(.04, .72, .02), 2); TIMES = np.geomspace(.05, 200, 38); f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1)
def climb(q): s, a, K = q; R = D.ladder(D.near(K), step=1.25, top=200., start=.05); return s, a, {float(t): max((r for r in R if r[0] <= t * 1.0001), key=lambda r: r[0])[3] for t in TIMES}, D.ladder(D.near(K), start=1., top=1.)[0][3], [r[2] for r in R]
if __name__ == '__main__':
    Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(match_numbers.DATA)))); out, G, C, J, rungs = {}, {}, {}, [], {}
    for s in SETS:
        y, h = Z[s + '_y'].astype(int), Z[s + '_h'].astype(float); n = len(y); i, j = np.triu_indices(n, 1); T = {}
        for a in ('LETTERS', 'EXACT', 'MATCH', 'MATCHP', 'AVERAGE'): T[a] = np.zeros(len(i)); T[a][np.cumsum(Z[f'{s}_{a}_i'].astype(np.int64))] = Z[f'{s}_{a}_v'] / 250
        T['MIX'] = (T['LETTERS'] + T['MATCHP']) / 2; F = np.exp(-abs(h[i] - h[j]) / 48); out[s] = dict(y=y.tolist(), true=int((y[i] == y[j]).sum()))
        for a, v in T.items(): t = linkage(np.clip(1 - v * F, 0, 1), 'average'); G[a, s] = {float(c): np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1] for c in CUTS}
        for a, b in (('L', 'LETTERS'), ('M', 'MIX')): K = np.zeros((n, n)); K[i, j] = K[j, i] = T[b] * F; J.append((s, a, K))
    with get_context('fork').Pool(int(sys.argv[3])) as p:
        for s, a, g, free, r in p.imap_unordered(climb, J): G['LADDER-' + a, s] = g; G['FREE-' + a, s] = {1.: free}; rungs[f'{s} {a}'] = r
    M = ['LETTERS', 'EXACT', 'MATCH', 'MATCHP', 'AVERAGE', 'MIX', 'LADDER-L', 'LADDER-M', 'FREE-L', 'FREE-M']
    for (a, s), g in G.items(): y = np.array(out[s]['y']); i, j = np.triu_indices(len(y), 1); e = y[i] == y[j]; C[a, s] = {t: (lambda b: np.array([(b & e).sum(), b.sum(), e.sum()], float))(p[i] == p[j]) for t, p in g.items()}
    for a in M:
        for s in SETS: o = [x for x in SETS if x != s]; t = max(G[a, s], key=lambda t: f1(C[a, o[0]][t] + C[a, o[1]][t])); out[s][a] = dict(cut=round(t, 3), groups=np.unique(G[a, s][t], return_inverse=True)[1].tolist(), best=float(max(map(f1, C[a, s].values()))))
    json.dump(dict(scale=float(sys.argv[2]), methods=M, sets=out, rungs=rungs), open('look92.json', 'w')); print('done', rungs)
