"""look83: does meaning from word vectors help? Card C47.   look83.py <0> <scale> <processors>   (Kaggle)
As look82, one cut chosen on two sets, used on the third. BASE = recipe of EX27; MIX = mean of letters and MEANING, 48 hours; OWN = the pair rule on word clues of look82; RULE = OWN with MEANING as one more clue. Writes look83.json."""
import base64, io, json, lzma, sys, numpy as np, look82 as B, meaning_numbers
if __name__ == '__main__':
    D = B.ours(); Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(meaning_numbers.DATA)))); X = {'OWN': {}, 'RULE': {}}; S0 = {'BASE': {}, 'MIX': {}}
    for s, d in D.items():
        m = Z[s] / 250; assert len(m) == len(d['near']); fade = d['E'][:, 1] / np.maximum(d['E'][:, 0], 1e-9); fade = np.where(d['E'][:, 0] > 0, fade, np.exp(-d['F'][:, 5] * 24 / 48)); X['OWN'][s] = np.column_stack([d['F'], d['E']]); X['RULE'][s] = np.column_stack([X['OWN'][s], m, m * fade]); S0['BASE'][s] = d['BASE']; v = d['BASE'] / 2; v[d['near']] = (d['E'][:, 0] + m) / 2 * fade; S0['MIX'][s] = v
    out = {s: dict(y=D[s]['y'].tolist(), true=int(D[s]['same'].sum())) for s in B.SETS}
    for t in B.SETS:
        o = [s for s in B.SETS if s != t]; S = dict(S0)
        for a in X: L = lambda ss: B.rule(np.concatenate([X[a][s] for s in ss]), np.concatenate([D[s]['same'][D[s]['near']] for s in ss])); p = lambda m, s: B.full(D[s], m.predict_proba(X[a][s])[:, 1]); S[a] = {o[0]: p(L([o[1]]), o[0]), o[1]: p(L([o[0]]), o[1]), t: p(L(o), t)}
        for a in S: c = B.CUT['BASE' if a in S0 else 'rule']; G = {s: B.group(D[s], S[a][s], c) for s in B.SETS}; V = {k: B.count(D[o[0]], G[o[0]][k]) + B.count(D[o[1]], G[o[1]][k]) for k in G[t]}; k = max(V, key=lambda k: B.f1(V[k])); out[t][a] = dict(cut=k, groups=np.unique(G[t][k], return_inverse=True)[1].tolist(), best=max(B.f1(B.count(D[t], g)) for g in G[t].values()))
    json.dump(dict(scale=float(sys.argv[2]), methods=['BASE', 'MIX', 'OWN', 'RULE'], sets=out), open('look83.json', 'w')); print('done')
