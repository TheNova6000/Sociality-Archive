"""Reads EX41 by the fixed marks of card C93.   read41.py <ex41.json>"""
import json, sys
import numpy as np

d = json.load(open(sys.argv[1], encoding='utf-8')); g = np.random.default_rng(0); R = d['rows']; ARMS = list(R[0]['arms']); n = d['sets']
kinds = list(dict.fromkeys(r['kind'] for r in sorted(R, key=lambda r: -r['levels']))); L = [k for k in kinds if any(r['kind'] == k and r['levels'] for r in R)]; E = [k for k in kinds if k not in L]; of = lambda k: [r for r in R if r['kind'] == k]
print(n, 'sets of each kind, seed', d['seed'], f"{d['seconds']:.0f} s", d['versions'])
print('\nmean fit slow / fast, and sets with both at .9 or more\n' + ' ' * 9 + ''.join(f'{a:>20}' for a in ARMS))
for k in L: print(f'{k:9}' + ''.join(f"{np.mean([r['arms'][a]['fit'][0] for r in of(k)]):9.2f} /{np.mean([r['arms'][a]['fit'][1] for r in of(k)]):5.2f}{sum(min(r['arms'][a]['fit']) >= .9 for r in of(k)):>4}" for a in ARMS))
print('\nno groups inside: sets with invented groups, and how many groups on average')
for k in E: print(f'{k:9}' + ''.join(f"{sum(r['arms'][a]['groups'] > 0 for r in of(k)):>12}{np.mean([r['arms'][a]['groups'] for r in of(k)]):8.1f}" for a in ARMS), f"   jump of the ends {np.mean([r['ends'] for r in of(k)]):.4f}")
print('\ngroups in the tree on average where there are levels (true: 16), described only')
for k in L: print(f'{k:9}' + ''.join(f"{np.mean([r['arms'][a]['groups'] for r in of(k)]):>20.1f}" for a in ARMS))
def minus(a, b):
    x = {k: np.array([r['arms'][a]['fit'][1] - r['arms'][b]['fit'][1] for r in of(k)]) for k in L}; draws = [np.mean([g.choice(v, len(v)).mean() for v in x.values()]) for _ in range(5000)]
    return np.mean([v.mean() for v in x.values()]), *np.percentile(draws, [2.5, 97.5])
print('\nfit of the fast states, difference (95%)')
for a, b in (('WAVES', 'ONCE'), ('WAVES', 'BELL'), ('STEP', 'ONCE'), ('WAVES', 'STEP')): print(f'{a} minus {b}: {"%+.3f (%+.3f to %+.3f)" % minus(a, b)}')
if n < 40: print('\nTRIAL: no verdict')
else:
    four = ['white', 'memory', 'walk', 'wave']; bad = {a: {k: sum(r['arms'][a]['groups'] > 0 for r in of(k)) for k in four} for a in ARMS}; low = minus('WAVES', 'ONCE')[1]
    print('\nB1', bad['WAVES'], 'PASSED' if max(bad['WAVES'].values()) <= 4 else 'NOT PASSED'); print('B2 lower end', f'{low:+.3f}', 'PASSED' if low > -.03 else 'NOT PASSED'); print('B3', bad['ONCE'], 'PASSED' if sum(v >= 12 for v in bad['ONCE'].values()) >= 2 else 'NOT PASSED')
