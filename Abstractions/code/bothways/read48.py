"""Reads EX48 by the fixed marks of card C103.   read48.py <ex48.json>"""
import json, sys
import numpy as np

d = json.load(open(sys.argv[1], encoding='utf-8')); g = np.random.default_rng(0); R = d['rows']; ARMS = list(R[0]['arms']); n = d['sets']
kinds = list(dict.fromkeys(r['kind'] for r in sorted(R, key=lambda r: -r['levels']))); L = [k for k in kinds if any(r['kind'] == k and r['levels'] for r in R)]; E = [k for k in kinds if k not in L]
of = lambda k, a: [r['arms'][a] for r in R if r['kind'] == k]
print(n, 'sets of each kind, seed', d['seed'], f"{d['seconds']:.0f} s", d['versions'])
print('\nmean fit slow / fast, and groups in the tree (a perfect tree: 12 to 16)\n' + ' ' * 9 + ''.join(f'{a:>21}' for a in ARMS))
for k in L: print(f'{k:9}' + ''.join(f"{np.mean([x['fit'][0] for x in of(k, a)]):8.2f} /{np.mean([x['fit'][1] for x in of(k, a)]):5.2f}{np.mean([x['groups'] for x in of(k, a)]):6.1f}" for a in ARMS))
print('\nno groups inside: sets with invented groups; middle height of the first cut')
for k in E: print(f'{k:9}' + ''.join(f"{sum(x['groups'] > 0 for x in of(k, a)):>12}" + (f"{np.median([x['first'] for x in of(k, a)]):9.2f}" if a != 'ONCE' else ' ' * 9) for a in ARMS))
def minus(a, b, ks, level):
    """level 0: big groups, 1: small groups"""
    x = [np.array([p['fit'][level] - q['fit'][level] for p, q in zip(of(k, a), of(k, b))]) for k in ks]; draws = [np.mean([g.choice(v, len(v)).mean() for v in x]) for _ in range(5000)]
    return np.mean([v.mean() for v in x]), *np.percentile(draws, [2.5, 97.5])
U = [k for k in L if k.startswith('wide')]; Q = [k for k in L if k not in U]; F = '%+.3f (%+.3f to %+.3f)'
for a, b in (('BEST', 'OWN'), ('WIDE', 'OWN'), ('BEST', 'WIDE'), ('BEST', 'ONCE')): print(f'{a} minus {b}: ' + '; '.join(f'{n} {F % minus(a, b, ks, l)}' for n, ks, l in (('unequal, big', U, 0), ('unequal, small', U, 1), ('equal, big', Q, 0), ('equal, small', Q, 1))))
if n < 40: print('\nTRIAL: no verdict')
else:
    five = ['white', 'memory', 'walk', 'wave', 'trend']; bad = {k: sum(x['groups'] > 0 for x in of(k, 'BEST')) for k in five}; big, small, e0, e1 = (minus('BEST', 'OWN', ks, l)[1] for ks, l in ((U, 0), (U, 1), (Q, 0), (Q, 1))); say = lambda ok: 'PASSED' if ok else 'NOT PASSED'
    print('\nT1', bad, say(max(bad.values()) <= 4)); print('T2 big, lower end', f'{big:+.3f}', say(big > -.01)); print('T3 small, lower end', f'{small:+.3f}', say(small > 0)); print('T4 equal kinds, lower ends', f'{e0:+.3f} {e1:+.3f}', say(min(e0, e1) > -.02))
