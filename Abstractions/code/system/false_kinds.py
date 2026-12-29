"""Loop 5 X7: what are the false groups on planted data? Each false group is classed as
  union    = a union of >= 2 sibling true groups (binary-tree artifact of a k-way level, E16)
  cut      = lies mostly inside one finest true group (a real false split)
  other    = anything else (mixes across parents)
   false_kinds.py <seed> <repeats> <variant-json>"""
import os, sys, json
here = os.path.dirname(os.path.abspath(__file__))
for f in ('a09', 'a10'): sys.path.insert(1, os.path.join(here, '..', f))
import numpy as np, data, levels_v1 as L
from collections import Counter
seed, reps, cfg = int(sys.argv[1]), int(sys.argv[2]), json.loads(sys.argv[3]); C = Counter()
for d in (2, 10, 22):
    for lv in (2, 3):
        for r in range(reps):
            X, labs = data.planted(np.random.default_rng([seed, r, d, lv]), 240, d, lv)
            T = [set(np.flatnonzero(l == g).tolist()) for l in labs for g in np.unique(l)]; leaf = labs[-1]
            for g in L.find_levels(X, seed=seed + r, **cfg)['groups']:
                B = set(g['items'])
                if any(len(B & t) >= .9 * len(B | t) for t in T): continue
                share = Counter(leaf[list(B)].tolist()); top, cnt = share.most_common(1)[0]
                if cnt >= .9 * len(B): C['cut inside one leaf box'] += 1; continue
                full = [k for k, v in share.items() if v >= .9 * (leaf == k).sum()]
                par = {tuple(l[np.flatnonzero(leaf == k)[0]] for l in labs[:-1]) for k in full}
                if len(full) >= 2 and sum(share[k] for k in full) >= .9 * len(B) and len(par) == 1: C['union of sibling boxes'] += 1
                else: C['other'] += 1
print(cfg, dict(C), flush=True)
