"""X97b controls: extra groups (gmm + unicopula, not v1.3) with evidence >= 2 on made-up data.   x97_ctl.py <gauss1|ring|gauss2>"""
import sys, warnings, numpy as np, levels_v1 as L
sys.path.insert(1, '../a09'); import data, validate_v1 as V
warnings.filterwarnings('ignore'); name = sys.argv[1]
for r in range(2):
    for d in (2, 10):
        r2 = np.random.default_rng([8900, r, d])
        X = r2.normal(size=(240, d)) if name == 'gauss1' else data.empty(r2, 'ring', 240, d) if name == 'ring' else V.two(r2, d, 5.)[0]
        base = [set(g['items']) for g in L.find_levels(X, seed=8101, replicate=True, agree=True)['groups']]
        ex = [g['evidence'] for g in L.find_levels(X, seed=8101, replicate=True, agree=True, stat='gmm', null='unicopula')['groups']
              if not any(len(set(g['items']) & b) >= .9 * len(set(g['items']) | b) for b in base)]
        print(f'{name} r{r} d{d}: v1.3 {len(base)} groups | extras {len(ex)}, evidence>=2: {sum(e >= 2 for e in ex)}', flush=True)
