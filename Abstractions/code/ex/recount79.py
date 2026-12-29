"""look79 read by the rule of card C42, section 4, written before the result.   recount79.py <look79k.json>"""
import json, sys, numpy as np
J = json.load(open(sys.argv[1])); WAYS = ('W0', 'W1', 'W2'); KINDS = ('steps', 'cat-bent', 'cat-overlap', 'cat-long', 'cat-skewed'); T = {}; g = np.random.default_rng(0)
for r in J['records']: q = T.setdefault((r['name'], r['i']), dict(k=r['k'])); q.setdefault(r['way'], []).append(r['ar']); q[r['way'] + '_best'] = r['best']; q.setdefault(r['way'] + '_g', []).append(r['groups']); q['cats'] = max(q.get('cats', -1), r['cats'])
full = {k: q for k, q in T.items() if all(w in q for w in WAYS)}; seeds = {len(q[w]) for q in full.values() for w in WAYS}; missing = [k for k in T if k not in full]
for q in full.values(): q.update({w: float(np.mean(q[w])) for w in WAYS})
def d(a, b, kinds=KINDS):
    """Mean of the kinds' means; the interval draws sets inside each kind."""
    V = [np.array([q[a] - q[b] for (f, _), q in full.items() if f == h]) for h in kinds]; b_ = np.mean([v[g.integers(0, len(v), (4000, len(v)))].mean(1) for v in V], 0); return float(np.mean([v.mean() for v in V])), *np.quantile(b_, [.025, .975])
say = lambda c: '%+.3f (%+.3f to %+.3f)' % tuple(c); m = lambda h, S: round(float(np.mean([q[h] for q in S])), 3)
print('sets', len(full), 'without all three ways', missing, '| seeds', seeds, '| errors', J['errors'], '| finished', J['finished'])
for f in KINDS:
    S = [q for (a, _), q in full.items() if a == f]; print(f'{f:12s}', len(S), {h: m(h, S) for h in (*WAYS, *(w + '_best' for w in WAYS))}, '| W1-W0', say(d('W1', 'W0', (f,))), '| W2-W0', say(d('W2', 'W0', (f,))))
S = [q for (a, _), q in full.items() if a == 'steps']; no = [q for q in S if q['cats'] == 0]; print('steps without category columns', len(no), 'largest change', max([abs(q['W1'] - q['W0']) for q in no] or [0]))
B = {'B1 steps W1-W0 at least .20': d('W1', 'W0', ('steps',))[0] >= .2, 'B2 steps W2-W0 at least .20': d('W2', 'W0', ('steps',))[0] >= .2, 'B3 steps W1 and W2 within .10': abs(d('W1', 'W2', ('steps',))[0]) < .1, 'B4 best answer not down by over .02 with W1': m('W1_best', S) - m('W0_best', S) >= -.02, 'B5 cat kinds W1-W0 at least .05': d('W1', 'W0', KINDS[1:])[0] >= .05}
for k, v in B.items(): print(k, bool(v))
print('B6 (strong lean) needs the lean of each set, not saved: read from the maker, seed 8904, separately')
a, b, c = d('W1', 'W0'), d('W2', 'W0'), d('W1', 'W2'); print('five kinds alike: W1-W0', say(a), '| W2-W0', say(b), '| W1-W2', say(c)); w = 'W1' if c[0] >= -.01 else 'W2'; ok = J['finished'] and not missing and J['errors'] == 0 and (a if w == 'W1' else b)[1] > 0
print('CHOSEN:', w if ok else 'none: W0 stays (or the run is not valid)')
