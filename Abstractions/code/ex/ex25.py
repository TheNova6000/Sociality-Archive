"""EX25, judging: how good is our judge on life-like tables?   ex25.py <0> <scale> <processors>   (Kaggle)   Card C44, sections 4 and 5.
The judge of EX24, unchanged: DW, and SL = DW with the entropy ladder as a suggestion; practice on all 15 made-up kinds (150 sets each), four draws. It never practises on ClusBench. Writes ex25-0.json with the chosen labels."""
import json, pickle, sys, time, numpy as np, ex18, ex21
from ex24 import HINT, KINDS, PAIR, strength
from sklearn.ensemble import ExtraTreesRegressor
from suggest import Lift, pick, unsure
def ready(r, l):
    one = np.array([h == 'one' for h in r['names']]); assert one.sum() == 1 and len(l['lad']) == len(one) and l['way'] == r['way']; return dict(name=r['name'], i=r['i'], k=r['k'], ar=r['ar'], names=r['names'], one=one, lad=np.where(one, 0, l['lad']).astype(float), says=float(l['says'] == 1), ladder=int(l['says']), DW=r['num'])
if __name__ == '__main__':
    scale = float(sys.argv[2]); t0 = time.time(); trees, draws = (100, 4) if scale >= 1 else (5, 2); P, _, _ = ex21.load(); K, C, left = {}, [], []
    for p in ex18.find('ex23m-?.pkl'):
        q = pickle.load(open(p, 'rb')); assert not q['errors'], p; K.update({tuple(r['key']): dict(way=r['way'], lad=r['M'][:, 0], says=r['ladder']) for r in q['rows'] if r['where'] == 'P'})
    for p in ex18.find('ex24m-?.pkl'):
        q = pickle.load(open(p, 'rb')); assert not q['errors'], p; K.update({tuple(r['key']): r['ladder'] for r in q['sets'] if not r['rows']})
    for p in ex18.find('ex25m-?.pkl'):
        for r in pickle.load(open(p, 'rb'))['tables']:
            if 'row' not in r: left.append([r['name'], f"{r['wide']} columns" if 'wide' in r else r['error'][-300:]]); continue
            x = r['row']; v = dict(ex21.row('C', r['name'], 0, x['k'], x['names'], x['ar'], x['F'], x['rep'], x['number']), way=x['way']); C.append(dict(ready(v, r['ladder']), said=x['answers'], truth=r['truth'], kmeans=r['kmeans'], hdb=float(x['hdb']), n=r['n'], d=r['d'], first=float(np.max(r['first']))))
    L = [ready(dict(v.get('W2', v['W0']), way='W2' if 'W2' in v else 'W0'), K[q]) for q, v in P.items() if q[1] in KINDS and q in K and (scale >= 1 or q[2] < 3)]; assert scale < 1 or len(L) == 2250, len(L); print('practice', len(L), 'tables', len(C), 'left out', len(left), f'at {time.time() - t0:.0f} s', flush=True); units = list(dict.fromkeys(PAIR.get(f, (f,)) for f in KINDS)); log = []
    out = [dict(name=r['name'], n=r['n'], d=r['d'], k=r['k'], best=float(r['ar'].max()), best_name=r['names'][int(r['ar'].argmax())], best_groups=int(np.rint(np.exp(r['DW'][int(r['ar'].argmax()), 0]))), hdb=r['hdb'], ladder=r['ladder'], truth=r['truth'], kmeans=r['kmeans']) for r in C]
    def fit(Z, use, s): return ExtraTreesRegressor(trees, min_samples_leaf=5, max_features=.4, n_jobs=-1, random_state=s).fit(np.concatenate([r['DW'][u] for r, u in zip(Z, use)]), np.concatenate([r['ar'][u] for r, u in zip(Z, use)]), sample_weight=np.concatenate([np.full(len(u), 1 / len(u)) for u in use]))
    def by_tree(f, S):
        for a in range(0, len(S), 60):
            B = S[a:a + 60]; at = np.cumsum([0, *(len(r['ar']) for r in B)]); X = np.concatenate([r['DW'] for r in B]).astype(np.float32); Y = np.stack([t.predict(X) for t in f.estimators_]).astype(np.float32)
            for x, y in zip(at, at[1:]): yield Y[:, x:y]
    for d in range(draws):
        g = np.random.default_rng([24, d]); use = [np.sort(g.permutation(len(r['ar']))[:ex21.MOST]) for r in L]; u = [units[j] for j in g.permutation(len(units))]
        for a in range(4):
            fold = {f for q in u[a::4] for f in q}; I = [j for j, r in enumerate(L) if r['name'] not in fold]; Z = [L[j] for j in I]; f = fit(Z, [use[j] for j in I], d); h = Lift(Z, *HINT); Q = [r for r in L if r['name'] in fold]
            for r, y in zip(Q, by_tree(f, Q)): r['s'], r['d'], r['L'] = y.mean(0), unsure(y), h(r)
        gain, c = strength(L); h = Lift(L, *HINT); f = fit(L, use, d); log.append([c, round(gain, 4)])
        for a, r, y in zip(out, C, by_tree(f, C)):
            s = y.mean(0)
            for v, j in dict(DW=int(s.argmax()), SL=pick(s, unsure(y), h(r), c, 1.)).items():
                for x, z in (('', float(r['ar'][j])), ('_chosen', r['names'][j]), ('_labels', r['said'][r['names'][j]]), ('_hoped', float(s[j]))): a.setdefault(v + x, []).append(z)
        print('draw', d, 'strength', log[-1], f'at {time.time() - t0:.0f} s', flush=True)
    json.dump(dict(scale=scale, trees=trees, draws=draws, strength=log, left=left, tables=out), open('ex25-0.json', 'w')); print('done', len(out), f'{time.time() - t0:.0f} s')
