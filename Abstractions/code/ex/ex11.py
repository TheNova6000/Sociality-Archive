"""EX11: a judge that learns which of many answers is right. Plan: docs/experiment-log-ex.md, EX11.   ex11.py <seed> <scale> <processors>
scale x 1500 made-up sets for training (worlds.py), the 32 development sets, the 9 real sets, EX1's 35 empty sets. scale < 1: stand-ins for the 32 sets, no download.
Writes ex11-table.npz (every answer's measures and true AR, for all sets), ex11.json (choices and scores)."""
import json, os, sys, time, traceback, warnings
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
from multiprocessing import Pool
from sklearn.ensemble import ExtraTreesRegressor, RandomForestClassifier
from sklearn.metrics import adjusted_rand_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
import answers as Q, battery as A, panel, worlds as W
from ex1 import EMPTY, empty
warnings.filterwarnings('ignore')
REAL = ('iris', 'wine', 'cancer', 'digits', 'seeds', 'glass', 'ecoli', 'yeast', 'penguins')
ar = lambda a, b: float(adjusted_rand_score(a, b))

def told(X, y):
    """AR of a classifier that is TOLD the labels of the other four fifths: a guide to what the data can give."""
    o = {}
    for m, c in (('forest', RandomForestClassifier(300, random_state=0)), ('svm', make_pipeline(StandardScaler(), SVC()))): p = cross_val_predict(c, X, y, cv=StratifiedKFold(5, shuffle=True, random_state=0)); o[m] = ar(y, p); o[m + ' accuracy'] = float((p == y).mean())
    return o

def one(job):
    part, name, i, seed, scale = job; t = time.time(); extra = {}
    try:
        if part == 'T': X, y = W.make(name, np.random.default_rng([seed, i, W.FAMILIES.index(name)])); labs = [y]
        elif part == 'B': X, labs, _ = A.load(name) if scale >= 1 else A.standin(name, seed + i)
        elif part == 'E': X = empty(name, np.random.default_rng([8101 + i, sum(map(ord, 'empty:' + name))])); labs = [np.ones(len(X), int)]
        else: X, y = panel.load(name, 8101); y = np.unique(y, return_inverse=True)[1] + 1; labs = [y]; extra['told'] = told(X, y)
        X = Q.scaled(X); P, *rest = Q.propose(X); names, F = Q.measure(X, P, *rest); a = [max(ar(y[y > 0], P[p][y > 0]) for y in labs) for p in names]
        keep = {} if part == 'T' else dict(answers={p: P[p].astype(np.uint8 if P[p].max() < 256 else np.int32) for p in names})
        return dict(part=part, name=name, i=i, n=len(X), d=X.shape[1], k=[len(set(y[y > 0])) for y in labs], names=names, F=F, ar=a, seconds=round(time.time() - t, 1), **extra, **keep)
    except Exception: return dict(part=part, name=name, i=i, error=traceback.format_exc())

def model(rows, trees=400): return ExtraTreesRegressor(trees, min_samples_leaf=5, max_features=.4, n_jobs=-1, random_state=0).fit(np.concatenate([r['F'] for r in rows]), np.concatenate([r['ar'] for r in rows]), sample_weight=np.concatenate([np.full(len(r['ar']), 1 / len(r['ar'])) for r in rows]))
def choose(m, r): p = m.predict(r['F']); j = int(np.argmax(p)); return j, float(p[j])
def simple(r, col, one=-9.):                                          # the best answer by one measure, never "one group"
    v = np.where(np.array(r['names']) == 'one', -np.inf, r['F'][:, Q.COLUMNS.index(col)]); return r['ar'][int(np.argmax(v))]
def beside(r):
    h = [r['ar'][j] for j, p in enumerate(r['names']) if p == 'hdbscan 0.01']; return dict(sil=simple(r, 'sil'), dunn=simple(r, 'dunn'), best=max(r['ar']), hdb=h[0] if h else None)

if __name__ == '__main__':
    seed, scale, procs = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); R = []
    if seed >= 9000: raise SystemExit('development only')
    m = max(2, int(round(150 * scale))); jobs = [('B', b, 0, seed, scale) for b in (A.DEV if scale >= 1 else ('blobs', 'ring', 'noisy', 'stretched'))] + [('R', b, 0, seed, scale) for b in (REAL if scale >= 1 else ('iris', 'wine'))] + [('E', k, i, seed, scale) for k in EMPTY for i in range(5 if scale >= 1 else 1)] + [('T', f, i, seed, scale) for i in range(m) for f in W.FAMILIES]
    print(len(jobs), 'sets', flush=True)
    with Pool(procs) as pool:
        for r in pool.imap_unordered(one, jobs, chunksize=1):
            R.append(r)
            if 'error' in r: print('ERROR', r['part'], r['name'], r['i'], r['error'][-400:], flush=True)
            elif r['part'] != 'T' or len(R) % 50 == 0: print(r['part'], r['name'], r['n'], 'answers', len(r['ar']), 'best %.2f' % max(r['ar']), r['seconds'], 's', f'at {time.time() - t0:.0f} s', flush=True)
    G = [r for r in R if 'error' not in r]; T = [r for r in G if r['part'] == 'T']; rest = [r for r in G if r['part'] != 'T']; G.sort(key=lambda r: (r['part'], r['name'], r['i']))
    np.savez_compressed('ex11-table.npz', F=np.concatenate([r['F'] for r in G]).astype(np.float16), ar=np.concatenate([r['ar'] for r in G]).astype(np.float32), rows=np.array([len(r['ar']) for r in G]), sets=np.array([f"{r['part']}|{r['name']}|{r['i']}|{r['n']}|{r['d']}|{r['k']}" for r in G]), names=np.concatenate([r['names'] for r in G]), columns=np.array(Q.COLUMNS))
    out = []; print('measured', len(G), 'sets at', f'{time.time() - t0:.0f} s', flush=True)
    def note(m, r, how): j, p = choose(m, r); out.append(dict(how=how, part=r['part'], name=r['name'], i=r['i'], n=r['n'], d=r['d'], k=r['k'], chosen=r['names'][j], groups=int(np.exp(r['F'][j, 0]) + .5), predicted=p, ar=r['ar'][j], **beside(r), **({'told': r['told']} if 'told' in r else {}), **({'labels': r['answers'][r['names'][j]].tolist()} if 'answers' in r else {})))
    for f in W.FAMILIES:
        m = model([r for r in T if r['name'] != f]); [note(m, r, 'left out') for r in T if r['name'] == f]; v = [o for o in out if o['name'] == f and o['part'] == 'T']; print(f"left out {f:8s} judge {np.mean([o['ar'] for o in v]):.3f} hdbscan {np.mean([o['hdb'] if o['hdb'] is not None else 0 for o in v]):.3f} sil {np.mean([o['sil'] for o in v]):.3f} best {np.mean([o['best'] for o in v]):.3f}", f'at {time.time() - t0:.0f} s', flush=True)
    m = model(T); [note(m, r, 'all') for r in rest]; imp = sorted(zip(m.feature_importances_.tolist(), Q.COLUMNS), reverse=True)[:20]
    json.dump(dict(records=out, important=imp, errors=[{k: r[k] for k in ('part', 'name', 'i', 'error')} for r in R if 'error' in r]), open('ex11.json', 'w'))
    for p, t in (('B', '32 sets'), ('R', 'real'), ('E', 'empty')): v = [o for o in out if o['part'] == p]; print(t, len(v), 'mean AR judge %.3f best %.3f' % (np.mean([o['ar'] for o in v]), np.mean([o['best'] for o in v])), [(o['name'], o['groups'], round(o['ar'], 2)) for o in v])
    print('important', [(c, round(v, 3)) for v, c in imp[:12]], '| errors', sum('error' in r for r in R), f'| {time.time() - t0:.0f} s')
