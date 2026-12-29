"""Where does EX43 lose the small groups? A look with the labels, on the sets of EX43; no marks. Card C97, section 6.   look43.py <seed> <scale> <processors>
Every TRUE slow box is opened with (a) the true fast names, (b) the true names after pulling back, (c) Ward cut at the true number, (d) the same pulled back, (e) divide() as in EX43.
Empty sets: the parts of the equation for 2 to 9 parts, to see how much air is left under 1.   Writes look43.json"""
import json, multiprocessing as mp, sys, time
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.optimize import linear_sum_assignment
import machine as M, bothways as B
from ex41 import KINDS, LEVELS, make


def parts(Z, name, items):
    """decomposability and its three parts; the cost for the place on its own"""
    if name is None or name.max() < 1: return None
    h = B.height(Z, name, items); place = name.max() * Z.shape[1] / 2 * np.log2(len(Z))
    return dict(k=int(name.max() + 1), h=round(h['height'], 3), gain=round(h['height'] * h['price'], 1), names=round(h['price'] - place, 1), place=round(place, 1), changes=round(h['changes'], 4))


def wrong(name, y):
    """share of items with a wrong name after the best matching"""
    if name is None: return None
    C = np.zeros((name.max() + 1, y.max() + 1)); np.add.at(C, (name, y), 1); a, b = linear_sum_assignment(-C); return round(1 - C[a, b].sum() / len(y), 4)


def one(job):
    kind, k, seed = job; X, known = make(kind, np.random.default_rng([seed, k, KINDS.index(kind)])); D = M.standard(X).astype(float); out = dict(kind=kind, set=k, boxes=[], empty=[])
    if not known:
        at = np.arange(len(D)); tree = linkage(M.distances(D), 'ward')
        for q in range(2, 10): out['empty'].append(parts(D, B.hold(D, B.tidy(fcluster(tree, q, 'maxclust')), at), at))
        return out
    slow, fine = known
    for s in range(slow.max() + 1):
        items = np.flatnonzero(slow == s); y = B.tidy(fine[items]); q = y.max() + 1
        if len(items) < 12 or q < 2: continue
        Z = D[items]; ward = B.tidy(fcluster(linkage(M.distances(Z), 'ward'), q, 'maxclust')); pulled, held = B.hold(Z, y, items), B.hold(Z, ward, items); found, best = B.divide(Z, items)
        names = dict(true=y, true_pulled=pulled, ward=ward, ward_pulled=held, divide=found)
        out['boxes'].append(dict(n=len(items), k=int(q), smallest=int(np.bincount(y).min()), best=round(float(best), 3), **{a: dict(wrong=wrong(v, y), parts=parts(Z, v, items)) for a, v in names.items()}))
    return out


if __name__ == '__main__':
    seed, scale, cpu = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); jobs = [(kind, k, seed) for k in range(max(1, round(40 * scale))) for kind in KINDS]
    if cpu > 1:
        with mp.get_context('fork').Pool(cpu) as p: rows = list(p.imap_unordered(one, jobs))
    else: rows = [one(j) for j in jobs]
    json.dump(dict(seed=seed, seconds=time.time() - t0, rows=rows), open('look43.json', 'w')); print('done', len(rows), f'{time.time() - t0:.0f} s')
