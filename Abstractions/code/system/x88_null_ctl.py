"""X88: Gaussian luck vs Hennig-Lin one-hump copula luck on made-up data.   x88_null_ctl.py <family>"""
import sys, warnings, numpy as np, levels_v1 as L
sys.path.insert(1, '../a09'); import data, validate_v1 as V
from collections import Counter
warnings.filterwarnings('ignore'); fam = sys.argv[1]; C = Counter()
def cases():
    for r in range(3):
        for d in (2, 10):
            rng = np.random.default_rng([8800, r, d])
            if fam == 'skew': yield rng.lognormal(0, .8, size=(240, d)), [], {}
            if fam == 'shapes':
                for k in ('ring', 'curve', 'flat', 'flatlong'): yield data.empty(np.random.default_rng([8800, r, d, len(k)]), k, 240, d), [], {}
            if fam == 'gauss': X, T = V.two(rng, d, 5.); yield X, T, {}
            if fam == 'onefeat':
                X = rng.normal(size=(240, max(d, 10))) * rng.uniform(.5, 3, max(d, 10)); X[120:, 0] += 6 * X[:, 0].std()
                yield X, [set(range(120)), set(range(120, 240))], {'scale': 'nn'}
for i, (X, T, extra) in enumerate(cases()):
    for null in __import__('os').environ.get('XNULLS', 'auto,unicopula').split(','):
        R = L.find_levels(X, seed=8800 + i, null=null.replace('_rs', ''), null_rescale=null.endswith('_rs'), **extra)
        for g in R['groups']:
            G = set(g['items']); C[(null, 'real' if any(len(G & t) >= .9 * len(G | t) for t in T) else 'false')] += 1
        C[(null, 'cases')] += 1
for k in sorted(C): print(fam, k, C[k])
