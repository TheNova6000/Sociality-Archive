"""EX18's small test read by rules fixed before the run (log, EX18).   recount18.py <ex18-0.json> <ex18-1.json> <ex15 table> <ex16 table> <ex18m-0.npz> <ex18m-1.npz>
Every pick is looked up again in the tables; who practised on what is checked; no decision unless both halves are finished, at scale 1, with exactly the planned 960 sets."""
import json, sys, numpy as np
SHAPES = ('gauss', 'many', 'highdim', 'tails', 'boxes', 'rings', 'curves', 'scene', 'warp', 'dense'); TAB = ('bent', 'overlap', 'long', 'skewed', 'steps'); LIKE = {'lone': ('tails', 'skewed'), 'thin': ('rings', 'curves', 'scene'), 'swarm': ('many',)}; H = ('A', 'B', 'C', 'Cs', 'BD', 'D', 'E')
J = [json.load(open(f)) for f in sys.argv[1:3]]; R = [r for j in J for r in j['records']]; T = {}
for p in sys.argv[3:]:
    Z = np.load(p); at = np.r_[0, np.cumsum(Z['rows'])]; v, a = Z['ar'], Z['names']
    for i, s in enumerate(Z['sets']):
        q, f, no = s.split('|')[:3]
        if q == 'T': T[f, int(no)] = dict(zip(a[at[i]:at[i + 1]].tolist(), v[at[i]:at[i + 1]].tolist()))
bad = sum(abs(T[r['name'], r['i']][r[h + '_chosen']] - r[h]) > 1e-4 for r in R for h in H) + sum(abs(max(T[r['name'], r['i']].values()) - r['best']) > 1e-4 for r in R); leak = []
for j in J:
    for q, (n, L) in j['used'].items():
        away, h = q.split(' '); away = set(away.split('+')); want = set(SHAPES) | (set(TAB) if h in ('BD', 'D', 'E') else set()) | ({f for f in LIKE if not set(LIKE[f]) & away} if h == 'E' else set())
        if set(L) != want - away: leak.append(q)
why = [t for t, q in (('not finished', all(j['finished'] for j in J)), ('not at scale 1', all(j['scale'] >= 1 and j['trees'] == 100 for j in J)), ('not the planned 960 sets', sorted((r['name'], r['i']) for r in R) == sorted((f, i) for f in (*SHAPES, *TAB, 'drops') for i in range(60))), ('a judge practised on the wrong kinds: ' + ', '.join(leak), not leak), (f'{bad} picks differ from the tables', not bad)) if not q]
def d(a, b, S=None): S = R if S is None else S; v = np.array([r[a] - r[b] for r in S]); q = v[np.random.default_rng(0).integers(0, len(v), (4000, len(v)))].mean(1); return v.mean(), *np.quantile(q, [.025, .975])
say = lambda c: '%+.3f (%+.3f to %+.3f)' % c; part = lambda w: [r for r in R if r['name'] in w]; G = {'shapes': part(SHAPES), 'tables': part(TAB), 'drops': part(('drops',)), 'all': R}
for t, S in G.items(): print(f'{t:7s} {len(S):4d}', *(f'{h} {np.mean([r[h] for r in S]):.3f}' for h in (*H, 'hdb', 'best')), '\n        against A:', *(f'{h} {say(d(h, "A", S))}' for h in H[1:]))
for f in (*SHAPES, *TAB, 'drops'): print(f'  {f:8s}', *(f'{h} {np.mean([r[h] for r in part((f,))]):.2f}' for h in (*H, 'best')))
def loss(h, S, w):
    k = [r['k'][0] for r in S]; m = np.array([r[h + '_groups'] > q if w == 'many' else r[h + '_groups'] == 1 < q for r, q in zip(S, k)]); return sum((r['best'] - r[h]) * x for r, x in zip(S, m)) / len(S)
for h in H: S = [r for r in G['all'] if r['k'][0] == 1]; print(f'  {h:3s} loss by too many groups {loss(h, R, "many"):.3f}, by "one group" {loss(h, R, "one"):.3f} | single groups split: all {np.mean([r[h + "_groups"] > 1 for r in S]):.2f}, drops {np.mean([r[h + "_groups"] > 1 for r in S if r["name"] == "drops"]):.2f}')
o = [r for r in R if r['name'] in ('many', 'gauss', *TAB)]; thin = part(('rings', 'curves')); a = d('D', 'A', G['drops'])[0]; b = d('E', 'A', G['drops'])[0]; rest = [r for r in R if r['name'] != 'drops']; print('\nJ1 D-A on tables', say(d('D', 'A', G['tables'])), '| asked +.07 to +.14 |', .07 <= d('D', 'A', G['tables'])[0] <= .14)
print('J2 C-Cs, all', say(d('C', 'Cs')), '| many, gauss, tables', say(d('C', 'Cs', o)), '| rings, curves', say(d('C', 'Cs', thin)), '|', d('C', 'Cs')[1] > 0); print(f'J3 drops: D-A {a:+.3f}, E-A {b:+.3f} |', a < 0 and b >= a / 2); print('J4 E-A on shapes', say(d('E', 'A', G['shapes'])), '|', -.01 <= d('E', 'A', G['shapes'])[0] <= .02); print(f"J5 loss by too many groups, C {loss('C', R, 'many'):.3f} against B {loss('B', R, 'many'):.3f} |", loss('C', R, 'many') < loss('B', R, 'many'))
if why: print('\nNOT VALID, no decision:', '; '.join(why))
else:
    c = d('C', 'Cs')[1] > 0; base = 'D' if c else 'BD'; print('\nTO THE LONG RUN: B', d('B', 'A')[2] >= 0, '| tables in practice', d(base, 'A')[2] >= 0, '| C', c, '| E', d('E', 'D', G['drops'])[0] > 0 and d('E', 'D', rest)[0] >= -.01, '(E minus D: drops', say(d('E', 'D', G['drops'])) + ', elsewhere', say(d('E', 'D', rest)) + ') | never a pass')
