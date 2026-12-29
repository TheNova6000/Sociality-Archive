"""Reader of EX38: the four marks of card C81."""
import json, numpy as np
R = json.load(open('results/ex38/kaggle-ex38.json')); S = lambda w, n=None: [r for r in R if r['what'] == w and (n is None or r['name'] == n)]; g = np.random.default_rng(1)
inv = lambda q, v: sum(r[v]['groups'] > 0 for r in q); climbed = lambda q, v: sum(min(r[v]['fit']) >= .9 for r in q); mean = lambda q, v: ', '.join(f'{x:.2f}' for x in np.mean([r[v]['fit'] for r in q], 0))
print('| Steps | climbed old | new | fit old | fit new | pieces old | new |\n|---|---|---|---|---|---|---|')
for w in ('numbers', 'words'):
    for s in range(1, 5): q = S(w, s); print(f"| {w}, step {s} | {climbed(q, 'old')} of {len(q)} | {climbed(q, 'new')} of {len(q)} | {mean(q, 'old')} | {mean(q, 'new')} | {np.mean([r['old']['pieces'] for r in q]):.0%} | {np.mean([r['new']['pieces'] for r in q]):.0%} |")
def gain(s): d = np.array([r['new']['fit'][-1] - r['old']['fit'][-1] for r in S('numbers', s)]); b = d[g.integers(0, len(d), (4000, len(d)))].mean(1); return d.mean(), *np.quantile(b, [.025, .975])
G = {s: gain(s) for s in (3, 4)}; print('\nsmallest groups in numbers, new minus old:', {s: '%+.3f (%+.3f to %+.3f)' % v for s, v in G.items()})
print('\ninvented | old | new'); shapes = list(dict.fromkeys(r['name'] for r in S('shape'))); kinds = list(dict.fromkeys(r['name'] for r in S('nothing')))
for w, L in (('shape', shapes), ('nothing', kinds)): [print(f"  {n}: {inv(S(w, n), 'old')} | {inv(S(w, n), 'new')} of {len(S(w, n))}") for n in L]
z = {w: inv(S(w, 0), 'new') for w in ('numbers', 'words')}; print('  step 0:', {w: (inv(S(w, 0), 'old'), z[w]) for w in z}); a, b = inv(S('shape'), 'new'), inv(S('nothing'), 'new'); print('  shapes', a, 'of 120; empty sets of the five kinds', b, 'of 100')
print('\n| Real data | fit old | new | pieces old | new | finest old | new | Rand old | new |\n|---|---|---|---|---|---|---|---|---|'); ok = {'kind': [], 'table': []}
for w in ok:
    for n in dict.fromkeys(r['name'] for r in S(w)):
        q = S(w, n); m = lambda v, k: np.mean([r[v][k] for r in q]); f = lambda v: np.mean([r[v]['fit'][-1] for r in q]); ok[w].append(f('new') >= f('old') - .02 and m('new', 'pieces') <= m('old', 'pieces') + .10); print(f"| {n} | {mean(q, 'old')} | {mean(q, 'new')} | {m('old', 'pieces'):.0%} | {m('new', 'pieces'):.0%} | {m('old', 'finest'):.0f} | {m('new', 'finest'):.0f} | {m('old', 'rand'):.2f} | {m('new', 'rand'):.2f} | {'ok' if ok[w][-1] else 'WORSE'}")
M = dict(N1=climbed(S('numbers', 2), 'new') >= 32, N2=G[3][1] > 0 and G[4][1] > 0, N3=a <= 10 and max(z.values()) <= 4 and b <= 10, N4=sum(ok['kind']) >= 4 and sum(ok['table']) >= 2); print('\n', {k: 'passed' if v else 'NOT PASSED' for k, v in M.items()}, '->', 'NEW REPLACES OLD' if all(M.values()) else 'OLD STAYS')
