"""EX24: is the entropy ladder worth it as the only hint?   ex24.py <quarter 0 to 3> <scale> <processors>   (Kaggle)   Card C43, section 10.
DW = the judge without the ladder; SL = DW and the ladder's answer as a suggestion (suggest.py: lift against chance, push at most the judge's doubt); CL = DW with the ladder as three columns. Practice: all 150 sets of each of 15 kinds, at most 120 answers of a set.
Four draws: each draws the practice answers anew, has its own forest, its own four folds of kinds and its own strength (0 allowed). Every draw picks alone; a set's score is the mean over the draws. Tested on 960 NEW sets, kinds left out; then once the 32 development, nine real and 35 empty sets. Writes ex24-<quarter>.json."""
import json, pickle, sys, time, numpy as np, ex18, ex21
from sklearn.ensemble import ExtraTreesRegressor
from suggest import STEP, Lift, pick, unsure
GROUPS = [*ex18.PAIRS, *((f,) for f in ex18.TAB), ('drops',), ()]; PAIR = {f: p for p in ex18.PAIRS for f in p}; KINDS = (*ex18.SHAPES, *ex18.TAB); H = ('DW', 'SL', 'CL'); HINT = (lambda r: r['lad'], lambda r: r['says'], True)
def strength(Q):
    """The strength with the best mean AR on practice sets judged out of their kind; its gain must exceed its standard error, one-group and several-group sets may not lose over .005. 0 = no hint."""
    base = np.array([r['ar'][r['s'].argmax()] for r in Q]); lone = np.array([r['k'][0] == 1 for r in Q]); best = 0., 0.
    for c in STEP:
        d = np.array([r['ar'][pick(r['s'], r['d'], r['L'], c, 1.)] for r in Q]) - base
        if d.mean() > max(d.std() / np.sqrt(len(d)), best[0]) and all(d[m].mean() >= -.005 for m in (lone, ~lone) if m.any()): best = float(d.mean()), c
    return best
if __name__ == '__main__':
    quarter, scale = int(sys.argv[1]), float(sys.argv[2]); t0 = time.time(); trees, draws = (100, 4) if scale >= 1 else (5, 2); P, _, B = ex21.load(); K, N = {}, {}
    for p in ex18.find('ex23m-?.pkl'):      # the ladder for practice sets 0 to 59, measured for EX23
        q = pickle.load(open(p, 'rb')); assert not q['errors'], p; K.update({tuple(r['key']): dict(way=r['way'], lad=r['M'][:, 0], near=r['M'][:, 1], says=r['ladder'], groups=r['groups']) for r in q['rows'] if r['where'] == 'P'})
    for p in ex18.find('ex24m-?.pkl'):
        q = pickle.load(open(p, 'rb')); assert not q['errors'], (p, q['errors'])
        for r in q['sets']:
            if r['rows']: x = r['rows'][-1]; N[tuple(r['key'])] = dict(ex21.row(x['part'], x['name'], x['i'], x['k'], x['names'], x['ar'], x['F'], x['rep'], x['number']), L=r['ladder'])
            else: K[tuple(r['key'])] = r['ladder']
    def ready(q, r, way, l):
        one = np.array([h == 'one' for h in r['names']]); k = np.rint(np.exp(r['num'][:, 0].astype(float))).astype(int); assert l['way'] == way and len(l['lad']) == len(k) and one.sum() == 1 and (abs(np.log(k / np.maximum(l['groups'], 1))) > .05).mean() < .03, q; says = float(l['says'] == 1); lad, near = np.where(one, 0, l['lad']).astype(float), np.where(one, 0, l['near']).astype(float)
        return dict(name=q[1], i=q[2], k=r['k'], ar=r['ar'], names=r['names'], one=one, groups=k, lad=lad, says=says, ladder=int(l['says']), DW=r['num'], CL=np.hstack([r['num'], np.c_[lad, near, np.full(len(k), says)]]).astype(np.float32), said=r.get('said'), truth=r.get('truth'))
    def see(S): return {q: ready(q, dict(v.get('W2', v['W0']), truth=v['W0'].get('truth')), 'W2' if 'W2' in v else 'W0', K[q]) for q, v in S.items() if q in K}
    want = {q for q in P if q[1] in KINDS}; P = see({q: v for q, v in P.items() if q in want and (scale >= 1 or q[2] < 3 or 60 <= q[2] < 63)}); O = see(B); N = {q: ready(q, r, r['L']['way'], r['L']) for q, r in N.items()}; assert scale < 1 or (len(P), len(N), len(O)) == (2250, 960, 76), (len(P), len(N), len(O)); print('practice', len(P), 'new', len(N), 'other', len(O), f'at {time.time() - t0:.0f} s', flush=True); out, chosen = [], {}
    def fit(L, v, use, s): return ExtraTreesRegressor(trees, min_samples_leaf=5, max_features=.4, n_jobs=-1, random_state=s).fit(np.concatenate([r[v][u] for r, u in zip(L, use)]), np.concatenate([r['ar'][u] for r, u in zip(L, use)]), sample_weight=np.concatenate([np.full(len(u), 1 / len(u)) for u in use]))
    def by_tree(f, S):
        for a in range(0, len(S), 60):
            C = S[a:a + 60]; at = np.cumsum([0, *(len(r['ar']) for r in C)]); X = np.concatenate([r['DW'] for r in C]).astype(np.float32); Y = np.stack([t.predict(X) for t in f.estimators_]).astype(np.float32)
            for x, y in zip(at, at[1:]): yield Y[:, x:y]
    save = lambda done: json.dump(dict(quarter=quarter, scale=scale, trees=trees, draws=draws, finished=done, records=out, chosen=chosen), open(f'ex24-{quarter}.json', 'w'))
    for away in GROUPS[quarter::4]:
        T = [r for r in N.values() if r['name'] in away] if away else list(O.values()); part = ['T'] * len(T) if away else [q[0] for q in O]; L = [dict(r) for r in P.values() if r['name'] not in away]; kinds = sorted({r['name'] for r in L}); units = list(dict.fromkeys(tuple(f for f in PAIR.get(f, (f,)) if f in kinds) for f in kinds)); new = [dict(part=p, name=r['name'], i=r['i'], k=r['k'], best=float(r['ar'].max()), ladder=r['ladder'], truth=r['truth']) for p, r in zip(part, T)]; log = []
        for d in range(draws):
            g = np.random.default_rng([24, d]); use = [np.sort(g.permutation(len(r['ar']))[:ex21.MOST]) for r in L]; u = [units[j] for j in g.permutation(len(units))]
            for a in range(4):
                fold = {f for q in u[a::4] for f in q}; I = [j for j, r in enumerate(L) if r['name'] not in fold]; Z = [L[j] for j in I]; f = fit(Z, 'DW', [use[j] for j in I], d); h = Lift(Z, *HINT); Q = [r for r in L if r['name'] in fold]
                for r, y in zip(Q, by_tree(f, Q)): r['s'], r['d'], r['L'] = y.mean(0), unsure(y), h(r)
            gain, c = strength(L); h = Lift(L, *HINT); f = fit(L, 'DW', use, d); e = fit(L, 'CL', use, d); log.append([c, round(gain, 4)])
            for a, r, y in zip(new, T, by_tree(f, T)):
                s = y.mean(0); J = dict(DW=int(s.argmax()), SL=pick(s, unsure(y), h(r), c, 1.), CL=int(e.predict(r['CL']).argmax()))
                for v, j in J.items(): [a.setdefault(v + x, []).append(z) for x, z in (('', float(r['ar'][j])), ('_groups', int(r['groups'][j])), ('_chosen', r['names'][j]), *([('_labels', r['said'][r['names'][j]])] if a['part'] == 'R' else []))]
        out += new; chosen['+'.join(away) or 'other'] = dict(strength=log, kinds=kinds, practice=len(L)); print('+'.join(away) or 'other', len(T), *(f'{v} {np.mean([np.mean(a[v]) for a in new]):.3f}' for v in H if away and new), 'strength', log, f'at {time.time() - t0:.0f} s', flush=True); save(False)
    save(True); print('done', f'{time.time() - t0:.0f} s')
