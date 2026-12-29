"""Third reading: the place cost by simple bookkeeping. Divided: every part writes its middle with half log2 of ITS items; whole: one middle with half log2 n.
place = d/2 (sum of log2 n_i - log2 n).   Sizes were not saved, so equal parts are assumed: the largest this cost can be, heights are lower limits.   look43c.py <look43.json>"""
import json, math, sys
import numpy as np
R = json.load(open(sys.argv[1]))['rows']
def h(p, n):
    if not p: return 0
    d = p['place'] / (.5 * math.log2(n)) / (p['k'] - 1); return p['gain'] / (p['names'] + d / 2 * (p['k'] * math.log2(n / p['k']) - math.log2(n)))
for k in ('easy', 'medium', 'hard', 'easy2', 'medium2', 'hard2'):
    b = [b for r in R if r['kind'] == k for b in r['boxes']]; print(f"{k:8} true names above 1 {np.mean([h(x['true']['parts'], x['n']) > 1 for x in b]):.2f}, Ward pulled back {np.mean([h(x['ward_pulled']['parts'], x['n']) > 1 for x in b]):.2f}")
for k in ('white', 'memory', 'walk', 'wave', 'trend', 'bursts'):
    t = [max(h(p, 1200) for p in r['empty']) for r in R if r['kind'] == k]; print(f'{k:8} above 1: {sum(x > 1 for x in t)} of {len(t)}, highest {max(t):.2f}, middle {np.median(t):.2f}')
