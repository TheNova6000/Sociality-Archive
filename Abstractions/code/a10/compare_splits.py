"""Compare rules for keeping boxes, using the saved tests of splits.py.   compare_splits.py <result files...>"""
import json, sys
from collections import defaultdict
S = {'spread': 0, 'lasts': 1, 'gap': 2}; Q = {'gauss': 0, 'flat': 1, 'onepeak': 2}

def boxes(r, need, least, alpha=.05, down=True):
    """Go down from the top through splits that pass every needed test. A half is a box if it lasts at least `least` and is not tiny. Returns (true name or None, size)."""
    T = {t['node']: t for t in r['tests']}; n = r['n']; out = []; todo = [r['tests'][0]['node']] if r['tests'] else []
    while todo:
        t = T.get(todo.pop())
        if t is None: continue
        bar = alpha * (t['size'] - 1) / (n - 1)
        if all(t['p'][Q[q]][S[s]] < bar for q, s in need):
            for kid, size, last, is_ in zip(t['kids'], t['kid_sizes'], t['lasts'], t['is']):
                if size >= 5 and last >= least: out.append((is_, size))
                todo.append(kid)
    return out

RULES = {'Kimes as published': [('gauss', 'spread')], 'spread, 3 lucks': [(q, 'spread') for q in Q], 'lasts, gauss': [('gauss', 'lasts')], 'lasts, 3 lucks': [(q, 'lasts') for q in Q], 'gap, gauss': [('gauss', 'gap')], 'gap, 3 lucks': [(q, 'gap') for q in Q],
         'spread+gap, gauss': [('gauss', 'spread'), ('gauss', 'gap')], 'spread onepeak': [('onepeak', 'spread')], 'gap onepeak': [('onepeak', 'gap')], 'spread+gap, 3 lucks': [(q, s) for q in Q for s in ('spread', 'gap')]}

def table(R, least):
    print(f'\nleast time a box must last: {least}'); print(f'{"rule":22}{"easy":>7}{"unequal":>9}{"gap 4":>7}{"real":>7}{"empty":>7}  false by shape')
    for name, need in RULES.items():
        hit, can, good, kept = defaultdict(int), defaultdict(int), 0, 0; bad = defaultdict(list)
        for r in R:
            b = boxes(r, need, least)
            if not r['levels']: bad[r['kind']].append(bool(b)); continue
            hit[r['kind']] += len({x for x, _ in b if x}); can[r['kind']] += sum(s >= 5 for s in r['truth'].values()); good += sum(x is not None for x, _ in b); kept += len(b)
        E = [x for v in bad.values() for x in v]
        print(f'{name:22}' + ''.join(f'{hit[k] / can[k]:{w}.0%}' for k, w in (('easy', 7), ('unequal', 9), ('gap 4', 7))) + f'{good / max(kept, 1):7.0%}{sum(E) / len(E):7.1%}  ' + ' '.join(f'{k} {sum(v)}/{len(v)}' for k, v in bad.items() if sum(v)))

if __name__ == '__main__':
    R = [r for f in sys.argv[1:] for r in json.load(open(f))]; print(len(R), 'data sets')
    for least in (0, .5, .7, .85): table(R, least)
