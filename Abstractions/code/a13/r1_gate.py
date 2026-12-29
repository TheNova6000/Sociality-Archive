"""Loop 3 R1 (2026-12-22): the descent gated by Kimes only; the border check only labels the kept halves.
Offline: re-reads saved results, no new runs.
  made-up: results/a10/kaggle-dev-splits-7*.json  (as offline_nulls.py)
  frogs:   results/a10/kaggle-dev-frogs-why-5200.json (every node of size >= 10, round 7b)
Rules, top-down, Meinshausen bar alpha*(N_j-1)/(N-1), kept half size >= 5:
  round8  gate = Kimes and width; keep a half if it lasts >= 0.7           (our current rule)
  r1      gate = Kimes only; every half is kept, labelled bordered (width and lasts >= 0.7) or borderless
   r1_gate.py"""
import glob, json, math, os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, '..', '..', 'results', 'a10')

def made_up(x, rule):
    """Returns a list of (box truth id or None, bordered?)."""
    T = {t['node']: t for t in x['tests']}; n, d = x['n'], x['d']; out = []; todo = [2 * n - 2]
    while todo:
        t = T.get(todo.pop())
        if t is None or t['p'][0][0] >= .05 * (t['size'] - 1) / (n - 1): continue
        wide = t['raw'][2] >= math.log(1 + math.sqrt(8 / d))
        if rule == 'round8' and not wide: continue
        for i, (kid, size) in enumerate(zip(t['kids'], t['kid_sizes'])):
            bordered = wide and t['lasts'][i] >= .7
            if size >= 5 and (rule == 'r1' or bordered): out.append((t['is'][i], bordered))
            todo.append(kid)
    return out

def frogs(r, rule, d=22):
    """r: one repeat's node records. Returns a list of (node record, bordered?) for kept halves."""
    T = {t['node']: t for t in r}; kids = defaultdict(list)
    for t in r:
        if t['parent'] is not None: kids[t['parent']].append(t['node'])
    root = [t['node'] for t in r if t['parent'] is None][0]; n = T[root]['size']; out = []; todo = [root]
    while todo:
        t = T[todo.pop()]
        if t['p'] >= .05 * (t['size'] - 1) / (n - 1): continue
        wide = t['wide_5'] >= 1 + math.sqrt(8 / d)
        if rule == 'round8' and not wide: continue
        for k in kids[t['node']]:                                                     # halves of size >= 10 only
            bordered = wide and T[k]['lasts'] is not None and T[k]['lasts'] >= .7
            if rule == 'r1' or bordered: out.append((T[k], bordered))
            todo.append(k)
    return out

if __name__ == '__main__':
    R = [x for f in sorted(glob.glob(os.path.join(RES, 'kaggle-dev-splits-7*.json'))) for x in json.load(open(f))]
    S = defaultdict(lambda: [0, 0, 0, 0])
    for x in R:
        for rule, lab in (('round8', 'all'), ('r1', 'all'), ('r1', 'bordered'), ('r1', 'borderless')):
            b = [v for v, bd in made_up(x, rule) if lab == 'all' or bd == (lab == 'bordered')]; k = (rule, lab, x['d'])
            if not x['levels']: S[k][0] += bool(b); S[k][1] += 1
            else: S[k][2] += len({v for v in b if v is not None}); S[k][3] += len(x['truth'])
    ds = sorted({x['d'] for x in R})
    print('MADE-UP (saved rounds 4 to 8): empty false | true found')
    for k in (('round8', 'all'), ('r1', 'all'), ('r1', 'bordered'), ('r1', 'borderless')):
        print(f'  {k[0]:6s} {k[1]:10s}' + ''.join(f' | d={d}: {100 * S[k + (d,)][0] / S[k + (d,)][1]:5.1f}% {100 * S[k + (d,)][2] / max(S[k + (d,)][3], 1):5.1f}%' for d in ds))
    by = defaultdict(lambda: [0, 0])
    for x in R:
        if not x['levels']:
            b = made_up(x, 'r1'); by[(x['kind'], 'bordered')][0] += any(bd for _, bd in b); by[(x['kind'], 'borderless')][0] += any(not bd for _, bd in b)
            by[(x['kind'], 'bordered')][1] += 1; by[(x['kind'], 'borderless')][1] += 1
    print('\nempty shapes under r1: share with a bordered box / with a borderless box')
    for kind in sorted({k for k, _ in by}): print(f'  {kind:14s} {by[(kind, "bordered")][0]:3d}/{by[(kind, "bordered")][1]:<4d} {by[(kind, "borderless")][0]:3d}/{by[(kind, "borderless")][1]}')

    F = json.load(open(os.path.join(RES, 'kaggle-dev-frogs-why-5200.json')))
    print('\nFROGS (4 repeats, nodes >= 10): per repeat, kept halves / species found at Jaccard 0.8 (0.6) / of those bordered')
    for rule in ('round8', 'r1'):
        row = []
        for r in F:
            b = frogs(r, rule)
            sp = lambda j: [(t, bd) for t, bd in b if t['closest'] and t['closest'][1] == 'Species' and t['closest'][0] >= j]
            row.append(f'{len(b):3d} / {len({t["closest"][2] for t, _ in sp(.8)}):2d} ({len({t["closest"][2] for t, _ in sp(.6)}):2d}) / {sum(bd for _, bd in sp(.8))}')
        print(f'  {rule:6s} ' + ' | '.join(row))
    print('\nFROGS under r1: label groups reached at Jaccard >= 0.6 (level, index, Jaccard, bordered), repeat 0')
    for t, bd in sorted(frogs(F[0], 'r1'), key=lambda z: -(z[0]['closest'] or [0])[0])[:15]: print('  ', t['size'], t['closest'], 'bordered' if bd else 'borderless')
