"""look81 read by rules fixed before the run (card C45, section 6).   recount81.py <look81.json>   Halves share articles: counts describe, they are not independent tests."""
import json, sys, numpy as np
J = json.load(open(sys.argv[1])); R = J['halves']
if J['scale'] < 1 or len(R) != 40 or abs(J['live'][2] - .573) > .001: raise SystemExit('NOT VALID, no score shown')
v = lambda a, k: np.array([r[a][k] for r in R]); live = np.array([r['live'] for r in R]); print('live app P %.3f R %.3f F1 %.3f' % tuple(live.mean(0)))
for a in ('RECIPE', 'RULE', 'RULE+FACTS'):
    for k in ('free', 'safe'): x = v(a, k); n = [r[a][k + '_name'] for r in R]; top = max(set(n), key=n.count); d = x[:, 2] - live[:, 2]; print(f'  {a:10s} {k}: P %.3f R %.3f F1 %.3f | minus live {d.mean():+.3f}, above in {(d > 0).sum()} of 40 | most chosen {top} ({n.count(top)})' % tuple(x.mean(0)))
    print(f"  {a:10s} best listed {v(a, 'best').mean():.3f}")
def test(a, b): d = a - b; return d.mean() >= .02 and (d > 0).sum() >= 28, '%+.3f, above in %d' % (d.mean(), (d > 0).sum())
s = v('RECIPE', 'safe'); d = s[:, 2] - live[:, 2]; one = d.mean() >= .03 and (d > 0).sum() >= 28 and s[:, 0].mean() >= live[:, 0].mean(); two, x = test(v('RULE', 'safe')[:, 2], s[:, 2]); three, z = test(v('RULE+FACTS', 'safe')[:, 2], v('RULE', 'safe')[:, 2])
print(f'\nT1 a recipe without text beats the live app: {one} | T2 the pair rule beats the recipe: {two} ({x}) | T3 facts help the rule: {three} ({z})')
V = J['whole']; ok = {k: q for k, q in V.items() if q[0] >= .80}; b = max(ok, key=lambda k: ok[k][2]); f = max(V, key=lambda k: V[k][2]); print('for the fresh test, chosen on all 555: careful', b, [round(q, 3) for q in V[b]], '| free', f, [round(q, 3) for q in V[f]])
