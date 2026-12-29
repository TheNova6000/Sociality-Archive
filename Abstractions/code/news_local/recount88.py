"""look88, described: power-law forgetting on the Gun Violence Corpus, and pairs over 24 hours apart in our three sets.   recount88.py"""
import base64, io, json, lzma, sys, numpy as np
J = json.load(open('results/look88/kaggle-gvc_slow.json')); T = J['true']; print('Gun Violence Corpus,', T, 'true pairs,', J['late'], 'two or more days apart; best cut seen with the labels')
for t in ('title and 32 words', 'whole body'):
    for f in ('e48', 'power', 'none'):
        R = {k.split('|')[2]: v for k, v in J['counts'].items() if k.startswith(f'{t}|{f}|')}; F = {c: 2 * v[0] / max(v[1] + T, 1) for c, v in R.items()}; b = max(F, key=F.get); v = R[b]; print(f'  {t:19} {f:6} cut {b:>4} P {v[0] / v[1]:.3f} R {v[0] / T:.3f} F1 {F[b]:.3f} late found {v[2]:3} | at .24 F1 {F["0.24"]:.3f}')
sys.path.insert(0, 'code/bay_memory'); import bay_numbers; Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(bay_numbers.DATA)))); K = json.load(open('results/look88/kaggle-look88.json')); a = {m: np.zeros(3, int) for m in K['methods']}; late = 0
for s, S in K['sets'].items():
    y, h = np.array(S['y']), Z[s + '_h'].astype(float); i, j = np.triu_indices(len(y), 1); w = abs(h[i] - h[j]) > 24; same = y[i] == y[j]; late += int((w & same).sum())
    for m in a: g = np.array(S[m]['groups']); p = g[i] == g[j]; a[m] += [(p & w & same).sum(), (p & w).sum(), (p & ~same).sum()]
print('our three sets:', late, 'true pairs over 24 hours apart'); [print(f'  {m:9} found {v[0]:3} of them, joined {v[1]:3} such pairs; wrong joins in all {v[2]}') for m, v in a.items()]
