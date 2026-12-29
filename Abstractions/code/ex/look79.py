"""Three ways to scale tables with category columns, everything measured again. Card C42, section 3.   look79.py measure <part> <parts> <sets>  |  look79.py judge <parts>"""
import json, pickle, sys, time, numpy as np, adequate, answers, answers2, ex18, ex18m, mixed, worlds3
from sklearn.ensemble import ExtraTreesRegressor
M, X17 = ex18m.M, ex18m.X; ex18m.FRESH['steps'] = (worlds3, 64); ex18m.SEED = X17.TABLES; WAYS = ('W0', 'W1', 'W2'); old = adequate.SCALE
def use(way):
    f = {'W0': mixed.plain, 'W1': mixed.scaled, 'W2': lambda X: mixed.scaled(X, 'out')}[way]; answers.scaled = answers2.scaled = f; adequate.SCALE = old if way == 'W0' else lambda X: f(X) if len(mixed.variables(X)) else old(X)
def one(i, way):
    use(way); D = ex18m.fresh('steps', i)[0]; c = adequate.smallest(D); a = M.one(('T', 'steps', i, ex18m.SEED, 1))
    if 'error' in a: raise RuntimeError(a['error'])
    b = X17.one(('T', 'steps', i, a['names'], a['F'][:, :3].astype(float).tolist()))
    if 'error' in b: raise RuntimeError(b['error'])
    k = a['F'][:, 0].astype(float); return dict(i=i, way=way, k=a['k'], ar=np.array(a['ar'], float), names=a['names'], num=np.hstack([a['F'], b['F'], np.c_[np.full(len(k), np.log(c)), k - np.log(c), abs(k - np.log(c))]]).astype(np.float32), number=c, moved=b['missing'] + b['moved'])
if __name__ == '__main__':
    t0 = time.time()
    if sys.argv[1] == 'measure':
        p, q, m = map(int, sys.argv[2:5]); C = [r for a in (0, 1) for r in json.load(open(f'results/ex/look78-{a}.json')) if r['cat'] and r['n'] <= 1500]; I = sorted(r['i'] for r in C)[:m][p::q]; R = [one(i, w) for i in I for w in WAYS]; pickle.dump(R, open(f'results/ex/look79-{p}.pkl', 'wb')); print('done', len(R), f'{time.time() - t0:.0f} s')
    else:
        R = [r for p in range(int(sys.argv[2])) for r in pickle.load(open(f'results/ex/look79-{p}.pkl', 'rb'))]; O = {r['i']: r for r in json.load(open('results/ex18/kaggle-ex18-1.json'))['records'] if r['name'] == 'steps'}; L = [r for (f, _), r in pickle.load(open('results/ex/look77-rows.pkl', 'rb')).items() if f != 'steps']; g = np.random.default_rng(0)
        m = ExtraTreesRegressor(100, min_samples_leaf=5, max_features=.4, n_jobs=2, random_state=0).fit(np.concatenate([r['num'] for r in L]), np.concatenate([r['ar'] for r in L]), sample_weight=np.concatenate([np.full(len(r['ar']), 1 / len(r['ar'])) for r in L])); T = {}
        for r in R: j = int(m.predict(np.nan_to_num(r['num'])).argmax()); T.setdefault(r['i'], dict(D=O[r['i']]['D'], Dbest=O[r['i']]['best'], k=r['k'])).update({r['way']: float(r['ar'][j]), r['way'] + '_best': float(r['ar'].max()), r['way'] + '_groups': int(np.exp(r['num'][j, 0]) + .5), r['way'] + '_number': r['number']})
        V = list(T.values()); ci = lambda v: (lambda v, q: '%+.3f (%+.3f to %+.3f)' % (v.mean(), *np.quantile(q, [.025, .975])))(np.array(v), np.array(v)[g.integers(0, len(v), (4000, len(v)))].mean(1)); print(len(V), 'sets', {h: round(float(np.mean([v[h] for v in V])), 3) for h in ('D', 'Dbest', *WAYS, *(w + '_best' for w in WAYS))}); print('W1-W0', ci([v['W1'] - v['W0'] for v in V]), '| W2-W0', ci([v['W2'] - v['W0'] for v in V]), '| W1-W2', ci([v['W1'] - v['W2'] for v in V]), '| best W1-W0', ci([v['W1_best'] - v['W0_best'] for v in V])); print('true, groups picked, step C number:', [(v['k'][0], *(v[w + '_groups'] for w in WAYS), *(v[w + '_number'] for w in WAYS)) for v in V]); json.dump(V, open('results/ex/look79.json', 'w'))
