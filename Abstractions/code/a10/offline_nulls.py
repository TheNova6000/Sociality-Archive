"""Survey 12 check (2026-12-22): could a better luck model replace the extra checks? Reads saved round 4 to 8 study
results (no new runs). Rules, all top-down with the Meinshausen bar alpha*(N_j-1)/(N-1) and a kept box of size >= 5:
  kimes      Gaussian luck, spread (= 1 - Kimes's 2-means cluster index)          [Kimes et al. 2017, SHC2_2]
  onepeak    one-peak luck, spread                                                  [tests "not one peak", not "not one Gaussian"]
  flat       flat (uniform box) luck, spread
  kimes+one  both must pass
  round8     kimes + width (gap >= 1 + sqrt(8/d)) + lasting >= 0.7                 [our current rule]
Scores: share of empty data sets given any box; true boxes found (a kept half that matches a planted box at 90%).
   offline_nulls.py <result files...>"""
import json, math, sys
from collections import defaultdict

def keep(t, n, rule, d):
    bar = .05 * (t['size'] - 1) / (n - 1); p = t['p']
    if rule == 'kimes': return p[0][0] < bar
    if rule == 'onepeak': return p[2][0] < bar
    if rule == 'flat': return p[1][0] < bar
    if rule == 'kimes+one': return p[0][0] < bar and p[2][0] < bar
    if rule == 'round8': return p[0][0] < bar and t['raw'][2] >= math.log(1 + math.sqrt(8 / d))
    raise ValueError(rule)

def boxes(x, rule):
    T = {t['node']: t for t in x['tests']}; n = x['n']; found = []; todo = [2 * n - 2]
    while todo:
        t = T.get(todo.pop())
        if t is None or not keep(t, n, rule, x['d']): continue
        for i, (kid, size) in enumerate(zip(t['kids'], t['kid_sizes'])):
            if size >= 5 and (rule != 'round8' or t['lasts'][i] >= .7): found.append(t['is'][i])
            todo.append(kid)
    return found

RULES = ('kimes', 'onepeak', 'flat', 'kimes+one', 'round8')
if __name__ == '__main__':
    R = [x for f in sys.argv[1:] for x in json.load(open(f))]
    S = defaultdict(lambda: [0, 0, 0, 0])                                        # empty: with box, sets; planted: found, true
    for x in R:
        for r in RULES:
            b = boxes(x, r); k = (r, x['d'], 'empty' if not x['levels'] else 'planted')
            if not x['levels']: S[k][0] += bool(b); S[k][1] += 1
            else: S[k][2] += len({v for v in b if v is not None}); S[k][3] += len(x['truth'])
    ds = sorted({x['d'] for x in R})
    print('rule        ' + ''.join(f'| d={d}: empty false   true found ' for d in ds))
    for r in RULES:
        row = f'{r:11s} '
        for d in ds:
            e, p = S[(r, d, 'empty')], S[(r, d, 'planted')]
            row += f'| {e[0]:4d}/{e[1]:<4d} {100 * e[0] / max(e[1], 1):5.1f}%  {100 * p[2] / max(p[3], 1):5.1f}%      '
        print(row)
    by = defaultdict(lambda: [0, 0])
    for x in R:
        if not x['levels']:
            for r in ('kimes', 'onepeak'): by[(r, x['kind'])][0] += bool(boxes(x, r)); by[(r, x['kind'])][1] += 1
    print('\nempty shape: false rate kimes / onepeak')
    for kind in sorted({k for _, k in by}): print(f'  {kind:14s} {by[("kimes", kind)][0]:3d}/{by[("kimes", kind)][1]:<3d}  {by[("onepeak", kind)][0]:3d}/{by[("onepeak", kind)][1]}')
