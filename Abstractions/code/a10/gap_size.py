"""Round 4b: ask the empty space to be big as well as unlikely by luck. Uses saved tests, no new runs.   gap_size.py <result files...>"""
import json, sys
from collections import defaultdict
import compare_splits as c

def score(R, need, least, wide):
    """wide: the empty space must be at least this many times the usual distance to the nearest neighbour."""
    import math
    hit, can, bad, good, kept = defaultdict(int), defaultdict(int), defaultdict(list), 0, 0; w = math.log(wide) if wide else -9e9
    for r in R:
        T = [t for t in r['tests'] if t['raw'][2] >= w]; b = c.boxes({**r, 'tests': T if T and T[0] is r['tests'][0] else []}, need, least)     # a split that is too narrow stops the walk
        if not r['levels']: bad[r['kind'], r['d']].append(bool(b)); continue
        hit[r['kind']] += len({x for x, _ in b if x}); can[r['kind']] += sum(s >= 5 for s in r['truth'].values()); good += sum(x is not None for x, _ in b); kept += len(b)
    n = sum(map(len, bad.values())); return [hit[k] / can[k] for k in ('easy', 'unequal', 'gap 4')], good / max(kept, 1), sum(map(sum, bad.values())) / n, {f'{k}{d}': f'{sum(v)}/{len(v)}' for (k, d), v in bad.items() if sum(v)}

if __name__ == '__main__':
    R = [r for f in sys.argv[1:] for r in json.load(open(f))]; G = {'size only': [], 'gap, gauss': [('gauss', 'gap')], 'gap, 3 lucks': c.RULES['gap, 3 lucks'], 'Kimes + size': [('gauss', 'spread')]}
    for name, need in G.items():
        for wide in (0, 1.5, 2, 2.5, 3, 3.5, 4, 5):
            h, g, e, by = score(R, need, .7, wide); print(f'{name:13} wide {wide:<4}', *(f'{x:4.0%}' for x in h), f' real {g:4.0%}  empty {e:5.1%} ', by if e < .12 else '')
