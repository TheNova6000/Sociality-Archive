"""EX19's small test read by rules fixed before the run (log, EX19).   recount19.py <ex19.json>   (A, C and D of EX18 and the saved tables are read from results/)"""
import json, sys, numpy as np, ex18
J = json.load(open(sys.argv[1])); O = {(r['name'], r['i']): r for h in (0, 1) for r in json.load(open(f'results/ex18/kaggle-ex18-{h}.json'))['records']}; R = J['records']; H = ('D', 'D2', 'D2s', 'E2'); T = {}
for p in ('ex/kaggle-ex15-table', 'ex/kaggle-ex16-table', 'ex18/kaggle-ex18m-0', 'ex18/kaggle-ex18m-1'):
    Z = np.load(f'results/{p}.npz'); at = np.r_[0, np.cumsum(Z['rows'])]; v, a = Z['ar'], Z['names']
    for i, s in enumerate(Z['sets']):
        q = s.split('|')
        if q[0] == 'T': T[q[1], int(q[2])] = dict(zip(a[at[i]:at[i + 1]].tolist(), v[at[i]:at[i + 1]].tolist()))
bad = sum(abs(T[r['name'], r['i']][r[h + '_chosen']] - r[h]) > 1e-4 for r in R for h in H); same = np.mean([r['D_chosen'] == O[r['name'], r['i']]['D_chosen'] for r in R]); fake = [dict(name=f) for f in (*ex18.SHAPES, *ex18.TAB, *ex18.worlds4.NEW, 'drops')]
leak = [q for q, (n, L) in J['used'].items() if set(L) != {r['name'] for r in ex18.practice(fake, 'E' if q.endswith(' E2') else 'D', q.split(' ')[0].split('+'))}]
for r in R: r.update({h: O[r['name'], r['i']][h] for h in ('A', 'C')}, A_groups=O[r['name'], r['i']]['A_groups'])
why = [t for t, q in (('not finished', J['finished']), ('not at scale 1', J['scale'] >= 1 and J['trees'] == 100), ('errors', not J['errors']), ('not the planned 960 sets', sorted((r['name'], r['i']) for r in R) == sorted(O)), ('wrong practice kinds ' + ', '.join(leak), not leak), (f'{bad} picks differ from the tables', not bad)) if not q]
def d(a, b, S): v = np.array([r[a] - r[b] for r in S]); q = v[np.random.default_rng(0).integers(0, len(v), (4000, len(v)))].mean(1); return v.mean(), *np.quantile(q, [.025, .975])
say = lambda c: '%+.3f (%+.3f to %+.3f)' % c; G = {t: [r for r in R if r['name'] in w] for t, w in (('shapes', ex18.SHAPES), ('tables', ex18.TAB), ('drops', ('drops',)))}; G['all'] = R; long1 = [r for r in R if r['name'] in ('tails', 'drops') and r['k'][0] == 1]
for t, S in G.items():
    if S: print(f'{t:7s} {len(S)}', *(f'{h} {np.mean([r[h] for r in S]):.3f}' for h in ('A', 'C', *H, 'best')), '\n     against A', *(f'{h} {say(d(h, "A", S))}' for h in H), '| D2-D', say(d('D2', 'D', S)), '| D2-D2s', say(d('D2', 'D2s', S)))
for f in dict.fromkeys(r['name'] for r in R): print(f'  {f:8s}', *(f"{h} {np.mean([r[h] for r in R if r['name'] == f]):.2f}" for h in ('A', *H, 'best')))
split = {h: sum(r[h + '_groups'] > 1 for r in long1) for h in ('A', *H)}; print('single long-tailed groups split, of', len(long1), split, '| D picks the same as in EX18:', round(float(same), 3))
if why: print('\nNOT VALID, no decision:', '; '.join(why))
else:
    print('\nK1 D2 splits at most half as many as D', split['D2'] <= split['D'] / 2, '| K2 D2-D2s on all, interval above 0', d('D2', 'D2s', R)[1] > 0, '| K3 D2-A on tables at least +.10', d('D2', 'A', G['tables'])[0] >= .10, '| K4 E2-A on drops at least -.01', d('E2', 'A', G['drops'])[0] >= -.01)
    ok = {h: d(h, 'A', G['tables'])[0] >= .04 and d(h, 'A', G['shapes'])[0] >= -.01 and d(h, 'A', G['drops'])[0] >= -.01 and d(h, 'A', R)[1] > 0 for h in ('D2', 'E2')}; print('all four floors:', ok); w = [h for h in ok if ok[h]]; print('TO THE LONG RUN:', max(w, key=lambda h: np.mean([r[h] for r in R])) if w else 'C (step C without tables; it passed all four floors in EX18)', '| never a pass')
