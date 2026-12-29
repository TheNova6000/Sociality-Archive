"""look80 read by rules fixed before the run (card C45, section 4).   recount80.py <look80.json>   Halves share articles: the counts describe, they are not independent tests."""
import json, sys, numpy as np
J = json.load(open(sys.argv[1])); R = J['halves']; v = lambda l, k: np.array([r[l][k] for r in R])
if J['scale'] < 1 or len(R) != 40: raise SystemExit('NOT VALID, no score shown')
print(len(R), 'halves of the 555, mean articles %.0f, live app F1 %.3f' % (np.mean([r['n'] for r in R]), np.mean([r['live'] for r in R])))
for l in ('WORDS', 'FACTS', 'MIXED'): p = np.mean([r[l]['pr'] for r in R], 0); print(f"  {l}: tuned {v(l, 'tuned').mean():.3f} judge {v(l, 'judge').mean():.3f} (P {p[0]:.2f} R {p[1]:.2f}) best {v(l, 'best').mean():.3f}")
ok = {}
for k in ('best', 'tuned', 'judge'):
    a, b = v('FACTS', k) - v('WORDS', k), v('FACTS', k) - v('MIXED', k); print(f'  {k}: facts - words {a.mean():+.3f}, above in {(a > 0).sum()} of 40 | facts - mixed {b.mean():+.3f}, above in {(b > 0).sum()}'); ok[k] = a.mean() >= .02 and b.mean() >= .02 and (a > 0).sum() >= 28 and (b > 0).sum() >= 28
print('each recipe alone, cut tuned on the practice half'); [print(f'    {n:15s}', *(f"{l} {np.mean([r[l]['recipes'][n] for r in R]):.3f}" for l in ('WORDS', 'FACTS', 'MIXED') if n in R[0][l]['recipes'])) for n in R[0]['FACTS']['recipes']]
n = [r['FACTS']['judge_name'].rsplit(' ', 3)[0] for r in R]; print('the judge with facts chose', {a: n.count(a) for a in sorted(set(n), key=n.count, reverse=True)}); print('judge - tuned with facts %+.3f' % (v('FACTS', 'judge') - v('FACTS', 'tuned')).mean())
print('pairs by word similarity (under .05, .10, .20, .30, .40, above)', J['missed']); print('\nS1 the list gets better:', ok['best'], '| S2 plain tuning gains:', ok['tuned'], '| S3 the judge gains:', ok['judge'], '->', 'WORTH A CLEAN TEST on new labels' if ok['tuned'] or ok['judge'] else 'NOT SHOWN: facts stay for search, filters and timelines')
