"""Why does pulling back with own spreads hurt the big groups? A look with the labels, on the sets of EX46; no marks. Card C101.   look46.py <seed> <scale> <processors>
Top of the ladder, for 2 to 9 parts: Ward's names, pulled back with one common spread, pulled back with own spreads: how many bits each saves, and how well it keeps the true slow states whole.
Who moves: of the items that change their name wrongly, how wide is their true state?   Empty sets: the best height with either way of pulling.   Writes look46.json"""
import json, multiprocessing as mp, sys, time
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
import machine as M, bothways as B
from ex46 import KINDS, UNEQUAL, make


def saved(Z, name, items):
    """bits saved by this division and its height"""
    if name is None or name.max() < 1: return None
    h = B.height(Z, name, items, own=True, wide=True); return round((h['height'] - 1) * h['price'], 1), round(h['height'], 3)


def torn(name, slow):
    """share of items that lie outside the part where most of their slow state is"""
    C = np.zeros((name.max() + 1, slow.max() + 1)); np.add.at(C, (name, slow), 1); return round(1 - C.max(0).sum() / len(slow), 4)


def one(job):
    kind, k, seed = job; X, known = make(kind, np.random.default_rng([seed, k, KINDS.index(kind)])); D = M.standard(X).astype(float); at = np.arange(len(D)); tree = linkage(M.distances(D), 'ward'); out = dict(kind=kind, set=k, cuts=[])
    if known:
        slow, fine = known; size = np.array([D[fine == f].std(0).mean() for f in range(fine.max() + 1)]); rank = np.array([np.argsort(np.argsort(size[np.unique(fine[slow == slow[fine == f][0]])]))[list(np.unique(fine[slow == slow[fine == f][0]])).index(f)] for f in range(fine.max() + 1)]); out['truth'] = saved(D, slow, at)
    for q in range(2, 10):
        ward = B.tidy(fcluster(tree, q, 'maxclust')); row = dict(k=q)
        for way, name in (('ward', ward), ('common', B.hold(D, ward, at)), ('own', B.hold(D, ward, at, True))):
            row[way] = None if name is None else dict(bits=saved(D, name, at), k=int(name.max() + 1), **(dict(torn=torn(name, slow)) if known else {}))
            if known and name is not None:
                C = np.zeros((name.max() + 1, slow.max() + 1)); np.add.at(C, (name, slow), 1); out_of = name != C.argmax(0)[slow]; row[way]['who'] = [int((out_of & (rank[fine] == w)).sum()) for w in range(3)]          # tight, middle, wide
        out['cuts'].append(row)
    return out


if __name__ == '__main__':
    seed, scale, cpu = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); kinds = [*UNEQUAL, 'medium', 'hard', 'white', 'memory', 'walk', 'wave', 'trend', 'bursts']; jobs = [(kind, k, seed) for k in range(max(1, round(40 * scale))) for kind in kinds]
    if cpu > 1:
        with mp.get_context('fork').Pool(cpu) as p: rows = list(p.imap_unordered(one, jobs))
    else: rows = [one(j) for j in jobs]
    json.dump(dict(seed=seed, seconds=time.time() - t0, rows=rows), open('look46.json', 'w')); print('done', len(rows), f'{time.time() - t0:.0f} s')
