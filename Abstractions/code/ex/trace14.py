"""Errors of EX14 beside EX11, sorted by cause, written before any EX14 result was fetched.   trace14.py <ex14.json> <ex14-table.npz>
Same rule as trace11.py: a set counts as an error if the judge lost more than .1 against the best answer in its list. AR lost = best minus chosen, summed.
Decides plan step 5 (LOOP-REBUILD): 'one group or several' is worked on only if its two causes TOGETHER are among the two largest by AR lost on the left-out made-up sets."""
import json, sys, numpy as np
from collections import defaultdict
CAUSE = ('cut too fine', 'cut too coarse', 'one instead of several', 'several instead of one', 'same number, wrong shape')

def sort(js, npz):
    J, Z = json.load(open(js))['records'], dict(np.load(npz)); at = np.r_[0, np.cumsum(Z['rows'])]; T = {}; C = defaultdict(lambda: [0, 0.]); n = defaultdict(int); ar, names, k0 = Z['ar'], Z['names'], Z['F'][:, 0].astype(float)
    for i, s in enumerate(Z['sets']): p, a, j, *_ = s.split('|'); T[p, a, int(j)] = i
    for r in J:
        i = T[r['part'], r['name'], r['i']]; a, b = at[i], at[i + 1]; c, g = names[a:b].tolist().index(r['chosen']), int(np.argmax(ar[a:b])); k = np.round(np.exp(k0[a:b])).astype(int); gap = float(ar[a + g] - ar[a + c]); n[r['part'], r['name']] += 1
        w = CAUSE[2] if k[c] == 1 and k[g] > 1 else CAUSE[3] if k[g] == 1 and k[c] > 1 else CAUSE[0] if k[c] > k[g] else CAUSE[1] if k[c] < k[g] else CAUSE[4]
        if gap > .1:
            for key in ((r['part'], 'all'), (r['part'], r['name'])): C[key + (w,)][0] += 1; C[key + (w,)][1] += gap
    return C, n

if __name__ == '__main__':
    old, new = sort('results/ex/kaggle-ex11.json', 'results/ex/kaggle-ex11-table.npz'), sort(*sys.argv[1:3]); tot = lambda X, p: sum(v for (q, _), v in X[1].items() if q == p)
    for p, t in (('T', 'left-out made-up sets'), ('B', '32 development sets'), ('R', '9 real sets')):
        print(f'\n{t}: EX11 {tot(old, p)}, EX14 {tot(new, p)} | errors (AR lost)')
        for c in CAUSE: a, b = old[0][p, 'all', c], new[0][p, 'all', c]; print(f'  {c:26s} EX11 {a[0]:4d} ({a[1]:5.1f})   EX14 {b[0]:4d} ({b[1]:5.1f})')
    print('\nby family, EX14: errors by cause, in the order', ', '.join(CAUSE))
    for f in sorted({f for q, f in new[1] if q == 'T'}): v = [new[0]['T', f, c] for c in CAUSE]; print(f'  {f:9s} of {new[1]["T", f]:4d}:', ' '.join(f'{x[0]:4d}' for x in v), '| AR lost %.1f' % sum(x[1] for x in v))
    L = {c: new[0]['T', 'all', c][1] for c in CAUSE}; one = L.pop(CAUSE[2]) + L.pop(CAUSE[3]); L['one group or several'] = one; top = sorted(L, key=L.get, reverse=True); print('\nlargest causes by AR lost:', [(c, round(L[c], 1)) for c in top]); print('PLAN STEP 5, work on "one group or several":', 'YES' if 'one group or several' in top[:2] else 'NO')
