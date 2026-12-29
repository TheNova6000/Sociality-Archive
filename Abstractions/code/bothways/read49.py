"""Reads EX49 by the fixed marks of card C106.   read49.py <ex49.json>"""
import json, sys
import numpy as np

d = json.load(open(sys.argv[1], encoding='utf-8')); g = np.random.default_rng(0); R = d['rows']; ARMS = list(R[0]['arms']); n = d['sets']
kinds = list(dict.fromkeys(r['kind'] for r in sorted(R, key=lambda r: -r['levels']))); L = [k for k in kinds if any(r['kind'] == k and r['levels'] for r in R)]; E = [k for k in kinds if k not in L]
of = lambda k, a: [r['arms'][a] for r in R if r['kind'] == k]
print(n, 'sets of each kind, seed', d['seed'], f"{d['seconds']:.0f} s", d['versions'])
print('\nmean fit slow / fast, and groups in the tree (a perfect tree: 12 to 16)\n' + ' ' * 9 + ''.join(f'{a:>21}' for a in ARMS))
for k in L: print(f'{k:9}' + ''.join(f"{np.mean([x['fit'][0] for x in of(k, a)]):8.2f} /{np.mean([x['fit'][-1] for x in of(k, a)]):5.2f}{np.mean([x['groups'] for x in of(k, a)]):6.1f}" for a in ARMS))
print('\nno groups inside: sets with invented groups; middle height of the first cut')
for k in E: print(f'{k:9}' + ''.join(f"{sum(x['groups'] > 0 for x in of(k, a)):>12}" + (f"{np.median([x['first'] for x in of(k, a)]):9.2f}" if a != 'ONCE' else ' ' * 9) for a in ARMS))
def minus(a, b, ks, level):
    """level 0: big groups, 1: small groups"""
    x = [np.array([p['fit'][level] - q['fit'][level] for p, q in zip(of(k, a), of(k, b))]) for k in ks]; draws = [np.mean([g.choice(v, len(v)).mean() for v in x]) for _ in range(5000)]
    return np.mean([v.mean() for v in x]), *np.percentile(draws, [2.5, 97.5])
L = [k for k in L if k != 'drift']; O = [k for k in L if k.startswith('once')]; Q = [k for k in L if k not in O]; F = '%+.3f (%+.3f to %+.3f)'
for a, b in (('ENTRY', 'BEST'), ('ENTRY', 'ONCE')): print(f'{a} minus {b}: ' + '; '.join(f'{n} {F % minus(a, b, ks, l)}' for n, ks, l in (('one visit, big', O, 0), ('one visit, small', O, 1), ('older kinds, big', Q, 0), ('older kinds, small', Q, 1))))
extra = {a: sum(x['groups'] > 2 for x in of('drift', a)) for a in ARMS}; print('drift: sets with more than the two true boxes', extra)
if n < 40: print('\nTRIAL: no verdict')
else:
    five = ['white', 'memory', 'walk', 'wave', 'trend']; bad = {k: sum(x['groups'] > 0 for x in of(k, 'ENTRY')) for k in five}; small = minus('ENTRY', 'BEST', O, 1)[1]; e0, e1 = minus('ENTRY', 'BEST', Q, 0)[1], minus('ENTRY', 'BEST', Q, 1)[1]; boxes = np.mean([np.mean([x['groups'] for x in of(k, 'ENTRY')]) for k in L]); say = lambda ok: 'PASSED' if ok else 'NOT PASSED'
    print('\nW1', bad, 'drift', extra['ENTRY'], say(max(*bad.values(), extra['ENTRY']) <= 4)); print('W2 small, lower end', f'{small:+.3f}', say(small > 0)); print('W3 older kinds, lower ends', f'{e0:+.3f} {e1:+.3f}', say(min(e0, e1) > -.01)); print('W4 boxes on average', f'{boxes:.1f}', say(boxes <= 18))
