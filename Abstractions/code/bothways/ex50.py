"""EX50: the frozen ladder of EX48 on 40 people nobody here has seen, beside a hidden Markov model. Card C105.   ex50.py <seed> <scale> <processors>
scale below 1 = trial: the first person of each set, one copy; scale 1 = all other people, two copies each. Kaggle downloads the data itself:
HARTH (UCI 779, Logacjov 2021) and HAR70+ (UCI 780, Ustad 2023), both CC BY 4.0. Writes ex50.json.   ex50.py check = plumbing with made-up recordings"""
import io, json, multiprocessing as mp, platform, sys, time, urllib.request, zipfile
import numpy as np
import scipy
from scipy.cluster.hierarchy import fcluster, linkage
import machine as M, bothways as B, hmm
from ex45 import score
from predict import same_memory

SETS = dict(harth='https://archive.ics.uci.edu/static/public/779/harth.zip', har70='https://archive.ics.uci.edu/static/public/780/har70.zip'); SIZE = 100          # 2 seconds at 50 a second
MOVES = ['back_x', 'back_y', 'back_z', 'thigh_x', 'thigh_y', 'thigh_z']; TABLES = {}


def table(A, label):
    n = len(A) // SIZE; W = A[:n * SIZE].astype(float).reshape(n, SIZE, -1); L = label[:n * SIZE].astype(int).reshape(n, SIZE); y = np.array([np.bincount(l).argmax() for l in L]); y[(L == y[:, None]).mean(1) < .9] = 0
    return np.hstack([W.mean(1), np.log(W.std(1) + 1e-3)]), y


def load(trial):
    import pandas as pd
    for name, url in SETS.items():
        z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(url, timeout=1200).read())); files = sorted(f for f in z.namelist() if f.endswith('.csv') and '__MACOSX' not in f); print(name, len(files), 'people', flush=True)
        for i, f in enumerate(files):
            if (i == 0) != trial: continue
            R = pd.read_csv(io.BytesIO(z.read(f)), usecols=[*MOVES, 'label']); assert not R.isna().any().any(), f; TABLES[name, f.split('/')[-1][:-4]] = X, y = table(R[MOVES].values, R['label'].values); print(name, f, 'rows', X.shape, 'activities', len(set(y) - {0}), flush=True)


def one(job):
    key, number, copy, seed = job; X, y = TABLES[key]; D = M.standard(X).astype(float); out = dict(set=key[0], person=key[1], copy=copy, rows=len(X), arms={}); s = seed + 100 * number + copy
    if copy: X = D = same_memory(D, np.random.default_rng([seed, number, copy]))
    def note(arm, nodes, t, **more): out['arms'][arm] = dict(groups=len(nodes), seconds=round(time.time() - t, 1), **more, **({} if copy else score(nodes, y)))
    t = time.time(); note('ONCE', [q for q, _ in M.find_levels(*M.translate_numbers(X), s).nodes], t)
    t = time.time(); nodes, first = B.climb(M.standard(X).astype(float), own=True, wide=True, wide_pull='best'); note('BEST', [q for q, _ in nodes], t, first=round(float(first), 3))
    for free, kind in ((False, 'alone'), (True, 'free')):
        t = time.time()
        for by, v in hmm.best_states(D, free, s).items(): note(f'HMM {kind} {by}', [np.flatnonzero(v == i) for i in range(v.max() + 1)] if v.max() else [], t)
    if not copy: k = len(set(y)); v = fcluster(linkage(M.distances(D), 'ward'), k, 'maxclust') - 1; note('KNOWN', [np.flatnonzero(v == i) for i in range(k)], time.time())
    print(out['set'], out['person'], copy, {a: v['groups'] for a, v in out['arms'].items()}, flush=True); return out


if __name__ == '__main__':
    if sys.argv[1:] == ['check']:
        g = np.random.default_rng(1); label = np.repeat([1, 7, 1, 6, 7, 8], 60 * SIZE); A = g.normal(size=(len(label), 6)) * np.where(label == 1, 1., .1)[:, None]
        for c in range(6): A[:, c] += {1: 0, 6: 1, 7: -1, 8: 2}[1] + np.array([{1: 0, 6: 1, 7: -1, 8: 2}[l] for l in label]) * (1 if c % 2 else -1)
        TABLES['made', 'one'] = X, y = table(A, label); assert X.shape == (360, 12) and set(y) == {1, 6, 7, 8}; r = one((('made', 'one'), 0, 0, 1)); one((('made', 'one'), 0, 1, 1)); assert r['arms']['BEST']['ari'] > .8 and r['arms']['HMM free BIC']['ari'] > .6, r
        print('ex50: windows, scores and all arms work; known: the ladder leaves two of the four plain activities together here (card C106), the hidden Markov model does not'); sys.exit()
    seed, trial, cpu = int(sys.argv[1]), float(sys.argv[2]) < 1, int(sys.argv[3]); t0 = time.time(); load(trial); jobs = sorted(((key, i, c, seed) for i, key in enumerate(TABLES) for c in range(2 if trial else 3)), key=lambda j: -len(TABLES[j[0]][0]))
    with mp.get_context('fork').Pool(cpu) as p: rows = list(p.imap_unordered(one, jobs))
    json.dump(dict(seed=seed, trial=trial, seconds=time.time() - t0, versions=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__), rows=rows), open('ex50.json', 'w')); print('done', len(rows), f'{time.time() - t0:.0f} s')
