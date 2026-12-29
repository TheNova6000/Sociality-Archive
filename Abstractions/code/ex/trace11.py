"""EX11, errors traced: for each badly judged set, the best answer against the chosen one (measures), and the kind of mistake. Trains nothing.   trace11.py"""
import json, numpy as np
from collections import Counter
J = json.load(open('results/ex/kaggle-ex11.json'))['records']; Z = dict(np.load('results/ex/kaggle-ex11-table.npz')); at = np.r_[0, np.cumsum(Z['rows'])]; T = {}; col = Z['columns'].tolist()
for i, s in enumerate(Z['sets']): p, n, j, *_ = s.split('|'); T[p, n, int(j)] = at[i], at[i + 1]
show = [c for c in ('agree_fam', 'best agree', 'agree', 'agree_top', 'best dip', 'best dunn', 'sil') if c in col]; print('measures', show); diff = []; kinds = Counter(); lost = Counter()
for r in J:
    a, b = T[r['part'], r['name'], r['i']]; ar = Z['ar'][a:b]; names = Z['names'][a:b].tolist(); c = names.index(r['chosen']); g = int(np.argmax(ar)); k = np.round(np.exp(Z['F'][a:b, 0].astype(float))).astype(int); gap = ar[g] - ar[c]
    if r['part'] == 'B' and gap > .1: print(f"{r['name']:16s} chosen {names[c]:14s} k {k[c]:3d} AR {ar[c]:.2f} | best {names[g]:14s} k {k[g]:3d} AR {ar[g]:.2f} |", ' '.join(f"{Z['F'][a + c, col.index(q)]:.2f}/{Z['F'][a + g, col.index(q)]:.2f}" for q in show))
    if r['part'] in 'BT' and gap > .1:
        w = 'B' if r['part'] == 'B' else 'T:' + r['name']; kinds[w, 'one instead of several' if k[c] == 1 else 'several instead of one' if k[g] == 1 else 'cut too fine' if k[c] > k[g] else 'cut too coarse' if k[c] < k[g] else 'same number, wrong shape'] += 1; lost[w] += gap; diff.append([Z['F'][a + c, col.index(q)] - Z['F'][a + g, col.index(q)] for q in show])
print('\nlost more than .1 against the best answer:', len(diff)); print('chosen has the higher value, share of these sets', dict(zip(show, np.round((np.array(diff) > 0).mean(0), 2).tolist())))
for w in lost: print(f'{w:10s} lost {lost[w]:5.1f} ', {k: v for (x, k), v in kinds.items() if x == w})
