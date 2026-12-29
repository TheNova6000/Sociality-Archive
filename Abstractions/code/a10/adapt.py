"""Round 8: compare width checks that adapt to the number of features. Uses saved tests.   adapt.py <result files...>"""
import json, math, sys
from collections import defaultdict
WIDE = {'fixed 1.5': lambda t, d: 1.5, 'fixed 2': lambda t, d: 2., 'fixed 3': lambda t, d: 3., 'features': lambda t, d: 1 + math.sqrt(8 / d), 'used directions': lambda t, d: 1 + math.sqrt(8 / t['eff'])}

def boxes(r, wide, go_on, least=.7, alpha=.05):
    T = {t['node']: t for t in r['tests']}; out = []; todo = [r['tests'][0]['node']] if r['tests'] else []
    while todo:
        t = T.get(todo.pop())
        if t is None or t['p'][0][0] >= alpha * (t['size'] - 1) / (r['n'] - 1): continue
        ok = t['raw'][2] >= math.log(wide(t, r['d']))
        if not ok and not go_on: continue
        for kid, size, last, is_ in zip(t['kids'], t['kid_sizes'], t['lasts'], t['is']):
            if ok and size >= 5 and last >= .7: out.append(is_)
            todo.append(kid)
    return out

if __name__ == '__main__':
    R = [r for f in sys.argv[1:] for r in json.load(open(f))]; print(len(R), 'data sets'); D = sorted({r['d'] for r in R})
    for name, w in WIDE.items():
        for go_on in (False, True):
            print(f"\n{name}, {'go on' if go_on else 'stop'}"); allhit = allcan = 0; worst = 0
            for d in D:
                hit, can, good, kept, bad = defaultdict(int), defaultdict(int), 0, 0, defaultdict(list)
                for r in R:
                    if r['d'] != d: continue
                    b = boxes(r, w, go_on)
                    if not r['levels']: bad[r['kind']].append(bool(b)); continue
                    hit[r['kind']] += len({x for x in b if x}); can[r['kind']] += sum(s >= 5 for s in r['truth'].values()); good += sum(x is not None for x in b); kept += len(b)
                E = [x for v in bad.values() for x in v]; allhit += sum(hit.values()); allcan += sum(can.values()); worst = max(worst, sum(E) / len(E))
                print(f'  {d:2} features: found', *(f'{k} {hit[k] / can[k]:.0%}' for k in can), f'| real {good / max(kept, 1):.0%} | false {sum(E)}/{len(E)}', {k: f'{sum(v)}/{len(v)}' for k, v in bad.items() if sum(v)})
            print(f'  ALL: found {allhit}/{allcan} = {allhit / allcan:.1%}, worst false rate {worst:.1%}', 'ALLOWED' if worst <= .05 else '')
