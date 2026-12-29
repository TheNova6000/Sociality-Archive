"""Three ways to scale tables with category columns, judged by judge D. Card C42, section 4.   look79k.py <0> <scale> <processors>   (Kaggle)
Sets: EX18's 60 `steps`; 15 new sets each of cat-bent, cat-overlap, cat-long, cat-skewed (seed 8904): the table kind plus 1 to 3 category variables, leaning weakly or strongly to the groups.
W0 as now, W1 half weight, W2 category columns left out. The judge never practised on the kind, nor on steps. Writes look79k.json."""
import json, sys, time, traceback, numpy as np, adequate, answers, answers2, ex18, ex18m, mixed, worlds3
from multiprocessing import get_context
M, X17 = ex18m.M, ex18m.X; WAYS = ('W0', 'W1', 'W2'); BASE = ('bent', 'overlap', 'long', 'skewed'); old = adequate.SCALE
class Cat:
    @staticmethod
    def make(f, r):
        X, y = worlds3.make(f[4:], r); g = np.unique(y, return_inverse=True)[1]; lean = .15 if r.random() < .5 else .6; C = []
        for _ in range(int(r.integers(1, 4))): b = int(r.integers(2, 6)); p = r.dirichlet(np.full(b, lean), g.max() + 1); C.append(np.eye(b)[np.array([r.choice(b, p=p[a]) for a in g])])
        X = np.hstack([X, *C]); X = X[:, X.std(0) > 1e-9]; X = X * np.exp(r.normal(0, 1, X.shape[1])); return X[:, r.permutation(X.shape[1])], y
ex18m.FRESH.update({'steps': (worlds3, 64), **{'cat-' + f: (Cat, 90 + i) for i, f in enumerate(BASE)}})
def use(way):
    f = {'W0': mixed.plain, 'W1': mixed.scaled, 'W2': lambda X: mixed.scaled(X, 'out')}[way]; answers.scaled = answers2.scaled = f; adequate.SCALE = old if way == 'W0' else lambda X: f(X) if len(mixed.variables(X)) else old(X)
def one(job):
    f, i, way, *other = job; t = time.time()
    try:
        ex18m.SEED = seed = other[0] if other else X17.TABLES if f == 'steps' else 8904; use(way); D = ex18m.fresh(f, i)[0]; V = mixed.variables(D); c = adequate.smallest(D); a = M.one(('T', f, i, seed, 1))
        if 'error' in a: return dict(name=f, i=i, way=way, error=a['error'])
        b = X17.one(('T', f, i, a['names'], a['F'][:, :3].astype(float).tolist()))
        if 'error' in b: return dict(name=f, i=i, way=way, error=b['error'])
        k = a['F'][:, 0].astype(float); return dict(name=f, i=i, way=way, n=len(D), d=D.shape[1], cats=len(V), k=a['k'], ar=np.array(a['ar'], float), names=a['names'], number=c, moved=b['missing'] + b['moved'], num=np.hstack([a['F'], b['F'], np.c_[np.full(len(k), np.log(c)), k - np.log(c), abs(k - np.log(c))]]).astype(np.float32), seconds=time.time() - t)
    except Exception: return dict(name=f, i=i, way=way, error=traceback.format_exc())
if __name__ == '__main__':
    scale, procs = float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); a, b = max(2, round(60 * scale)), max(1, round(15 * scale)); trees = 100 if scale >= 1 else 10
    jobs = [('cat-' + f, i, w) for f in BASE for i in range(b) for w in WAYS] + [('steps', i, w) for i in range(a) for w in (WAYS if scale < 1 else WAYS[1:])]; print(len(jobs), 'measurings', flush=True); R, bad = [], []
    with get_context('fork').Pool(procs) as pool:
        for r in pool.imap_unordered(one, jobs, chunksize=1):
            (bad if 'error' in r else R).append(r)
            if 'error' in r: print('ERROR', r['name'], r['i'], r['way'], r['error'][-400:], flush=True)
            if (len(R) + len(bad)) % 20 == 0: print(len(R), 'done,', len(bad), f'errors at {time.time() - t0:.0f} s', flush=True)
            if len(bad) > 10: raise SystemExit('too many errors')
    use('W0'); P = [r for r in ex18.load() if scale >= 1 or r['i'] < 6]; print('practice sets', len(P), f'at {time.time() - t0:.0f} s', flush=True); out = []; same = []
    for r in P:
        if r['name'] == 'steps' and r['i'] < a and scale >= 1: R.append(dict(name='steps', i=r['i'], way='W0', n=0, d=0, cats=-1, k=r['k'], ar=r['ar'], names=r['names'], number=r['number'], moved=0, num=r['num']))
        if scale < 1: same += [float(abs(np.nan_to_num(q['num']) - np.nan_to_num(r['num'])).max()) for q in R if q['name'] == 'steps' and q['i'] == r['i'] == q['i'] and r['name'] == 'steps' and q['way'] == 'W0' and q['num'].shape == r['num'].shape]
    print('largest difference to the saved steps table', same, flush=True)
    for f in ('steps', *('cat-' + b for b in BASE)):
        for s in range(3 if scale >= 1 else 1):
            L = ex18.practice(P, 'D', ('steps', f.replace('cat-', ''))); m = ex18.ExtraTreesRegressor(trees, min_samples_leaf=5, max_features=.4, n_jobs=-1, random_state=s).fit(np.concatenate([r['num'] for r in L]), np.concatenate([r['ar'] for r in L]), sample_weight=np.concatenate([np.full(len(r['ar']), 1 / len(r['ar'])) for r in L]))
            for r in [r for r in R if r['name'] == f]: j = int(m.predict(np.nan_to_num(r['num'])).argmax()); out.append(dict(name=f, i=r['i'], way=r['way'], forest=s, k=r['k'], cats=r['cats'], ar=float(r['ar'][j]), best=float(r['ar'].max()), groups=int(np.exp(float(r['num'][j, 0])) + .5), chosen=r['names'][j], number=int(r['number']), moved=int(r['moved'])))
        print(f, {w: round(float(np.mean([o['ar'] for o in out if o['name'] == f and o['way'] == w])), 3) for w in WAYS}, 'practice', len(L), f'at {time.time() - t0:.0f} s', flush=True)
        json.dump(dict(scale=scale, finished=False, errors=len(bad), records=out), open('look79k.json', 'w'))
    json.dump(dict(scale=scale, finished=True, errors=len(bad), records=out), open('look79k.json', 'w')); print('done errors', len(bad), f'{time.time() - t0:.0f} s')
