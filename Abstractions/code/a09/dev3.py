"""Development round 3 (seeds 3000+). How strict should the luck check be? Ward, both luck models. Not a test."""
import sys, json, time, numpy as np
from data import planted, empty
from levels import strengths, decide
from dev import right, EMPTY
AL = (.05, .03, .02, .01); part, d, reps, B = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), 99; t = time.time(); R = {}
for r in range(reps):
    for i, c in enumerate(('L1', 'L2', 'L3') if part == 'planted' else EMPTY):
        for sep in ((5., 6.) if part == 'planted' else (0,)):
            rng = np.random.default_rng([3000, r, d, i if part == 'planted' else 10 + i, int(sep)])
            X, labs = planted(rng, d=d, levels=i + 1, sep=sep) if part == 'planted' else (empty(rng, c, d=d), None)
            v, cut, N = strengths(rng, X, 'ward', B)
            for a in AL:
                f = decide(v, N, 'raw', a); R.setdefault(a, {}).setdefault(c, []).append(int(right(f, labs, cut) if labs else not f))
json.dump(R, open(f'../../results/a09/dev3-{part}-d{d}.json', 'w'))
print(f'## {part} d{d} {time.time()-t:.0f}s')
for a in AL: print(a, sum(map(sum, R[a].values())), '/', sum(map(len, R[a].values())), ' '.join(f'{c}={np.mean(x):.2f}' for c, x in R[a].items()))
