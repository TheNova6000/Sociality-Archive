"""X48: per real set, classes found / false for sd vs nn scale.   x48_perset.py <seed> <set...>"""
import sys, warnings, levels_v1 as L, experiment as E, panel
warnings.filterwarnings('ignore'); seed = int(sys.argv[1])
for n in sys.argv[3:]:
    X, y = panel.load(n, seed)[:2]; out = []
    for sc in sys.argv[2].split(','):
        R = L.find_levels(X, seed=seed, scale=sc); c, k, r, f = E.union_score([set(g['items']) for g in R['groups']], y); out.append(f'{sc}: {c}/{k} false {f}')
    print(f'{n:9s} ' + ' | '.join(out), flush=True)
