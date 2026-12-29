"""Reads look46.   read_look46.py <look46.json>"""
import json, sys
import numpy as np
R = json.load(open(sys.argv[1]))['rows']; m = lambda v: float(np.mean(v)) if len(v) else float('nan'); ok = lambda c, w: c[w] and c[w]['bits']
print('top of the ladder, exactly 3 parts asked: share of the slow states torn | bits saved | misplaced items by width of their state (tight, middle, wide)')
for kind in ('wide', 'wide1', 'wide2', 'medium', 'hard'):
    S = [r for r in R if r['kind'] == kind]; print(f"{kind:8} true names save {m([r['truth'][0] for r in S]):6.0f}", end='')
    for w in ('ward', 'common', 'own'): C = [r['cuts'][1] for r in S if ok(r['cuts'][1], w)]; print(f" | {w}: torn {m([c[w]['torn'] for c in C]):.3f} bits {m([c[w]['bits'][0] for c in C]):6.0f} who {np.sum([c[w]['who'] for c in C], 0).tolist()}", end='')
    print()
def chosen(r, way):
    """the first number of parts that pays: what the ladder takes. way 'best' = the shorter of the two at every number"""
    for c in r['cuts']:
        o = [(c[w]['bits'][0], w) for w in (('common', 'own') if way == 'best' else (way,)) if ok(c, w)]
        if o and max(o)[0] > 0: return c[max(o)[1]], max(o)[1]
    return None, None
print('\nwhat the ladder takes first: parts, torn, sets with more than 10% torn')
for kind in ('wide', 'wide1', 'wide2', 'medium', 'hard'):
    for way in ('common', 'own', 'best'):
        c = [chosen(r, way) for r in R if r['kind'] == kind]; t = [x[0]['torn'] for x in c if x[0]]; print(f"{kind:8}{way:8} divided {len(t):3}  parts {m([x[0]['k'] for x in c if x[0]]):.1f}  torn {m(t):.3f}  over 10%: {sum(v > .1 for v in t):2}" + (f"  took own in {sum(x[1] == 'own' for x in c)}" if way == 'best' else ''))
print('\nempty sets divided, of 40, and highest height')
for kind in ('white', 'memory', 'walk', 'wave', 'trend', 'bursts'):
    S = [r for r in R if r['kind'] == kind]; print(f'{kind:8}' + ''.join(f"  {way}: {sum(chosen(r, way)[0] is not None for r in S):2} ({max(c[w]['bits'][1] for r in S for c in r['cuts'] for w in (('common', 'own') if way == 'best' else (way,)) if ok(c, w)):.2f})" for way in ('common', 'own', 'best')))
