"""Reads EX46 by the fixed marks of card C101.   read46.py <ex46.json>"""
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
def minus(a, b, ks):
    x = [np.array([p['fit'][1] - q['fit'][1] for p, q in zip(of(k, a), of(k, b))]) for k in ks]; draws = [np.mean([g.choice(v, len(v)).mean() for v in x]) for _ in range(5000)]
    return np.mean([v.mean() for v in x]), *np.percentile(draws, [2.5, 97.5])
U = [k for k in L if k.startswith('wide')]; Q = [k for k in L if k not in U]
print('\nfit of the fast states, difference (95%)')
for a, b in (('WIDE', 'OWN'), ('GAIN', 'OWN'), ('WIDE', 'ONCE')): print(f'{a} minus {b}: unequal {"%+.3f (%+.3f to %+.3f)" % minus(a, b, U)}, equal {"%+.3f (%+.3f to %+.3f)" % minus(a, b, Q)}')
if n < 40: print('\nTRIAL: no verdict')
else:
    five = ['white', 'memory', 'walk', 'wave', 'trend']; bad = {k: sum(x['groups'] > 0 for x in of(k, 'WIDE')) for k in five}; up, low = minus('WIDE', 'OWN', U)[1], minus('WIDE', 'OWN', Q)[1]; boxes = np.mean([np.mean([x['groups'] for x in of(k, 'WIDE')]) for k in L]); say = lambda ok: 'PASSED' if ok else 'NOT PASSED'
    print('\nS1', bad, say(max(bad.values()) <= 4)); print('S2 lower end', f'{up:+.3f}', say(up > 0)); print('S3 lower end', f'{low:+.3f}', say(low > -.02)); print('S4 boxes on average', f'{boxes:.1f}', say(boxes <= 18))
