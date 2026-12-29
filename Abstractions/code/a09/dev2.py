"""Development round 2 (seeds 2000+): the round-1 winner on harder data, beside a fair gap statistic. Not a test."""
import sys, json, time, numpy as np
from data import planted, empty
from levels import strengths, decide
from baselines import gap
from dev import right, EMPTY
SET = {'easy': {}, 'sep5': dict(sep=5.), 'sep4': dict(sep=4.), 'sep3': dict(sep=3.), 'ratio2.5': dict(ratio=2.5),
       'unequal': dict(unequal=True), 'n100': dict(n=100), 'd50': dict(d=50)}
part, tree, reps, B = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); t = time.time(); R = {}
def score(case, rng, X, labs):
    v, cut, N = strengths(rng, X, tree, B); f = decide(v, N, 'raw'); g, many, gcut = gap(rng, X, method='ward')
    for name, a, c in (('ours', f, cut), ('gap one', g, gcut), ('gap many', many, gcut)):
        R.setdefault(name, {}).setdefault(case, []).append(int(right(a, labs, c) if labs else not a))
dims = [10] if tree == 'anneal' else [2, 10]
if part in ('planted', 'all'):
    for i, (s, kw) in enumerate(SET.items()):
        if tree == 'anneal' and s not in ('easy', 'sep4'): continue
        for d in ([50] if s == 'd50' else dims):
            for L in (1, 2, 3):
                for r in range(reps):
                    rng = np.random.default_rng([2000, r, d, L, i]); X, labs = planted(rng, levels=L, **{'d': d, **kw})
                    score(f'{s} d{d} L{L}', rng, X, labs)
if part in ('empty', 'all'):
    for d in dims:
        for i, e in enumerate(EMPTY):
            for r in range(reps):
                rng = np.random.default_rng([2000, r, d, 10 + i]); score(f'empty {e} d{d}', rng, empty(rng, e, d=d), None)
json.dump(R, open(f'../../results/a09/dev2-{tree}-{part}.json', 'w'))
print(f'## {tree} {part} reps={reps} B={B} {time.time()-t:.0f}s')
for c in R['ours']: print(f'{c:22s}', '  '.join(f'{m} {np.mean(R[m][c]):.2f}' for m in R))
