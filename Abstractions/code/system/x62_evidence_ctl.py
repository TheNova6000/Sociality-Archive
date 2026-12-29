"""X62: evidence count (agrees + island + replicated) on made-up data.   x62_evidence_ctl.py <family> <seed>"""
import sys, warnings, numpy as np, levels_v1 as L
sys.path.insert(1, '../a09'); import data, validate_v1 as V
from collections import Counter
warnings.filterwarnings('ignore'); fam, seed = sys.argv[1], int(sys.argv[2]); C = Counter()
def cases():
    for r in range(3):
        for d in (2, 10):
            if fam == 'gauss': yield V.two(np.random.default_rng([seed, r, d]), d, 5.)
            if fam == 'shapes':
                for k in ('ring', 'curve', 'flat', 'flatlong'): yield data.empty(np.random.default_rng([seed, r, d, len(k)]), k, 240, d), []
            if fam == 'planted':
                X, labs = data.planted(np.random.default_rng([seed, r, d]), 480, max(d, 4), 2, ratio=2.); yield X, [set(np.flatnonzero(l == g).tolist()) for l in labs for g in np.unique(l)]
for i, (X, T) in enumerate(cases()):
    R = L.find_levels(X, seed=seed + i, agree=True, replicate=True, **__import__('json').loads(__import__('os').environ.get('XCFG', '{}')))
    for g in R['groups']:
        G = set(g['items']); real = any(len(G & t) >= .9 * len(G | t) for t in T)
        C[('real' if real else 'false', int(g['agrees']) + int(bool(g['island'])) + int(bool(g['replicated'])))] += 1
for k in sorted(C): print(fam, k, C[k])
