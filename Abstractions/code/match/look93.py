"""look93: gradient descent on the space of likenesses. Card C56.   look93.py <0> <scale> <processors>   (Kaggle)
Spaces with 48 hours: L = letters (the recipe's), M = words matched one by one, with learned pairs (look92). PATH = hold and pull, PUSH = pull and push (descent.py). LETTERS and MATCHP = the recipe's tree on both, for comparison. One zoom chosen on two sets, used on the third. Saves the number of groups over the whole climb. Read by recount_bench.py against LETTERS."""
import base64, io, json, lzma, sys, time, numpy as np, match_numbers, descent as D
from scipy.cluster.hierarchy import fcluster, linkage
from multiprocessing import get_context
SETS = ('old', 'mid', 'fresh'); CUTS = np.round(np.arange(.04, .72, .02), 2); PULLS = np.geomspace(.05, 60, 44); LIMITS = np.round(np.arange(.04, .64, .02), 2); f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1); K = {}
def one(q):
    a, s, b = q; t = time.time()
    if a == 'PATH': return q, dict(zip(map(float, PULLS), D.path(K[b, s], PULLS))), time.time() - t
    return q, {a: D.push(K[b, s], a)}, time.time() - t
if __name__ == '__main__':
    Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(match_numbers.DATA)))); out, G, C = {}, {}, {}
    for s in SETS:
        y, h = Z[s + '_y'].astype(int), Z[s + '_h'].astype(float); n = len(y); i, j = np.triu_indices(n, 1); F = np.exp(-abs(h[i] - h[j]) / 48); out[s] = dict(y=y.tolist(), true=int((y[i] == y[j]).sum()))
        for b, a in (('L', 'LETTERS'), ('M', 'MATCHP')): v = np.zeros(len(i)); v[np.cumsum(Z[f'{s}_{a}_i'].astype(np.int64))] = Z[f'{s}_{a}_v'] / 250; K[b, s] = np.eye(n); K[b, s][i, j] = K[b, s][j, i] = v * F; t = linkage(np.clip(1 - v * F, 0, 1), 'average'); G[a, s] = {float(c): np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1] for c in CUTS}
        for b in 'LM': G['PUSH-' + b, s] = {}
    with get_context('fork').Pool(int(sys.argv[3])) as p:
        for (a, s, b), g, sec in p.imap_unordered(one, [('PATH', s, b) for s in SETS for b in 'LM'] + [(float(c), s, b) for c in LIMITS for s in SETS for b in 'LM']):
            if a == 'PATH': G['PATH-' + b, s] = g; print('path', s, b, f'{sec:.0f} s', flush=True)
            else: G['PUSH-' + b, s].update(g)
    M = ['LETTERS', 'MATCHP', 'PATH-L', 'PATH-M', 'PUSH-L', 'PUSH-M']; climb = {f'{a} {s}': [[round(t, 3), int(p.max()) + 1] for t, p in sorted(g.items())] for (a, s), g in G.items()}
    for (a, s), g in G.items(): y = np.array(out[s]['y']); i, j = np.triu_indices(len(y), 1); e = y[i] == y[j]; C[a, s] = {t: (lambda b: np.array([(b & e).sum(), b.sum(), e.sum()], float))(p[i] == p[j]) for t, p in g.items()}
    for a in M:
        for s in SETS: o = [x for x in SETS if x != s]; t = max(G[a, s], key=lambda t: f1(C[a, o[0]][t] + C[a, o[1]][t])); out[s][a] = dict(cut=round(t, 3), groups=np.unique(G[a, s][t], return_inverse=True)[1].tolist(), best=float(max(map(f1, C[a, s].values()))))
    json.dump(dict(scale=float(sys.argv[2]), methods=M, sets=out, climb=climb), open('look93.json', 'w')); print('done')
