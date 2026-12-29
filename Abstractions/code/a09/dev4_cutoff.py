"""Development: the best fixed cutoff on Ward strength, no luck check (chosen on seeds 3000+, looked at on round 2's harder settings). Not a test."""
import json, numpy as np
from data import planted, empty
from trees import build, KMAX
from dev import right, EMPTY
SET = {'n100': dict(n=100), 'n800': dict(n=800), 'd50': dict(d=50), 'unequal': dict(unequal=True), 'ratio2.5': dict(ratio=2.5)}
def found(v, c): return [k for k in range(2, KMAX - 1) if v[k] > c]
P = [(build(X, 'ward'), l) for d in (2, 10) for r in range(20) for i in range(3) for s in (5., 6.)
     for X, l in [planted(np.random.default_rng([3000, r, d, i, int(s)]), d=d, levels=i + 1, sep=s)]]
E = [build(empty(np.random.default_rng([3000, r, d, 10 + i, 0]), e, d=d), 'ward')[0] for d in (2, 10) for r in range(25) for i, e in enumerate(EMPTY)]
out = {}
for c in np.arange(.3, 1.21, .05):
    p = np.mean([right(found(v, c), l, cut) for (v, cut), l in P]); e = np.mean([not found(v, c) for v in E]); out[round(float(c), 2)] = (round(float(p), 3), round(float(e), 3))
    print(f'cutoff {c:.2f} planted {p:.3f} empty {e:.3f}')
ok = [c for c, (p, e) in out.items() if e >= .95]; best = max(ok, key=lambda c: out[c][0]); print('best cutoff with at most 5% false:', best, out[best])
for s, kw in SET.items():
    ps = []; es = []
    for d in ([50] if 'd' in kw else [2, 10]):
        for r in range(20):
            for L in (1, 2, 3):
                X, l = planted(np.random.default_rng([3700, r, d, L]), levels=L, **{'d': d, **kw}); v, cut = build(X, 'ward'); ps.append(right(found(v, best), l, cut))
            for i, e in enumerate(EMPTY):
                es.append(not found(build(empty(np.random.default_rng([3700, r, d, 10 + i]), e, n=kw.get('n', 240), d=d), 'ward')[0], best))
    print(s, f'planted {np.mean(ps):.2f} empty {np.mean(es):.2f}')
json.dump({'grid': out, 'best': best}, open('../../results/a09/dev4-cutoff.json', 'w'))
