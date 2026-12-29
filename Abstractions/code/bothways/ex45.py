"""EX45: the ladder of EX44, unchanged, on recordings of people. Card C100.   ex45.py <seed> <scale> <processors>
scale below 1 = trial: the first person of each set, one copy; scale 1 = all other people, five copies each. Kaggle downloads the data itself:
PAMAP2 (UCI 231, Reiss 2012) and MHEALTH (UCI 319, Banos 2014), both CC BY 4.0. Writes ex45.json.   ex45.py check = plumbing with made-up recordings"""
import io, json, multiprocessing as mp, platform, sys, time, urllib.request, zipfile
import numpy as np
import scipy
from scipy.cluster.hierarchy import fcluster, linkage
import machine as M, bothways as B
from ladder import fit
from predict import same_memory

ARMS, SECONDS = ['ONCE', 'OWN'], 2
SETS = dict(pamap2=dict(url='https://archive.ics.uci.edu/static/public/231/pamap2+physical+activity+monitoring.zip', find='Protocol/subject10', people=range(1, 9), speed=100, label=1, still=[4, 5, 6, 21, 22, 23, 38, 39, 40], turn=[10, 11, 12, 27, 28, 29, 44, 45, 46], sep=' '),
            mhealth=dict(url='https://archive.ics.uci.edu/static/public/319/mhealth+dataset.zip', find='mHealth_subject', people=range(1, 11), speed=50, label=23, still=[0, 1, 2, 5, 6, 7, 14, 15, 16], turn=[8, 9, 10, 17, 18, 19], sep='\t'))
TABLES = {}


def table(R, s):
    """recording (samples x columns) -> rows of 2 seconds, label of every row (0 = other or mixed)"""
    size = SECONDS * s['speed']; n = len(R) // size; label = R[:n * size, s['label']].astype(int).reshape(n, size)
    def windows(cols):
        A = R[:n * size, cols].astype(float); at = np.arange(len(A))
        for c in range(A.shape[1]):
            ok = np.isfinite(A[:, c]); A[:, c] = np.interp(at, at[ok], A[ok, c])                 # gaps: a straight line
        return A.reshape(n, size, -1)
    a, t = windows(s['still']), windows(s['turn']); X = np.hstack([a.mean(1), np.log(a.std(1) + 1e-3), np.log(t.std(1) + 1e-3)])
    y = np.array([np.bincount(l).argmax() for l in label]); y[(label == y[:, None]).mean(1) < .9] = 0
    return X, y


def load(trial):
    import pandas as pd
    for name, s in SETS.items():
        z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(s['url'], timeout=1200).read()))
        inner = [f for f in z.namelist() if f.endswith('.zip')]; z = zipfile.ZipFile(io.BytesIO(z.read(inner[0]))) if inner else z
        for p in s['people']:
            if (p == s['people'][0]) != trial: continue
            file = [f for f in z.namelist() if f.endswith((f"{s['find']}{p}.dat", f"{s['find']}{p}.log")) and '__MACOSX' not in f]; assert len(file) == 1, (name, p, file)
            R = pd.read_csv(io.BytesIO(z.read(file[0])), sep=s['sep'], header=None, dtype=np.float32).values; TABLES[name, p] = table(R, s)
            print(name, p, 'samples', R.shape, 'rows', TABLES[name, p][0].shape, 'activities', len(set(TABLES[name, p][1]) - {0}), flush=True)


def finest(nodes, n):
    """every item gets the smallest box that holds it"""
    name = np.zeros(n, int)
    for i, q in enumerate(sorted(nodes, key=len, reverse=True)): name[q] = i + 1
    return np.unique(name, return_inverse=True)[1]


def agree(a, b):
    """adjusted Rand index"""
    C = np.zeros((a.max() + 1, b.max() + 1)); np.add.at(C, (a, b), 1); two = lambda x: (x * (x - 1) / 2).sum(); s, p, q, t = two(C), two(C.sum(1)), two(C.sum(0)), len(a) * (len(a) - 1) / 2
    return float((s - p * q / t) / max((p + q) / 2 - p * q / t, 1e-12))


def score(nodes, y):
    """only rows with one known activity count"""
    seen = np.flatnonzero(y > 0); place = np.full(len(y), -1); place[seen] = np.arange(len(seen)); known = np.unique(y[seen], return_inverse=True)[1]
    inside = [place[q][place[q] >= 0] for q in nodes]; inside = [q for q in inside if len(q)]
    return dict(fit=fit(inside, known), ari=agree(finest(nodes, len(y))[seen], known), activities=int(known.max() + 1))


def run(arm, X, seed):
    if arm == 'ONCE': return [q for q, _ in M.find_levels(*M.translate_numbers(X), seed).nodes], None
    nodes, first = B.climb(M.standard(X).astype(float), own=True); return [q for q, _ in nodes], round(float(first), 3)


def mixture(X, seed, most=30):
    """textbook rival: a mixture of bells, the number of groups chosen by BIC"""
    from sklearn.mixture import GaussianMixture
    D = M.standard(X).astype(float); fits = [GaussianMixture(k, covariance_type='diag', reg_covar=1e-3, random_state=seed).fit(D) for k in range(1, most + 1)]
    return min(fits, key=lambda f: f.bic(D)).predict(D)


def one(job):
    key, copy, seed = job; X, y = TABLES[key]; out = dict(set=key[0], person=key[1], copy=copy, rows=len(X), columns=X.shape[1], arms={})
    if copy: X = same_memory(M.standard(X).astype(float), np.random.default_rng([seed, key[1], copy, len(key[0])]))
    for arm in ARMS:
        t = time.time(); nodes, first = run(arm, X, seed + key[1] + copy); out['arms'][arm] = dict(groups=len(nodes), first=first, seconds=round(time.time() - t, 2), **({} if copy else score(nodes, y)))
    name = np.unique(mixture(X, seed + key[1] + copy), return_inverse=True)[1]; out['arms']['BIC'] = dict(groups=int(name.max() + 1) if name.max() else 0, **({} if copy else score([np.flatnonzero(name == i) for i in range(name.max() + 1)], y)))
    if not copy:
        seen = y > 0; k = len(set(y));                 # the activities, and one more for "other"
        name = fcluster(linkage(M.distances(M.standard(X).astype(float)), 'ward'), k, 'maxclust') - 1; known = np.unique(y[seen], return_inverse=True)[1]
        out['arms']['KNOWN'] = dict(groups=k, **score([np.flatnonzero(name == i) for i in range(k)], y))
    print(out['set'], out['person'], copy, {a: v['groups'] for a, v in out['arms'].items()}, flush=True)
    return out


if __name__ == '__main__':
    if sys.argv[1:] == ['check']:
        g = np.random.default_rng(1); assert abs(agree(np.array([0, 0, 1, 1]), np.array([1, 1, 0, 0])) - 1) < 1e-9 and abs(agree(g.integers(3, size=5000), g.integers(3, size=5000))) < .01
        for name, s in SETS.items():
            act = np.repeat([0, 1, 2, 0, 3, 1], 40 * s['speed']); R = g.normal(size=(len(act), 54 if name == 'pamap2' else 24)).astype(np.float32); R[:, s['label']] = act
            for j, c in enumerate(s['still']): R[:, c] += np.array([0, 3, -3, 1])[act] * (1 if j % 2 else -1); R[:, c] *= np.array([1, 1, 4, 2])[act]
            R[100:300, s['still'][0]] = np.nan; X, y = table(R, s); assert np.isfinite(X).all() and X.shape == (120, 27 if name == 'pamap2' else 24) and set(y) == {0, 1, 2, 3}
            TABLES[name, 1] = X, y; r = one(((name, 1), 0, 1)); one(((name, 1), 1, 1)); assert r['arms']['OWN']['fit'] > .95, r
        print('ex45: windows, scores and arms work'); sys.exit()
    seed, trial, cpu = int(sys.argv[1]), float(sys.argv[2]) < 1, int(sys.argv[3]); t0 = time.time(); load(trial); print('loaded', f'{time.time() - t0:.0f} s', flush=True)
    jobs = [(key, c, seed) for c in range(2 if trial else 6) for key in TABLES]
    with mp.get_context('fork').Pool(cpu) as p: rows = list(p.imap_unordered(one, jobs))
    json.dump(dict(seed=seed, trial=trial, seconds=time.time() - t0, versions=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__), rows=rows), open('ex45.json', 'w')); print('done', len(rows), f'{time.time() - t0:.0f} s')
