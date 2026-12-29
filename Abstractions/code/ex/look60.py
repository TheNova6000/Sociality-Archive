"""Error tracing for component 1 and 2 (LOOP-REBUILD step 1): where is AR lost by the shapes-only judge, on sets of a kind it never practised on?   look60.py   (reads EX16's saved choices; runs nothing new)
proposer = 1 minus the best answer in our list; judge = best minus picked, split by the number of groups picked against the true number (a one-group set has true number 1). Explains, claims nothing."""
import json, sys, numpy as np
J = json.load(open('results/ex/kaggle-ex16.json')); R = [r for r in J['records'] if r['how'].endswith('left out')]; k1 = lambda r: r['k'][0] if isinstance(r['k'], list) else r['k']
def row(t, v):
    n = len(v); p = sum(1 - r['best'] for r in v) / n; g = lambda q: sum(r['best'] - r['shapes'] for r in v if q(r)) / n; s = lambda q: sum(map(q, v)) / n; a = lambda r: r['shapes_groups'] - k1(r)
    one, few, many, same = (lambda r: r['shapes_groups'] == 1 < k1(r)), (lambda r: 1 < r['shapes_groups'] < k1(r)), (lambda r: a(r) > 0), (lambda r: a(r) == 0)
    print(f"{t:9s} {n:4d} AR {np.mean([r['shapes'] for r in v]):.3f} | lost: proposer {p:.3f} judge {np.mean([r['best'] - r['shapes'] for r in v]):.3f} = one group {g(one):.3f} too few {g(few):.3f} too many {g(many):.3f} right number {g(same):.3f} | share of sets {s(one):.2f} {s(few):.2f} {s(many):.2f} {s(same):.2f} | right number and still under .8: {s(lambda r: a(r) == 0 and r['shapes'] < .8):.2f}")
print({h: R[0][h] for h in R[0] if h not in ('names',)}); [row(f, [r for r in R if r['name'] == f]) for f in dict.fromkeys(r['name'] for r in R)]
from collections import Counter
tab = {'bent', 'overlap', 'long', 'skewed', 'steps'}; row('SHAPES', [r for r in R if r['name'] not in tab]); row('TABLES', [r for r in R if r['name'] in tab])
o = [r for r in R if k1(r) > 1]; row('several', o); row('single', [r for r in R if k1(r) == 1])
