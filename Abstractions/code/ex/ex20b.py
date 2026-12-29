"""EX20, judging. Card C42, section 5.   ex20b.py <half 0 or 1> <scale> <processors>   (Kaggle)
D as in EX18; DW = D with the chosen scaling (only tables with 0/1 columns change). Three forest seeds each.
A cat- kind is tested together with its table kind; no cat- kind is ever in the practice. Writes ex20b-<half>.json."""
import glob, json, pickle, sys, time, numpy as np, ex18
from sklearn.ensemble import ExtraTreesRegressor
H = ('D', 'DW'); GROUPS = [*ex18.PAIRS, *((f, 'cat-' + f) if f != 'steps' else (f,) for f in ex18.TAB), ('drops',)]
if __name__ == '__main__':
    half, scale = int(sys.argv[1]), float(sys.argv[2]); t0 = time.time(); trees, seeds = (100, 3) if scale >= 1 else (10, 2); B = pickle.load(open(ex18.find('ex20bm.pkl')[0], 'rb')); way = B['way']; assert not B['errors'], B['errors']
    old = [r for r in ex18.load() if scale >= 1 or r['i'] < 6]; new = {(r['part'], r['name'], r['i'], r['way']): r for r in B['rows']}; cut = lambda r: dict(name=r['name'], i=r['i'], k=r['k'], ar=np.asarray(r['ar'], float), names=r['names'], num=np.nan_to_num(r['num']))
    base = {(r['name'], r['i']): cut(r) for r in old}; swap = {q: cut(new['test', *q, way]) if ('test', *q, way) in new else r for q, r in base.items()}; test0 = [cut(r) for (p, f, i, w), r in new.items() if p == 'test' and w == 'W0']; test1 = {(f, i): cut(r) for (p, f, i, w), r in new.items() if p == 'test' and w == way}; print('sets', len(base), 'cat tests', len(test0), f'at {time.time() - t0:.0f} s', flush=True); out, used = [], {}
    for away in GROUPS[half::2]:
        T0 = {q: r for q, r in base.items() if q[0] in away} | {(r['name'], r['i']): r for r in test0 if r['name'] in away}; T1 = {q: swap.get(q) or test1[q] for q in T0}; P = [dict(name=f, i=i, k=r['k'], best0=float(r['ar'].max()), best1=float(T1[f, i]['ar'].max())) for (f, i), r in T0.items()]
        for h in H:
            L = ex18.practice(list((base if h == 'D' else swap).values()), 'D', away); used['+'.join(away) + ' ' + h] = [len(L), sorted({r['name'] for r in L})]; X = np.concatenate([r['num'] for r in L]); y = np.concatenate([r['ar'] for r in L]); w = np.concatenate([np.full(len(r['ar']), 1 / len(r['ar'])) for r in L])
            for s in range(seeds):
                m = ExtraTreesRegressor(trees, min_samples_leaf=5, max_features=.4, n_jobs=-1, random_state=s).fit(X, y, sample_weight=w)
                for a in P: r = (T0 if h == 'D' else T1)[a['name'], a['i']]; j = int(m.predict(r['num']).argmax()); a.setdefault(h, []).append(float(r['ar'][j])); a.setdefault(h + '_groups', []).append(int(np.exp(float(r['num'][j, 0])) + .5)); a.setdefault(h + '_chosen', []).append(r['names'][j])
        out += P; print('+'.join(away), len(P), *(f'{h} {np.mean([np.mean(a[h]) for a in P]):.3f}' for h in H), f'at {time.time() - t0:.0f} s', flush=True); json.dump(dict(half=half, scale=scale, trees=trees, way=way, finished=False, records=out, used=used), open(f'ex20b-{half}.json', 'w'))
    json.dump(dict(half=half, scale=scale, trees=trees, way=way, finished=True, records=out, used=used), open(f'ex20b-{half}.json', 'w')); print('done', f'{time.time() - t0:.0f} s')
