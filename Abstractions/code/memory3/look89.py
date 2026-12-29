"""look89, part 1: three memory blocks on our three labelled sets. Card C53.   look89.py <0> <scale> <processors>   (Kaggle)
LETTERS = running memory alone (the recipe). SESSION = running and session memory on letters. THREE = the same with concepts and the rarity of their combination in the likeness. SLOW, MEMORY = look88, beside. Settings (c1, c2) chosen on two sets, used on the third; also the choice on all three, for the American corpus. Read by recount_bench.py against LETTERS."""
import base64, io, json, lzma, sys, numpy as np, bay_numbers, memory3 as M
SETS = ('old', 'mid', 'fresh'); C1 = np.round(np.arange(.20, .42, .02), 2); C2 = [*np.round(np.arange(.30, .81, .05), 2), 2.]; f1 = lambda c: 2 * c[0] / max(c[1] + c[2], 1)
def options(L, K, h):
    B = (L + K) / 2; np.fill_diagonal(B, 1); r, b = M.running(L, h, C1), M.running(B, h, C1); return dict(LETTERS={str(c): g for c, g in r.items()}, SESSION={f'{c} {q}': g for c in r for q, g in M.session(L, h, r[c], C2).items()}, THREE={f'{c} {q}': g for c in b for q, g in M.session(B, h, b[c], C2).items()}, SLOW={str(c): g for c, g in M.running(L, h, C1, True).items()}, MEMORY={str(c): g for c, g in M.running(B, h, C1, True).items()})
if __name__ == '__main__':
    Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(bay_numbers.DATA)))); G, C, out = {}, {}, {}
    for s in SETS:
        y, h = Z[s + '_y'].astype(int), Z[s + '_h'].astype(float); n = len(y); i, j = np.triu_indices(n, 1); same = y[i] == y[j]; T = {}
        for a in ('LETTERS', 'SUPPORT'): v = np.zeros(len(i)); v[np.cumsum(Z[f'{s}_{a}_i'].astype(np.int64))] = Z[f'{s}_{a}_v'] / 250; T[a] = np.eye(n); T[a][i, j] = T[a][j, i] = v
        G[s] = options(T['LETTERS'], T['SUPPORT'], h); C[s] = {a: {k: (lambda b: np.array([(b & same).sum(), b.sum(), same.sum()], float))(g[i] == g[j]) for k, g in O.items()} for a, O in G[s].items()}; out[s] = dict(y=y.tolist(), true=int(same.sum()))
    pick = {}
    for a in G['old']:
        for s in SETS: o = [x for x in SETS if x != s]; t = max(G[s][a], key=lambda t: f1(C[o[0]][a][t] + C[o[1]][a][t])); out[s][a] = dict(cut=t, groups=G[s][a][t].tolist(), best=float(max(map(f1, C[s][a].values()))))
        pick[a] = max(G['old'][a], key=lambda t: f1(sum(C[s][a][t] for s in SETS)))
    json.dump(dict(scale=float(sys.argv[2]), methods=list(G['old']), sets=out, pick=pick), open('look89.json', 'w')); print('done', pick)
