"""Reads EX50 by the fixed marks of card C105.   read50.py <ex50.json>"""
import json, sys
import numpy as np
d = json.load(open(sys.argv[1], encoding='utf-8')); g = np.random.default_rng(0); P = [r for r in d['rows'] if not r['copy']]; C = [r for r in d['rows'] if r['copy']]; ARMS = list(P[0]['arms']); H = [a for a in ARMS if a.startswith('HMM')]; sets = sorted({r['set'] for r in P})
print(len(P), 'people,', len(C), 'copies, seed', d['seed'], f"{d['seconds']:.0f} s", d['versions']); of = lambda a, w, s=None: np.array([r['arms'][a][w] for r in P if s in (None, r['set'])])
print(f"\n{'':16}{'agreement':>10}" + ''.join(f'{s:>9}' for s in sets) + f"{'fit':>7}{'groups':>8}{'not divided':>13}{'invented in copies':>20}{'seconds':>9}")
for a in ARMS: print(f"{a:16}{of(a, 'ari').mean():10.3f}" + ''.join(f"{of(a, 'ari', s).mean():9.3f}" for s in sets) + f"{of(a, 'fit').mean():7.3f}{of(a, 'groups').mean():8.1f}{(of(a, 'groups') == 0).sum():13}" + (f"{sum(r['arms'][a]['groups'] > 0 for r in C):>13} of {len(C):<4}" if a in C[0]['arms'] else ' ' * 20) + f"{of(a, 'seconds').mean():9.1f}")
def minus(a, b):
    x = [of(a, 'ari', s) - of(b, 'ari', s) for s in sets]; draws = [np.concatenate([g.choice(v, len(v)) for v in x]).mean() for _ in range(5000)]; v = np.concatenate(x); return v.mean(), *np.percentile(draws, [2.5, 97.5]), int((v > 0).sum())
rival = max(H, key=lambda a: of(a, 'ari').mean()); print('\nbest of the four hidden Markov models:', rival); R = {b: minus('BEST', b) for b in (rival, 'KNOWN', 'ONCE')}
for b, v in R.items(): print(f'BEST minus {b}: %+.3f (%+.3f to %+.3f), better for %d of {len(P)}' % v)
print('first cut: people', sorted(of('BEST', 'first').tolist())[:3], '... copies highest', max(r['arms']['BEST']['first'] for r in C))
if d['trial']: print('\nTRIAL: no verdict')
else:
    say = lambda ok: 'PASSED' if ok else 'NOT PASSED'; bad = sum(r['arms']['BEST']['groups'] > 0 for r in C); assert len(P) == 38 and len(C) == 76
    print('\nV1', bad, 'of 76', say(bad <= 7)); print('V2 lower end', f'{R[rival][1]:+.3f}', say(R[rival][1] > -.05)); print('V3 lower end', f"{R['KNOWN'][1]:+.3f}", say(R['KNOWN'][1] > -.05)); print('V4 boxes', f"{of('BEST', 'groups').mean():.1f}", say(of('BEST', 'groups').mean() <= 40))
