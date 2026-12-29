"""Loop 5 harness: run named variants of the system on the real panel. Scores per data set:
  classes  = true classes found (Jaccard >= 0.8)
  real     = kept groups that match a true class OR a union of true classes (a coarser real level)
  false    = kept groups that match neither
   experiment.py <dataset> <seed> <variant> [<variant> ...]"""
import sys, json, warnings
import numpy as np
import levels_v1 as L, panel
warnings.filterwarnings('ignore')
try: VARIANTS = json.load(open(__file__.replace('experiment.py', 'variants.json')))
except FileNotFoundError: from variants_py import VARIANTS          # Kaggle only receives .py files (X20)

def soft_score(groups, y, purity=.7, coverage=.5):
    """Loop 5 X51 [experiment, thresholds NOT agreed by the owner]: a class counts as 'softly found' if some kept group
    is at least `purity` that class and holds at least `coverage` of it. For noisy data such as text (X42), where the
    strict Jaccard 0.8 finds nothing although the groups are clearly topical. Returns (found, classes, per-class best)."""
    import numpy as np
    out = {}
    for c in np.unique(y):
        T = set(np.flatnonzero(y == c).tolist()); best = (0., 0.)
        for G in groups:
            k = len(G & T)
            if k and k / len(G) >= purity and k / len(T) > best[1]: best = (k / len(G), k / len(T))
        out[str(c)] = best
    return sum(b[1] >= coverage for b in out.values()), len(out), out

def union_score(groups, y):
    T = {g: set(np.flatnonzero(y == g).tolist()) for g in np.unique(y)}; real = 0
    for B in groups:
        U = set().union(*[t for t in T.values() if len(B & t) >= .5 * len(t)] or [set()])
        real += bool(U) and len(U) < .9 * len(y) and len(B & U) >= .8 * len(B | U)   # a union that is almost everything is not a level
    cls = sum(any(len(B & t) >= .8 * len(B | t) for B in groups) for t in T.values())
    return cls, len(T), real, len(groups) - real

if __name__ == '__main__':
    name, seed = sys.argv[1], int(sys.argv[2]); X, y = panel.load(name, seed)
    for v in sys.argv[3:]:
        R = L.find_levels(X, seed=seed, **VARIANTS[v]); c, k, r, f = union_score([set(g['items']) for g in R['groups']], y)
        print(f'{name:8s} {v:16s} classes {c}/{k}  real {r}  false {f}', flush=True)
