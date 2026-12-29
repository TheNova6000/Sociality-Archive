"""Loop 3 R2 (2026-12-22): calibrated "change of process" (lasting against luck) as the level decision. Offline scorer for
saved node studies (splits.study records: p[null][stat], null 0 gauss / 1 flat / 2 one-peak, stat 0 spread / 1 lasts / 2 gap / 3 gap5).
   r2_rules.py splits   -> saved rounds 4 to 8 (empty shapes, planted boxes)
   r2_rules.py <file>   -> a borderless validation file from r2_borderless.py"""
import glob, json, math, os, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, '..', '..', 'results')
RULES = ('kimes', 'round8', 'lastcal', 'lastcal1', 'lastonly', 'k>lastcal', 'k>lastcal1')   # k>...: gate Kimes, keep halves only where the label test passes (post hoc, 04:30)

def keep(t, n, d, rule):
    bar = .05 * (t['size'] - 1) / (n - 1); p = t['p']
    if rule == 'kimes': return p[0][0] < bar
    if rule == 'round8': return p[0][0] < bar and t['raw'][2] >= math.log(1 + math.sqrt(8 / d))
    if rule == 'lastcal': return p[0][0] < bar and p[0][1] < bar
    if rule == 'lastcal1': return p[0][0] < bar and p[2][1] < bar
    if rule == 'lastonly': return p[0][1] < bar
    if rule.startswith('k>'): return p[0][0] < bar
    raise ValueError(rule)

def boxes(tests, n, d, rule):
    """Kept halves as (node, index in parent, parent record)."""
    T = {t['node']: t for t in tests}; out = []; todo = [2 * n - 2]
    while todo:
        t = T.get(todo.pop())
        if t is None or not keep(t, n, d, rule): continue
        for i, (kid, size) in enumerate(zip(t['kids'], t['kid_sizes'])):
            bar = .05 * (t['size'] - 1) / (n - 1)
            label = {'k>lastcal': t['p'][0][1] < bar, 'k>lastcal1': t['p'][2][1] < bar}.get(rule, rule != 'round8' or t['lasts'][i] >= .7)
            if size >= 5 and label: out.append((kid, i, t))
            todo.append(kid)
    return out

def splits_report():
    R = [x for f in sorted(glob.glob(os.path.join(RES, 'a10', 'kaggle-dev-splits-7*.json'))) for x in json.load(open(f))]
    S = defaultdict(lambda: [0, 0, 0, 0]); by = defaultdict(lambda: [0, 0])
    for x in R:
        for r in RULES:
            b = boxes(x['tests'], x['n'], x['d'], r); k = (r, x['d'])
            if not x['levels']: S[k][0] += bool(b); S[k][1] += 1; by[(r, x['kind'])][0] += bool(b); by[(r, x['kind'])][1] += 1
            else: S[k][2] += len({t['is'][i] for _, i, t in b if t['is'][i] is not None}); S[k][3] += len(x['truth'])
    ds = sorted({x['d'] for x in R}); print('SAVED ROUNDS 4 to 8: empty false | true found')
    for r in RULES: print(f'  {r:9s}' + ''.join(f' | d={d}: {100 * S[(r, d)][0] / S[(r, d)][1]:5.1f}% {100 * S[(r, d)][2] / max(S[(r, d)][3], 1):5.1f}%' for d in ds))
    print('\nempty shapes: share with any box, by rule'); print('  ' + ' ' * 14 + ''.join(f'{r:>10s}' for r in RULES))
    for kind in sorted({k for _, k in by}): print(f'  {kind:14s}' + ''.join(f'{100 * by[(r, kind)][0] / by[(r, kind)][1]:9.1f}%' for r in RULES))

def borderless_report(f):
    R = json.load(open(f)); S = defaultdict(list); E = defaultdict(list)
    for x in R:
        for r in RULES:
            b = boxes(x['tests'], x['n'], x['d'], r)
            if x['dist'] == 0: E[(r, x['d'])].append(bool(b)); continue
            M = {int(k): set(v) for k, v in x['kept'].items()}; G = [set(g) for g in x['groups']]
            S[(r, x['d'], x['dist'])].append(all(any(len(M[k] & g) >= .9 * len(M[k] | g) for k, _, _ in b) for g in G))
    ds = sorted({x['d'] for x in R}); dists = sorted({x['dist'] for x in R if x['dist']})
    print(f'BORDERLESS SET {os.path.basename(f)}: both groups found (overlap 0.9), by dist ' + ' '.join(map(str, dists)) + ' | one Gaussian, any box')
    for r in RULES:
        for d in ds: print(f'  {r:9s} d={d:2d}: ' + ' '.join(f'{sum(S[(r, d, k)]) / max(len(S[(r, d, k)]), 1):.2f}' for k in dists) + f' | {sum(E[(r, d)]) / max(len(E[(r, d)]), 1):.2f}')

if __name__ == '__main__':
    splits_report() if sys.argv[1] == 'splits' else borderless_report(sys.argv[1])
