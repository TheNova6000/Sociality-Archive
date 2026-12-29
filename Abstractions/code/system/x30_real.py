"""X30 on the real panel: replicated label on kept groups that are real (class or union) vs false.   x27_real.py <seed> <dataset...>"""
import sys, numpy as np, warnings, levels_v1 as L, panel
warnings.filterwarnings('ignore'); seed = int(sys.argv[1])
for n in sys.argv[2:]:
    X, y = panel.load(n, seed); T = [set(np.flatnonzero(y == g).tolist()) for g in np.unique(y)]; R = L.find_levels(X, seed=seed, replicate=True); out = {'real': [0, 0], 'false': [0, 0]}
    for g in R['groups']:
        B = set(g['items']); U = set().union(*[t for t in T if len(B & t) >= .5 * len(t)] or [set()])
        k = 'real' if U and len(U) < .9 * len(X) and len(B & U) >= .8 * len(B | U) else 'false'; out[k][0] += bool(g['replicated']); out[k][1] += 1
    print(f'{n:8s} replicated on REAL {out["real"][0]}/{out["real"][1]} | on FALSE {out["false"][0]}/{out["false"][1]}', flush=True)
