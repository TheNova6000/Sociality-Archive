"""EX23: suggest or force? The same signals after an unchanged judge, or as its columns.   ex23.py <half 0 or 1> <scale> <processors>   (Kaggle)   Card C43, sections 7 and 9.
DW = the judge without the signals. S = DW + a suggestion (suggest.py), C = DW with the same signals as columns; M magnets, L ladder, V votes for the number of groups (eigengap, HDBSCAN, BIC, ladder), A all. Every arm: the same practice rows, three forests, mean score.
What is suggested, how strongly, how far it may go where the judge is unsure, or nothing at all, is chosen on the practice kinds: four folds of kinds, judge and lifts always learned outside the fold. Control: the chosen suggestion fed with the signals of another set, five draws. Writes ex23-<half>.json."""
import json, pickle, sys, time, numpy as np, ex18, ex21
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.metrics import roc_auc_score
from suggest import Lift, choose, pick, unsure
GROUPS = [*ex18.PAIRS, *((f,) for f in ex18.TAB), ('drops',)]; PAIR = {f: p for p in ex18.PAIRS for f in p}
SIG = {'magnets answer': (lambda r: r['life'], lambda r: r['top'], False), 'magnets number': (lambda r: r['band'], lambda r: r['top'], False), 'ladder answer': (lambda r: r['lad'], lambda r: r['says'], True), 'ladder number': (lambda r: r['near'], lambda r: r['says'], True), **{h: (lambda r, h=h: r[h], lambda r, h=h: r['one by ' + h], True) for h in ('eigengap', 'hdbscan', 'bic', 'votes')}}
FAM = {'M': ('magnets answer', 'magnets number', 'magnets both'), 'L': ('ladder answer', 'ladder number', 'ladder both')}; FAM['V'] = ('eigengap', 'hdbscan', 'bic', 'votes'); FAM['A'] = (*FAM['M'], *FAM['L'], *FAM['V'], 'votes + ladder', 'votes + magnets', 'all'); ARMS = ('DW', 'CM', 'CV', 'CA')
def lifts(r, F, z=None):
    """All pushes of one set; z = another set whose signals are used instead (control)."""
    L = {}
    for h, f in F.items():
        if z is None: L[h] = f(r)
        else: v = SIG[h][0](z['r'])[~z['r']['one']]; s = np.zeros(len(r['one'])); s[~r['one']] = z['g'].choice(v, (~r['one']).sum()) if len(v) else 0.; L[h] = f(r, s, SIG[h][1](z['r']))
    m = lambda *q: np.maximum.reduce([L[h] for h in q]); L.update({'magnets both': m('magnets answer', 'magnets number'), 'ladder both': m('ladder answer', 'ladder number'), 'votes + ladder': m('votes', 'ladder answer'), 'votes + magnets': m('votes', 'magnets answer'), 'all': m(*SIG)}); return L
if __name__ == '__main__':
    half, scale = int(sys.argv[1]), float(sys.argv[2]); t0 = time.time(); trees, m = (100, 60) if scale >= 1 else (5, 3); P, N, _ = ex21.load(); g = np.random.default_rng(23); K = [{}, {}, {}]
    for a, n in enumerate(('ex22m-?.pkl', 'ex23m-?.pkl', 'ex23v-?.pkl')):
        for p in ex18.find(n):
            B = pickle.load(open(p, 'rb')); assert not B['errors'], (p, B['errors']); K[a].update({(r['where'], tuple(r['key'])): r for r in B['rows']})
    def rows(where, S):
        out = {}
        for key, v in S.items():
            if key[2] >= m or key[1] not in (*ex18.SHAPES, *ex18.TAB, 'drops'): continue
            r = v.get('W2', v['W0']); a, b, e = (q[where, key] for q in K); way = 'W2' if 'W2' in v else 'W0'; k = np.rint(np.exp(r['num'][:, 0].astype(float))).astype(int); one = np.array([h == 'one' for h in r['names']]); assert a['way'] == b['way'] == e['way'] == way and one.sum() == 1 and all((abs(np.log(k / q['groups'])) > .05).mean() < .02 for q in (a, b)), key      # spectral answers may differ a little between computers
            life = np.where(one, 0, a['M'][:, 1]).astype(float); band = np.array([life[(abs(np.log(k / q)) < .2) & ~one].mean() if ((abs(np.log(k / q)) < .2) & ~one).any() else 0. for q in k]) * ~one; x = dict(name=key[1], i=key[2], k=r['k'], ar=r['ar'], names=r['names'], one=one, groups=k, life=life, band=band, top=float(life.max()), lad=np.where(one, 0, b['M'][:, 0]).astype(float), near=np.where(one, 0, b['M'][:, 1]).astype(float), says=float(b['ladder'] == 1), use=np.sort(g.permutation(len(k))[:ex21.MOST]))
            to = lambda j: np.where(one, 0, np.exp(-abs(np.log(k / max(j, 1))))); J = [*e['votes'], b['ladder']]; x.update({h: to(j) for h, j in zip(('eigengap', 'hdbscan', 'bic'), J)}, **{'one by ' + h: float(j == 1) for h, j in zip(('eigengap', 'hdbscan', 'bic'), J)}, votes=np.mean([to(j) for j in J], 0), **{'one by votes': float(np.mean([j == 1 for j in J]))}, said=[int(j) for j in J])
            c = lambda *q: np.hstack([r['num'], np.stack([np.full(len(k), x[h]) if np.isscalar(x[h]) else x[h] for h in q], 1)]).astype(np.float32); x.update(DW=r['num'], CM=c('life', 'band', 'top'), CV=c('eigengap', 'hdbscan', 'bic', 'votes', 'one by votes'), CA=c('life', 'band', 'top', 'lad', 'near', 'says', 'eigengap', 'hdbscan', 'bic', 'votes', 'one by votes')); out[key] = x
        return out
    P, N = rows('P', P), rows('N', N); print('practice', len(P), 'fresh', len(N), f'at {time.time() - t0:.0f} s', flush=True); out, chosen = [], {}
    def fit(L, v, s): return ExtraTreesRegressor(trees, min_samples_leaf=5, max_features=.4, n_jobs=-1, random_state=s).fit(np.concatenate([r[v][r['use']] for r in L]), np.concatenate([r['ar'][r['use']] for r in L]), sample_weight=np.concatenate([np.full(len(r['use']), 1 / len(r['use'])) for r in L]))
    def trees_of(f, S, v):
        """Scores of every tree for the answers of the sets S."""
        at = np.cumsum([0, *(len(r['ar']) for r in S)]); X = np.concatenate([r[v] for r in S]).astype(np.float32); Y = np.stack([t.predict(X) for t in f.estimators_]).astype(np.float32); return [Y[:, a:b] for a, b in zip(at, at[1:])]
    save = lambda done: json.dump(dict(half=half, scale=scale, trees=trees, finished=done, records=out, chosen=chosen), open(f'ex23-{half}.json', 'w'))
    for away in GROUPS[half::2]:
        T = [r for r in N.values() if r['name'] in away]; L = [dict(r) for r in P.values() if r['name'] not in away]; kinds = sorted({r['name'] for r in L}); units = list(dict.fromkeys(tuple(f for f in PAIR.get(f, (f,)) if f in kinds) for f in kinds))
        for a in range(4):      # look-alike pairs stay in one fold
            fold = {f for u in units[a::4] for f in u}; O = [r for r in L if r['name'] not in fold]; f = fit(O, 'DW', 0); F = {h: Lift(O, *q) for h, q in SIG.items()}
            H = [r for r in L if r['name'] in fold]
            for r, y in zip(H, trees_of(f, H, 'DW')): r['s'], r['d'], r['L'] = y.mean(0), unsure(y), lifts(r, F)
        W = {h: choose(L, q) for h, q in FAM.items()}; F = {h: Lift(L, *q) for h, q in SIG.items()}; lone = np.array([r['k'][0] == 1 for r in L]); side = {h: round(float(roc_auc_score(~lone, [r['L'][h][~r['one']].max() - r['L'][h][r['one']][0] for r in L])), 3) for h in SIG}; lead = [float(np.diff(np.sort(r['s'])[-2:])[0]) for r in L]
        chosen['+'.join(away)] = dict({h: list(w[:3]) for h, w in W.items()}, practice=W['A'][3], doubt=np.quantile([np.median(r['d']) for r in L], [.1, .5, .9]).round(4).tolist(), side=side, lead=np.quantile(lead, [.1, .25, .5, .75, .9]).round(4).tolist(), kinds=kinds); new = [dict(name=r['name'], i=r['i'], k=r['k'], best=float(r['ar'].max()), said=r['said']) for r in T]; put = lambda a, h, r, j: a.update({h: float(r['ar'][j]), h + '_groups': int(r['groups'][j]), h + '_chosen': r['names'][j]}); S = {}
        for v in ARMS:
            S[v] = [np.zeros(len(r['ar'])) for r in T]
            for s in range(3):
                f = fit(L, v, s)
                if v == 'DW' and T: E = trees_of(f, T, v); Y = E if s == 0 else [np.vstack(q) for q in zip(Y, E)]; S[v] = [y.mean(0) for y in Y]
                elif v != 'DW':
                    for r, c in zip(T, S[v]): c += f.predict(r[v]) / 3
            [put(a, v, r, int(c.argmax())) for a, r, c in zip(new, T, S[v])]
        for a, r, s, y in zip(new, T, S['DW'], Y if T else []):
            Q = lifts(r, F); u = unsure(y); a['lead'] = float(np.diff(np.sort(s)[-2:])[0]); a['doubt'] = float(np.median(u))
            for h, (w, c, b, _) in W.items(): put(a, 'S' + h, r, pick(s, u, Q[w], c, b) if w else int(s.argmax()))
            w, c, b, _ = W['A']; a['SAz'] = float(np.mean([r['ar'][pick(s, u, lifts(r, F, dict(r=L[int(g.integers(len(L)))], g=g))[w], c, b)] for _ in range(5)])) if w else a['DW']
        out += new; print('+'.join(away), len(T), *(f"{h} {np.mean([a[h] for a in new]):.3f}" for h in ('DW', 'SA', 'SAz', 'CA')) if new else '', 'chosen', {h: w[:3] for h, w in W.items()}, 'side', side, f'at {time.time() - t0:.0f} s', flush=True); save(False)
    save(True); print('done', f'{time.time() - t0:.0f} s')
