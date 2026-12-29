"""Reads EX40 by the fixed marks of card C92.   read40.py <ex40.json>"""
import json, sys
import numpy as np
from collections import defaultdict

d = json.load(open(sys.argv[1], encoding='utf-8')); by = defaultdict(list); g = np.random.default_rng(0)
for r in d['rows']: by[r['kind']].append(r)
ARMS = list(d['rows'][0]['arms']); L = [k for k in by if by[k][0]['visits']]; E = [k for k in by if not by[k][0]['visits']]
print(d['sets'], 'sets of each kind, seed', d['seed'], f"{d['seconds']:.0f} s", d['versions'])
print('\nboth levels found (fit .9 or more), and mean fit slow / fast\n' + ' ' * 8 + ''.join(f'{a:>20}' for a in ARMS))
for k in sorted(L, key=str):
    print(f'{k:8}' + ''.join(f"{sum(min(r['arms'][a]['fit']) >= .9 for r in by[k]):>5} {np.mean([r['arms'][a]['fit'][0] for r in by[k]]):6.2f} /{np.mean([r['arms'][a]['fit'][1] for r in by[k]]):5.2f}" for a in ARMS))
print('\nsets without groups in which groups were invented')
for k in E: print(f'{k:8}' + ''.join(f"{sum(r['arms'][a]['groups'] > 0 for r in by[k]):>20}" for a in ARMS))
fast = {a: np.array([r['arms'][a]['fit'][1] for k in L for r in by[k]]) for a in ARMS}; kind = np.array([k for k in L for _ in by[k]])
def gain(b):
    x = fast['AHEAD'] - fast[b]; draws = [np.mean([x[g.choice(np.flatnonzero(kind == k), (kind == k).sum())].mean() for k in L]) for _ in range(5000)]
    return x.mean(), *np.percentile(draws, [2.5, 97.5])
rival = max(('ONCE', 'SMOOTH'), key=lambda a: fast[a].mean())
print('\nfast states, AHEAD minus the other arm (95%)')
for a in ARMS[1:]: print(f'{a:8} {"%+.3f (%+.3f to %+.3f)" % gain(a)}')
if d['sets'] < 40: print('\nTRIAL: no verdict')
else:
    x8 = sum(min(r['arms']['AHEAD']['fit']) >= .9 for r in by['x8']); bad = {k: sum(r['arms']['AHEAD']['groups'] > 0 for r in by[k]) for k in E}
    print('\nA1', x8, 'of 40:', 'PASSED' if x8 >= 32 else 'NOT PASSED'); print('A2', bad, 'PASSED' if max(bad.values()) <= 4 else 'NOT PASSED'); print('A3 against', rival, 'PASSED' if gain(rival)[1] > 0 else 'NOT PASSED')
