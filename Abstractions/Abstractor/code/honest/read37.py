"""Reader of EX37, marks of card C80."""
import json, numpy as np
R = json.load(open('results/ex37/kaggle-ex37.json')); K = ['news', 'code', 'pictures', 'movement', 'animals']; M1, M2 = [], []
print('| Data | Invents levels in empty data: old | new | Level | Groups | Fit: old | new | full tree | chance | Pieces: old | new | Rand: old | new | Finest groups: old | new |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
for k in K:
    e = [r for r in R if r['what'] == 'nothing' and r['kind'] == k]; o, n = (sum(r[a] > 0 for r in e) for a in ('old', 'new')); q = next(r for r in R if r['what'] == 'known' and r['kind'] == k); L = list(q['levels'].items())
    for l, v in L: print(f"| {k} | {o} of {len(e)} | {n} of {len(e)} | {l} | {v['groups']} | {v['old']:.3f} | {v['new']:.3f} | {v['full']:.3f} | {v['chance']:.3f} | {v['old_pieces']:.0%} | {v['new_pieces']:.0%} | {v['rand_old']:.3f} | {v['rand_new']:.3f} | {q['old_finest']} | {q['new_finest']} |")
    v = L[-1][1]; M1.append(n <= .1 * len(e)); M2.append(v['new'] > v['chance'] and v['new'] >= v['old'] - .05)
print('\n| Step, words | climbed old | climbed new | fit new | pieces old | new |\n|---|---|---|---|---|---|'); C = {}
for s in sorted({r['step'] for r in R if r['what'] == 'ladder'}):
    q = [r for r in R if r['what'] == 'ladder' and r['step'] == s]; C[s] = np.mean([r['new']['climbed'] for r in q]); print(f"| {s} | {sum(r['old']['climbed'] for r in q)} of {len(q)} | {sum(r['new']['climbed'] for r in q)} of {len(q)} | {', '.join(f'{x:.2f}' for x in np.mean([r['new']['fit'] for r in q], 0)) if q[0]['new']['fit'] else '-'} | {np.mean([r['old']['pieces'] for r in q]):.0%} | {np.mean([r['new']['pieces'] for r in q]):.0%} |")
print('\nM1 does not invent', dict(zip(K, M1)), 'PASSED' if sum(M1) >= 4 else 'NOT PASSED'); print('M2 still finds', dict(zip(K, map(bool, M2))), 'PASSED' if sum(M2) >= 4 else 'NOT PASSED'); print('M3 words, easy and medium', 'PASSED' if min(C['1 easy'], C['2 medium']) >= .8 else 'NOT PASSED')
