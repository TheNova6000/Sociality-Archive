"""EX21, the long run, judging.   ex21.py <quarter 0 to 3> <scale> <processors>   (Kaggle)
A = the judge of EX14 (83 measures, practice on shapes); D = 93 measures, practice on shapes and tables; DW = D with category columns left out (W2). Practice: every set measured before EX21, 150 of each of 15 kinds (drops never). Tested only on FRESH sets; kinds left out as in ex18.py. A one forest, D and DW three.
The development, real and empty sets are judged once, by judges that practised on all 15 kinds. Practice uses at most 120 answers of a set (drawn once), each set of weight one. Writes ex21-<quarter>.json."""
import json, pickle, sys, time, numpy as np, ex18
from sklearn.ensemble import ExtraTreesRegressor
H = {'A': 1, 'D': 3, 'DW': 3}; GROUPS = [*ex18.PAIRS, *((f,) for f in ex18.TAB), ('drops',), ()]; MOST = 120
col = lambda F, s: np.c_[np.full(len(F), np.log(s)), F[:, 0] - np.log(s), abs(F[:, 0] - np.log(s))]
def row(part, name, i, k, names, ar, F, rep, number, **more): F = np.asarray(F, np.float32); return dict(part=part, name=name, i=int(i), k=k, names=list(names), ar=np.asarray(ar, float), num=np.nan_to_num(np.hstack([F, rep, col(F, number)])).astype(np.float32), **more)
def load():
    """-> practice, fresh and other sets, each {(part, name, i): {'W0': row, 'W2': row if it has category columns}}"""
    P, N, O, S = {}, {}, {}, {}
    for r in ex18.load():
        if r['name'] != 'drops': P['T', r['name'], r['i']] = {'W0': dict(part='T', name=r['name'], i=r['i'], k=r['k'], names=r['names'], ar=r['ar'], num=np.nan_to_num(r['num']))}
    for t in ('ex15', 'ex16'):
        Z = np.load(ex18.find(f'{t}-table.npz')[0]); at = np.r_[0, np.cumsum(Z['rows'])]; F, v, a = Z['F'], Z['ar'], Z['names']
        for i, s in enumerate(Z['sets']): p, f, no, _, _, k = s.split('|'); S[p, f, int(no)] = F, v, a, slice(at[i], at[i + 1]), json.loads(k)
    for r in pickle.load(open(ex18.find('ex20bm.pkl')[0], 'rb'))['rows']:      # the first 60 `steps` with W2, from EX20
        if r['name'] == 'steps' and r['way'] == 'W2' and ('T', 'steps', r['i']) in P and r['cats']: P['T', 'steps', r['i']]['W2'] = dict(part='T', name='steps', i=r['i'], k=r['k'], names=r['names'], ar=np.asarray(r['ar'], float), num=np.nan_to_num(r['num']))
    for p in ex18.find('ex21m-?.pkl'):
        B = pickle.load(open(p, 'rb')); assert not B['errors'], (p, B['errors'])
        for r in B['rows']:
            q = r['part'], r['name'], r['i']; more = dict(said=r['answers'], truth=r.get('truth')) if r['part'] == 'R' else {}
            if 'F' in r: x = row(*q, r['k'], r['names'], r['ar'], r['F'], r['rep'], r['number'], **more)
            else: G, y, n, j, k = S[q]; assert n[j].tolist() == r['names'], q; x = row(*q, k, r['names'], y[j], G[j], r['rep'], r['number'], **more)
            (N if B['part'] < 3 else P if r['part'] == 'T' else O).setdefault(q, {})[r['way']] = x
    return P, N, O
if __name__ == '__main__':
    quarter, scale = int(sys.argv[1]), float(sys.argv[2]); t0 = time.time(); trees = 100 if scale >= 1 else 5; P, N, O = load(); g = np.random.default_rng(21); print('practice', len(P), 'fresh', len(N), 'other', len(O), 'with category columns', [sum('W2' in v for v in q.values()) for q in (P, N, O)], f'at {time.time() - t0:.0f} s', flush=True); out, used = [], {}
    pick = lambda v, h: v.get('W2', v['W0']) if h == 'DW' else v['W0']
    for v in P.values():
        for r in v.values(): r['use'] = np.sort(g.permutation(len(r['ar']))[:MOST])
    save = lambda done: json.dump(dict(quarter=quarter, scale=scale, trees=trees, finished=done, records=out, used=used), open(f'ex21-{quarter}.json', 'w'))
    for away in GROUPS[quarter::4]:
        T = [q for q in N if q[1] in away] if away else list(O); Q = N if away else O; R = [dict(part=p, name=f, i=i, k=Q[p, f, i]['W0']['k'], categories='W2' in Q[p, f, i], best0=float(Q[p, f, i]['W0']['ar'].max()), best1=float(pick(Q[p, f, i], 'DW')['ar'].max()), truth=Q[p, f, i]['W0'].get('truth')) for p, f, i in T]
        for h, seeds in H.items():
            L = [pick(v, h) for q, v in P.items() if q[1] in (set(ex18.SHAPES) | (set(ex18.TAB) if h != 'A' else set())) - set(away)]; cut = (lambda M: M[:, :83]) if h == 'A' else (lambda M: M); X = np.concatenate([cut(r['num'][r['use']]) for r in L]); y = np.concatenate([r['ar'][r['use']] for r in L]); w = np.concatenate([np.full(len(r['use']), 1 / len(r['use'])) for r in L]); used[('+'.join(away) or 'other') + ' ' + h] = [len(L), sorted({r['name'] for r in L})]
            for s in range(seeds):
                m = ExtraTreesRegressor(trees, min_samples_leaf=5, max_features=.4, n_jobs=-1, random_state=s).fit(X, y, sample_weight=w)
                for q, a in zip(T, R): r = pick(Q[q], h); j = int(m.predict(cut(r['num'])).argmax()); [a.setdefault(h + e, []).append(x) for e, x in (('', float(r['ar'][j])), ('_groups', int(np.exp(float(r['num'][j, 0])) + .5)), ('_chosen', r['names'][j]), *([('_labels', r['said'][r['names'][j]])] if q[0] == 'R' else []))]
                del m
            print('+'.join(away) or 'other', h, len(R), round(float(np.mean([np.mean(a[h]) for a in R])), 3) if R else '', 'practice rows', len(X), f'at {time.time() - t0:.0f} s', flush=True)
        out += R; save(False)
    save(True); print('done', f'{time.time() - t0:.0f} s')
