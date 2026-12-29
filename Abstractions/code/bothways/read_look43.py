"""Reads look43: at which step are the small groups lost?   read_look43.py <look43.json>"""
import collections, json, sys
import numpy as np
R = json.load(open(sys.argv[1]))['rows']; kinds = [k for k in ('easy', 'medium', 'hard', 'easy2', 'medium2', 'hard2')]
H = lambda x: x['parts']['h'] if x['parts'] else 0.
def step(b):
    if b['divide']['parts']: return 'found' if b['divide']['parts']['k'] >= b['k'] else 'too few parts'
    if H(b['true']) <= 1 and H(b['true_pulled']) <= 1: return 'equation'
    return 'pulling' if H(b['true']) > 1 >= H(b['true_pulled']) else 'start'
print(f"{'kind':9}{'boxes':>6}" + ''.join(f'{s:>15}' for s in ('found', 'too few parts', 'equation', 'start', 'pulling')) + '   median true: h, gain, names, place, items | wrong names ward, pulled, h pulled')
for k in kinds:
    b = [x for r in R if r['kind'] == k for x in r['boxes']]; c = collections.Counter(map(step, b)); m = lambda f: np.median([f(x) for x in b])
    print(f'{k:9}{len(b):6}' + ''.join(f'{c[s]:15}' for s in ('found', 'too few parts', 'equation', 'start', 'pulling')) + '   ' + ' '.join(f"{m(lambda x: x['true']['parts'][q] if x['true']['parts'] else 0):.2f}" for q in ('h', 'gain', 'names', 'place')) + f" {m(lambda x: x['n']):.0f} | {m(lambda x: x['ward']['wrong']):.3f} {m(lambda x: 1 if x['ward_pulled']['wrong'] is None else x['ward_pulled']['wrong']):.3f} {m(lambda x: H(x['ward_pulled'])):.2f}")
print('\nshare of the true slow boxes above 1 if the place cost is multiplied by f (true names / Ward pulled back), and empty sets with any division above 1')
def h(p, f): return p['gain'] / (p['names'] + f * p['place']) if p and p['names'] + f * p['place'] > 0 else 0
E = ['white', 'memory', 'walk', 'wave', 'trend', 'bursts']; print('f    ' + ''.join(f'{k:>12}' for k in kinds) + ' |' + ''.join(f'{k:>8}' for k in E))
for f in (1, .9, .8, .7, .6, .5, .25, 0):
    print(f'{f:<5}' + ''.join(f"{np.mean([h(b['true']['parts'], f) > 1 for r in R if r['kind'] == k for b in r['boxes']]):6.2f}/{np.mean([h(b['ward_pulled']['parts'], f) > 1 for r in R if r['kind'] == k for b in r['boxes']]):.2f} " for k in kinds) + ' |' + ''.join(f"{sum(any(h(p, f) > 1 for p in r['empty']) for r in R if r['kind'] == k):8}" for k in E))
print('\nby number of items in the slow box (all kinds): share found');
b = [x for r in R for x in r['boxes']]
for lo, hi in ((0, 200), (200, 300), (300, 400), (400, 500), (500, 1200)): q = [x for x in b if lo <= x['n'] < hi]; print(lo, hi, len(q), 'true above 1:', round(np.mean([H(x['true']) > 1 for x in q]), 2), 'found:', round(np.mean([step(x) == 'found' for x in q]), 2))
