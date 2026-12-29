"""Second reading of look43: other prices for the place, each from a formula, none fitted.   look43b.py <look43.json>
now     (parts-1) x columns x half log2 n
size    half log2 of the items of ONE part (n/k), not of the whole box
bayes   half log2(e F) for each number of the place; F = gain / (its share by pure chance): far places cost more, near ones less (empirical Bayes)"""
import json, math, sys
import numpy as np
R = json.load(open(sys.argv[1]))['rows']; kinds = ['easy', 'medium', 'hard', 'easy2', 'medium2', 'hard2']; E = ['white', 'memory', 'walk', 'wave', 'trend', 'bursts']
def h(p, n, how):
    if not p: return 0
    free = p['place'] / (.5 * math.log2(n)); half = .5 * math.log2(math.e)
    place = dict(now=p['place'], size=free * .5 * math.log2(n / p['k']), bayes=free * .5 * math.log2(math.e * max(1, p['gain'] / (half * free))))[how]
    return p['gain'] / (p['names'] + place)
print('share of true slow boxes above 1, Ward pulled back at the true number' + '; then empty sets of 40 with any division above 1')
print(' ' * 7 + ''.join(f'{k:>9}' for k in kinds + E))
for how in ('now', 'size', 'bayes'): print(f'{how:7}' + ''.join(f"{np.mean([h(b['ward_pulled']['parts'], b['n'], how) > 1 for r in R if r['kind'] == k for b in r['boxes']]):9.2f}" for k in kinds) + ''.join(f"{sum(any(h(p, 1200, how) > 1 for p in r['empty']) for r in R if r['kind'] == k):9}" for k in E))
