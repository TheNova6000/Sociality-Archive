"""EX25, measuring: ClusBench as a check.   ex25m.py <part 0 or 1> <scale> <processors>   (Kaggle, internet)   Card C44, sections 4 and 5.
Data: github.com/DavidHofmeyr/ClusBench (CC BY 4.0; made-up copies of UCI and PMLB tables, arXiv 2606.10673). Only half A of ex25names.py; sample 1, `_original`; 1,000 rows drawn with a fixed seed; tables with over 100 columns are left out and named.
Everything ex21m.py measures for a real set, the entropy ladder, and k-means with the best silhouette (k 2 to 20, as in accuracy.py). Writes ex25m-<part>.pkl."""
import io, pickle, sys, time, traceback, urllib.parse, urllib.request, warnings, numpy as np, panel, ex21m, ex24m, ex25names
from functools import lru_cache
from multiprocessing import get_context
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
warnings.filterwarnings('ignore'); OPEN = set(ex25names.halves()['A']); LABEL = ('y', 'class', 'label', 'labels', 'target', 'cluster')
class Wide(Exception): pass
@lru_cache(4)
def table(name):
    if name not in OPEN: raise SystemExit(f'{name} is closed')
    import pandas as pd
    q = urllib.parse.quote; u = f'https://raw.githubusercontent.com/DavidHofmeyr/ClusBench/{ex25names.AT}/data/data{q(name)}_original/{q(name)}_original_1.parquet'
    for a in range(4):
        try: T = pd.read_parquet(io.BytesIO(urllib.request.urlopen(u, timeout=120).read())); break
        except OSError:
            if a == 3: raise
            time.sleep(5 * (a + 1))
    c = [v for v in T.columns if str(v).lower() in LABEL]
    if len(c) != 1: raise RuntimeError(f'label column not clear: {list(map(str, T.columns))[:4]} ... {list(map(str, T.columns))[-4:]}, {T.shape}')
    y = T[c[0]].astype(str).to_numpy(); Z = T.drop(columns=c); X = Z.to_numpy(float); i = np.sort(np.random.default_rng([25, ex25names.number(name) % 2 ** 32]).choice(len(X), min(1000, len(X)), replace=False)); X, y = X[i], y[i]; X = X[:, X.var(0) > 0]
    if X.shape[1] > 100: raise Wide(X.shape[1])
    return X, y
given = panel.load; panel.load = lambda name, seed: table(name[3:]) if name.startswith('cb:') else given(name, seed)
def one(name):
    t = time.time()
    try:
        X, y = table(name); R = ex21m.one(('R', 'cb:' + name, 0, None, None))
        if 'error' in R[0]: return dict(name=name, error=R[0]['error'])
        r = R[-1]; L = ex24m.ladder('R', 'cb:' + name, 0, r['way'], r['names'], None); ex21m.use('W0'); Z = ex21m.O.Q.scaled(X); K = [KMeans(k, n_init=10, random_state=0).fit_predict(Z) for k in range(2, 21)]; km = max(K, key=lambda l: silhouette_score(Z, l)); R[0].pop('seconds', None)
        return dict(name=name, row=r, first=R[0]['ar'], ladder=L, truth=y.tolist(), kmeans=km.tolist(), n=len(X), d=X.shape[1], classes=len(set(y)), seconds=round(time.time() - t))
    except Wide as e: return dict(name=name, wide=int(e.args[0]))
    except Exception: return dict(name=name, error=traceback.format_exc())
if __name__ == '__main__':
    part, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); todo = ex25names.halves()['A'][part::2]; todo = todo if scale >= 1 else todo[:5]; print(len(todo), 'tables of half A', flush=True); R = []
    with get_context('fork').Pool(procs) as pool:
        for r in pool.imap_unordered(one, todo, chunksize=1):
            R.append(r); print(('ERROR ' + r['name'] + ' ' + r['error'][-500:]) if 'error' in r else f"{r['name']}: {r['wide']} columns, left out" if 'wide' in r else f"{r['name']}: {r['n']} rows, {r['d']} columns, {r['classes']} classes, {len(r['row']['names'])} answers, way {r['row']['way']}, {r['seconds']} s, at {time.time() - t0:.0f} s", flush=True)
    pickle.dump(dict(part=part, scale=scale, todo=todo, blocked=ex25names.BLOCKED, tables=R), open(f'ex25m-{part}.pkl', 'wb')); print('done', sum('row' in r for r in R), 'wide', sum('wide' in r for r in R), 'errors', sum('error' in r for r in R), f'{time.time() - t0:.0f} s')
