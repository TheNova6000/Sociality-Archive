"""EX22, judging: magnets inside judge DW, and forests that vote together.   ex22.py <half 0 or 1> <scale> <processors>   (Kaggle)   Card C39, section 20.
DW as in EX21 with 60 practice sets of each kind; DWM = DW + three magnet columns; DWMs = the same columns dealt to other answers of the same set. Three forests each: every forest's own pick, and the pick by their mean score. Tested on EX21's 960 fresh sets, kinds left out as before. Writes ex22-<half>.json."""
import json, pickle, sys, time, numpy as np, ex18, ex21
from sklearn.ensemble import ExtraTreesRegressor
H = ('DW', 'DWM', 'DWMs'); GROUPS = [*ex18.PAIRS, *((f,) for f in ex18.TAB), ('drops',)]
if __name__ == '__main__':
    half, scale = int(sys.argv[1]), float(sys.argv[2]); t0 = time.time(); trees, m = (100, 60) if scale >= 1 else (5, 3); P, N, _ = ex21.load(); g = np.random.default_rng(22); K = {}; moved = 0
    for p in ex18.find('ex22m-?.pkl'):
        B = pickle.load(open(p, 'rb')); assert not B['errors'], (p, B['errors']); K.update({(r['where'], tuple(r['key'])): r for r in B['rows']})
    def rows(where, S):
        global moved; out = {}
        for key, v in S.items():
            if key[2] >= m or where == 'P' and key[1] not in (*ex18.SHAPES, *ex18.TAB): continue
            r = v.get('W2', v['W0']); k = K[where, key]; assert len(k['M']) == len(r['ar']) and k['way'] == ('W2' if 'W2' in v else 'W0'); moved += int((abs(np.log(k['groups']) - r['num'][:, 0]) > .01).sum()); q = np.array([h != 'one' for h in r['names']]); Z = k['M'].copy(); Z[q] = k['M'][q][g.permutation(q.sum())]
            out[key] = dict(name=key[1], i=key[2], k=r['k'], ar=r['ar'], names=r['names'], DW=r['num'], DWM=np.hstack([r['num'], k['M']]), DWMs=np.hstack([r['num'], Z]), use=np.sort(g.permutation(len(r['ar']))[:ex21.MOST]))
        return out
    P, N = rows('P', P), rows('N', N); print('practice', len(P), 'fresh', len(N), 'answers whose number of groups moved', moved, f'at {time.time() - t0:.0f} s', flush=True); out, used, imp = [], {}, {}
    save = lambda done: json.dump(dict(half=half, scale=scale, trees=trees, finished=done, moved=moved, records=out, used=used, important=imp), open(f'ex22-{half}.json', 'w'))
    for away in GROUPS[half::2]:
        T = [r for r in N.values() if r['name'] in away]; R = [dict(name=r['name'], i=r['i'], k=r['k'], best=float(r['ar'].max())) for r in T]; L = [r for r in P.values() if r['name'] not in away and r['name'] in (*ex18.SHAPES, *ex18.TAB)]; y = np.concatenate([r['ar'][r['use']] for r in L]); w = np.concatenate([np.full(len(r['use']), 1 / len(r['use'])) for r in L]); used['+'.join(away)] = [len(L), sorted({r['name'] for r in L})]
        for h in H:
            X = np.concatenate([r[h][r['use']] for r in L]); S = [np.zeros(len(r['ar'])) for r in T]; add = lambda a, e, r, j: [a.setdefault(h + e + x, []).append(v) for x, v in (('', float(r['ar'][j])), ('_groups', int(np.exp(float(r['DW'][j, 0])) + .5)), ('_chosen', r['names'][j]))]
            for s in range(3):
                f = ExtraTreesRegressor(trees, min_samples_leaf=5, max_features=.4, n_jobs=-1, random_state=s).fit(X, y, sample_weight=w); imp['+'.join(away) + f' {h} {s}'] = f.feature_importances_[-3:].round(4).tolist()
                for r, a, c in zip(T, R, S): v = f.predict(r[h]); c += v; add(a, ' one', r, int(v.argmax()))
            for r, a, c in zip(T, R, S): add(a, ' vote', r, int(c.argmax()))
        out += R; print('+'.join(away), len(R), *(f"{h} {np.mean([a[h + ' vote'][0] for a in R]):.3f}" for h in H) if R else '', f'at {time.time() - t0:.0f} s', flush=True); save(False)
    save(True); print('done', f'{time.time() - t0:.0f} s')
