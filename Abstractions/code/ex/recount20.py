"""EX20's small test read by rules fixed before the run (log, EX20).   recount20.py <ex20-0.json> <ex20-1.json>   (A of EX18, the base's picks in EX19 or EX18 and the saved tables are read from results/)"""
import json, sys, numpy as np, ex18
JJ = [json.load(open(p)) for p in sys.argv[1:3]]; J = JJ[0]; two = {(r['name'], r['i']): r for r in JJ[1]['records']}; full = sorted(two) == sorted((r['name'], r['i']) for r in J['records']); R = [{**r, **two.get((r['name'], r['i']), {})} for r in J['records'] if (r['name'], r['i']) in two]; H = ('B', 'S', 'Ss', 'M', 'Ms', 'SM'); T = {}; old = {(r['name'], r['i']): r for h in (0, 1) for r in json.load(open(f'results/ex18/kaggle-ex18-{h}.json'))['records']}; W = J['base']; base = old if W == 'C' else {(r['name'], r['i']): r for r in json.load(open('results/ex19/kaggle-ex19.json'))['records']}
for p in ('ex/kaggle-ex15-table', 'ex/kaggle-ex16-table', 'ex18/kaggle-ex18m-0', 'ex18/kaggle-ex18m-1'):
    Z = np.load(f'results/{p}.npz'); at = np.r_[0, np.cumsum(Z['rows'])]; v, a = Z['ar'], Z['names']
    for i, s in enumerate(Z['sets']):
        q = s.split('|')
        if q[0] == 'T': T[q[1], int(q[2])] = dict(zip(a[at[i]:at[i + 1]].tolist(), v[at[i]:at[i + 1]].tolist()))
bad = sum(abs(T[r['name'], r['i']][r[h + '_chosen']] - r[h]) > 1e-4 for r in R for h in H); fake = [dict(name=f) for f in (*ex18.SHAPES, *ex18.TAB, *ex18.worlds4.NEW, 'drops')]; leak = [q for j in JJ for q, (n, L) in j['used'].items() if set(L) != {r['name'] for r in ex18.practice(fake, dict(C='C', D2='D', E2='E')[W], q.split('+'))}]
for r in R: r['A'] = old[r['name'], r['i']]['A']
same = np.mean([r['B_chosen'] == base[r['name'], r['i']][W + '_chosen'] for r in R])
why = [t for t, q in (('not finished', all(j['finished'] for j in JJ)), ('not at scale 1', all(j['scale'] >= 1 and j['trees'] == 100 for j in JJ)), ('errors', not any(j['errors'] for j in JJ)), ('the halves differ in sets, base or part', full and JJ[0]['base'] == JJ[1]['base'] and [j['part'] for j in JJ] == [0, 1]), ('answers changed when made again', not any(j['moved'] for j in JJ)), ('not the planned 960 sets', sorted((r['name'], r['i']) for r in R) == sorted(old)), ('wrong practice kinds ' + ', '.join(leak), not leak), (f'{bad} picks differ from the tables', not bad), (f'the base picks as before on only {same:.3f}', same > .97)) if not q]
def d(a, b, S): v = np.array([r[a] - r[b] for r in S]); q = v[np.random.default_rng(0).integers(0, len(v), (4000, len(v)))].mean(1); return v.mean(), *np.quantile(q, [.025, .975])
say = lambda c: '%+.3f (%+.3f to %+.3f)' % c; G = {t: [r for r in R if r['name'] in w] for t, w in (('shapes', ex18.SHAPES), ('tables', ex18.TAB), ('drops', ('drops',)))}; G['all'] = R
print('base', W, '| picks as before', round(float(same), 3), '| answers whose number of groups moved', [j['moved'] for j in JJ])
for t, S in G.items():
    if S: print(f'{t:7s} {len(S)}', *(f'{h} {np.mean([r[h] for r in S]):.3f}' for h in ('A', *H, 'best')), '\n     ', *(f'{a}-{b} {say(d(a, b, S))} |' for a, b in (('S', 'B'), ('S', 'Ss'), ('M', 'B'), ('M', 'Ms'), ('SM', 'B'), ('SM', 'A'))))
for f in dict.fromkeys(r['name'] for r in R): print(f'  {f:8s}', *(f"{h} {np.mean([r[h] for r in R if r['name'] == f]):.2f}" for h in ('A', *H, 'best')))
for h in H:
    c = dict(many=0., few=0., cut=0.)
    for r in R: k = {1, *r['k']} if r['k'][0] == 1 else set(r['k']); g = r[h + '_groups']; c['many' if g > max(r['k']) else 'few' if g < min(r['k']) else 'cut'] += (r['best'] - r[h]) / len(R)
    print('loss by cause', h, {q: round(v, 3) for q, v in c.items()})
if why: print('\nNOT VALID, no decision:', '; '.join(why))
else:
    sh, ta, dr = G['shapes'], G['tables'], G['drops']; floors = lambda h: d(h, 'B', sh)[0] >= -.01 and d(h, 'B', dr)[0] >= -.01; go = {h: d(h, c, R)[1] > 0 and d(h, 'B', R)[0] > 0 and floors(h) for h, c in (('S', 'Ss'), ('M', 'Ms'))}; a = d('S', 'Ss', R)
    print('\nP1 S-Ss on all between 0 and +.015', 0 < a[0] <= .015, '| P2 more on tables than on shapes', d('S', 'Ss', ta)[0] > d('S', 'Ss', sh)[0], '| P3 interval of S-Ss on all above 0', a[1] > 0, '| P4 S on shapes and drops not below -.01 against B', floors('S'), '| P5 M-Ms on shapes, interval above 0', d('M', 'Ms', sh)[1] > 0, '| P6 M-Ms on tables within .01', abs(d('M', 'Ms', ta)[0]) <= .01)
    w = [h for h in go if go[h]]; m = {h: np.mean([r[h] for r in R]) for h in ('S', 'M', 'SM')}; w += ['SM'] if len(w) == 2 and floors('SM') and m['SM'] > max(m['S'], m['M']) else []; print('each block by its own rule:', go, '\nTO THE LONG RUN:', max(w, key=m.get) if w else 'B, without the new columns', '| never a pass')
