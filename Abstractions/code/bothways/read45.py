"""Reads EX45 by the fixed marks of card C100.   read45.py <ex45.json>"""
import json, sys
import numpy as np
d = json.load(open(sys.argv[1], encoding='utf-8')); g = np.random.default_rng(0); P = [r for r in d['rows'] if not r['copy']]; C = [r for r in d['rows'] if r['copy']]
print(len(P), 'people,', len(C), 'copies, seed', d['seed'], f"{d['seconds']:.0f} s", d['versions'])
print('\nset      person rows act | ONCE boxes  fit  ari | OWN boxes  fit  ari first | KNOWN ari | BIC boxes ari')
for r in sorted(P, key=lambda r: (r['set'], r['person'])): a, b, k = (r['arms'][x] for x in ('ONCE', 'OWN', 'KNOWN')); print(f"{r['set']:9}{r['person']:5}{r['rows']:6}{a['activities']:4} | {a['groups']:8}{a['fit']:6.2f}{a['ari']:6.2f} | {b['groups']:7}{b['fit']:6.2f}{b['ari']:6.2f}{b['first']:6.2f} | {k['ari']:.2f} | {r['arms']['BIC']['groups']} {r['arms']['BIC']['ari']:.2f}")
bad = {a: sum(r['arms'][a]['groups'] > 0 for r in C) for a in ('ONCE', 'OWN', 'BIC')}; print('\ncopies with invented groups', bad, 'highest first cut', max((r['arms']['OWN']['first'] or 0) for r in C))
def minus(what, rival):
    x = [np.array([r['arms']['OWN'][what] - r['arms'][rival][what] for r in P if r['set'] == s]) for s in sorted({r['set'] for r in P})]; draws = [np.concatenate([g.choice(v, len(v)) for v in x]).mean() for _ in range(5000)]; return np.concatenate(x).mean(), *np.percentile(draws, [2.5, 97.5])
f, a = minus('fit', 'ONCE'), minus('ari', 'KNOWN'); boxes = np.mean([r['arms']['OWN']['groups'] for r in P]); print('fit OWN minus ONCE %+.3f (%+.3f to %+.3f)' % f); print('ari OWN minus KNOWN %+.3f (%+.3f to %+.3f)' % a); print('beside the marks: ari OWN minus ONCE %+.3f (%+.3f to %+.3f)' % minus('ari', 'ONCE'), '; OWN minus BIC %+.3f (%+.3f to %+.3f)' % minus('ari', 'BIC')); print('means: ' + ', '.join(f"{x} fit {np.mean([r['arms'][x]['fit'] for r in P]):.2f} ari {np.mean([r['arms'][x]['ari'] for r in P]):.2f} boxes {np.mean([r['arms'][x]['groups'] for r in P]):.1f}" for x in ('ONCE', 'OWN', 'KNOWN', 'BIC')))
if d['trial']: print('\nTRIAL: no verdict')
else:
    say = lambda ok: 'PASSED' if ok else 'NOT PASSED'; assert len(P) == 16 and len(C) == 80
    print('\nR1', bad['OWN'], 'of 80', say(bad['OWN'] <= 8)); print('R2 lower end', f'{f[1]:+.3f}', say(f[1] > -.03)); print('R3 boxes', f'{boxes:.1f}', say(boxes <= 40)); print('R4 lower end', f'{a[1]:+.3f}', say(a[1] > -.05))
