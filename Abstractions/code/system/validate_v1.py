"""Validation of system version 1 on every test family. For each kept group: is it real (matches a known group at Jaccard 0.9,
0.8 on real data) and which labels does it carry? A good label is common on real groups and rare on false ones.
   validate_v1.py <part: gauss | shapes | planted | binary | real> <seed> <repeats>   (real downloads Zoo and frogs: Kaggle)"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(v, '1')
here = os.path.dirname(os.path.abspath(__file__))
for f in ('a09', 'a10', 'a13', 'a14'): sys.path.insert(1, os.path.join(here, '..', f))
import time
from collections import Counter
import numpy as np
import levels_v1 as L, json
CFG = json.loads(os.environ.get('LEVELS_CFG', '{}'))   # loop 5: run any variant

def judge(R, truth, need=.9):
    """truth: list of item sets (may be empty). Returns per kept group (real?, labels)."""
    return [(any(len(set(g['items']) & T) >= need * len(set(g['items']) | T) for T in truth), (g['bordered'], g['change'], g['margins'], bool(g.get('island')), bool(g.get('replicated')))) for g in R['groups']]

def summary(name, rows, found, total, sets, sets_false):
    real = [l for r, l in rows if r]; false = [l for r, l in rows if not r]
    share = lambda xs, i: f'{sum(x[i] for x in xs)}/{len(xs)}' if xs else '-'
    return (f'  {name:30s} sets with a false group {sets_false}/{sets} | true found {found}/{total} | kept groups real {len(real)}, false {len(false)} | '
            f'labels bordered/change/margins/island on REAL {share(real, 0)} {share(real, 1)} {share(real, 2)} {share(real, 3)} rep {share(real, 4)} | on FALSE {share(false, 0)} {share(false, 1)} {share(false, 2)} {share(false, 3)} rep {share(false, 4)}')

def run(name, cases):
    rows, found, total, sf = [], 0, 0, 0
    for X, truth, seed in cases:
        R = L.find_levels(X, seed=seed, replicate=bool(os.environ.get('REPLICATE')), **CFG); j = judge(R, truth); rows += j; sf += any(not r for r, _ in j)
        found += sum(any(len(set(g['items']) & T) >= .9 * len(set(g['items']) | T) for g in R['groups']) for T in truth); total += len(truth)
    return summary(name, rows, found, total, len(cases), sf)

def two(rng, d, dist):
    u = rng.normal(size=d); u /= np.linalg.norm(u); y = np.arange(240) % 2
    return rng.normal(size=(240, d)) + np.outer(y - .5, u) * dist, [set(np.flatnonzero(y == g).tolist()) for g in (0, 1)]

def part_gauss(seed, reps):
    out = []
    for d in (2, 10, 22):
        out.append(run(f'one Gaussian d{d}', [(np.random.default_rng([seed, r, d]).normal(size=(240, d)), [], seed + r) for r in range(reps)]))
        for dist in (4., 5., 6.):
            out.append(run(f'two Gaussians {dist:.0f} apart d{d}', [(*two(np.random.default_rng([seed, r, d, int(dist)]), d, dist), seed + r) for r in range(reps)]))
    return out

def part_onefeat(seed, reps):
    """Loop 5 X46 (E29 control gap): two groups apart in feature 1 only, the other features pure noise; the noise features
    get random units (sd 0.1 to 10, log-uniform) so a method must still handle mixed units. Also a no-group case with the
    same mixed units."""
    out = []
    def make(rng, d, dist):
        y = np.arange(240) % 2; X = rng.normal(size=(240, d)); X[:, 0] += (y - .5) * dist
        X *= np.exp(rng.uniform(np.log(.1), np.log(10), d)); return X, [set(np.flatnonzero(y == g).tolist()) for g in (0, 1)]
    for d in (5, 10, 22):
        out.append(run(f'one Gaussian mixed units d{d}', [(np.random.default_rng([seed, r, d]).normal(size=(240, d)) * np.exp(np.random.default_rng([seed, r, d, 9]).uniform(np.log(.1), np.log(10), d)), [], seed + r) for r in range(reps)]))
        for dist in (4., 6., 8.):
            out.append(run(f'groups in 1 feature {dist:.0f} apart d{d}', [(*make(np.random.default_rng([seed, r, d, int(dist)]), d, dist), seed + r) for r in range(reps)]))
    return out

def part_planted(seed, reps):
    import data; out = []
    for d in (2, 10, 22):
        for lv in (1, 2, 3):
            cases = []
            for r in range(reps):
                X, labs = data.planted(np.random.default_rng([seed, r, d, lv]), 240, d, lv, ratio=float(os.environ.get('PLANTED_RATIO', 4)))   # X10: ratio switch
                cases.append((X, [set(np.flatnonzero(l == g).tolist()) for l in labs for g in np.unique(l)], seed + r))
            out.append(run(f'planted d{d} levels {lv}', cases))
    return out

def part_shapes(seed, reps):
    import data, splits; out = []
    for d in (2, 10):
        for kind in splits.EMPTY + splits.NEW:
            cases = []
            for r in range(reps):
                rng = np.random.default_rng([seed, r, d, sum(map(ord, kind))])
                cases.append((data.empty(rng, kind, 240, d) if kind in splits.EMPTY else splits.new_shape(rng, kind, 240, d), [], seed + r))
            out.append(run(f'shape {kind} d{d}', cases))
    return out

def part_binary(seed, reps):
    import copula; cases1, cases2 = [], []
    for r in range(reps):
        rng = np.random.default_rng([seed, r]); cases1.append((copula.binary_one(rng), [], seed + r))
        X, y = copula.binary_classes(rng); cases2.append((X, [set(np.flatnonzero(y == g).tolist()) for g in range(4)], seed + r))
    return [run('yes/no one population', cases1), run('yes/no 4 classes', cases2)]

def part_real(seed, reps):
    import io, urllib.request, zipfile, pandas as pd, frogs
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen('https://archive.ics.uci.edu/static/public/111/zoo.zip', timeout=120).read()))
    Z = pd.read_csv(io.BytesIO(z.read('zoo.data')), header=None); X = Z.iloc[:, 1:17].to_numpy(float); y = Z[17].to_numpy(); out = []
    for dirs in (True, False):
        R = L.find_levels(X, seed=seed, directions=dirs); T = [set(np.flatnonzero(y == g).tolist()) for g in np.unique(y) if (y == g).sum() >= 5]
        f = sum(any(len(set(g['items']) & t) >= .8 * len(set(g['items']) | t) for g in R['groups']) for t in T)
        out.append(f'  Zoo directions={dirs}: {len(R["groups"])} groups, classes found {f}/{len(T)}; {R["note"]}')
        for g in R['groups']: out.append(f'      group size {g["size"]:3d} parent {g["parent"]} classes {dict(Counter(y[g["items"]]))} bordered {g["bordered"]} change {g["change"]} margins {g["margins"]}')
    X0, Y = frogs.load(); rec = np.unique(Y['RecordID']); u = np.searchsorted(rec, Y['RecordID'])
    for r in range(reps):
        rng = np.random.default_rng([seed, r]); i = np.concatenate([rng.permutation(np.flatnonzero(u == k))[:12] for k in range(len(rec))]); sp = np.asarray(Y['Species'])[i]
        R = L.find_levels(X0[i], seed=seed + r); T = [set(np.flatnonzero(sp == g).tolist()) for g in np.unique(sp)]
        f = sum(any(len(set(g['items']) & t) >= .8 * len(set(g['items']) | t) for g in R['groups']) for t in T)
        out.append(f'  frogs repeat {r}: {len(R["groups"])} groups, species found {f}/10, labels (b/c/m) on kept groups: {Counter((g["bordered"], g["change"], g["margins"]) for g in R["groups"])}; {R["note"]}')
    return out

if __name__ == '__main__':
    part, seed, reps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); t = time.time()
    print('\n'.join(globals()['part_' + part](seed, reps))); print(f'  ({part}, seed {seed}, {reps} repeats, {time.time() - t:.0f} s)', flush=True)
