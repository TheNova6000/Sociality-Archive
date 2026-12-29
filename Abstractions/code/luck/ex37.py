"""EX37: after the repair of the luck for counted data. Card C80.   ex37.py <seed> <scale> <processors>   (Kaggle, internet)
OLD = machine and translators of EX35. NEW = Abstractor/code/abstractor.py. Scale below 1: made-up data only.
1 nothing: data without structure, made by ANOTHER way than the luck: every word, name or trait is drawn by its frequency, independently (measured data: a bell curve)
2 the five kinds of EX35, the same items: how well are the known groups found, old and new, beside the full tree and chance
3 the ladder in words, fresh sets, old and new on the same sets"""
import json, multiprocessing as mp, os, sys, time
import numpy as np
import abstractor as A, ex35 as O
from sklearn.metrics import adjusted_rand_score
t0 = time.time(); say = lambda *a: print(*a, f'| {time.time() - t0:.0f} s', flush=True); RAW = {}


def raw(kind, real, seed):
    """the untranslated items and their known levels"""
    if (kind, real) in RAW: return RAW[kind, real]
    keep, box = {n: getattr(O, n) for n in ('from_text', 'from_code', 'from_pictures', 'from_sensors', 'from_traits')}, []
    for n in keep: setattr(O, n, lambda *a, f=keep[n]: (box.append(a), f(*a))[1])
    g = np.random.default_rng([seed, len(kind), ord(kind[0])]); V, luck, L = O.KINDS[kind](g) if real else O.made(kind, g); [setattr(O, n, f) for n, f in keep.items()]
    RAW[kind, real] = box[0], {k: np.unique(np.array(v).astype(str), return_inverse=True)[1] for k, v in L.items()}; return RAW[kind, real]
def pairs(F): return [[(w, w in set(f['calls'].split())) for w in f['names'].split()] for f in F]
def back(bags): return [dict(names=' '.join(n for n, _ in b), calls=' '.join(n for n, c in b if c)) for b in bags]
def new(kind, a):
    if kind == 'news': return A.translate_texts(a[0])
    if kind == 'code': return A.translate_code(a[0] if isinstance(a[0][0], list) else pairs(a[0]))
    if kind == 'animals': return A.translate_traits(a[0])
    if kind == 'pictures': return A.translate_pictures(a[0], 8)
    f = np.array([n.startswith('f') for n in a[1]]); return A.translate_sensors(a[0][:, ~f], a[0][:, f])
def old(kind, a):
    if kind == 'news': return O.from_text(a[0])
    if kind == 'code': return O.from_code(back(a[0]) if isinstance(a[0][0], list) else a[0])
    return dict(animals=O.from_traits, pictures=O.from_pictures, movement=O.from_sensors)[kind](*a)
def nothing(kind, a, g, n=300):
    if kind in ('news', 'code'): B = [t.split() for t in a[0]] if kind == 'news' else pairs(a[0]); pool = [w for b in B for w in b]; q = g.integers(0, len(B), min(n, len(B))); E = [[pool[k] for k in g.integers(0, len(pool), len(B[i]))] for i in q]; return ([' '.join(b) for b in E] if kind == 'news' else E,)
    X = np.asarray(a[0], float)
    if kind == 'animals': return (np.stack([g.choice(X[:, c], len(X)) for c in range(X.shape[1])], 1).astype(int),)
    m = X.mean(0); s, d = np.linalg.svd(X - m, full_matrices=False)[1:]; k = min(n, len(X)); return (m + (g.normal(size=(k, len(s))) * s / np.sqrt(len(X) - 1)) @ d, *a[1:])
def one(job):
    what, kind, k, seed, real = job
    if what == 'nothing': a = nothing(kind, raw(kind, real, 35)[0], np.random.default_rng([seed, k, len(kind)])); return dict(what=what, kind=kind, set=k, old=len(O.machine(*old(kind, a), k)[0]), new=len(A.find_levels(*new(kind, a), k).nodes))
    import ladder as L
    if what == 'known':
        a, levels = raw(kind, real, 35); V, luck = new(kind, a); R = A.find_levels(V, luck, seed); N = [q for q, _ in R.nodes]; M, leaf = O.machine(*old(kind, a), 35); W = L.full_tree(A.join(V)); g = np.random.default_rng(seed); f = L.fit
        return dict(what=what, kind=kind, new_groups=len(N), new_finest=int(R.finest.max()) + 1, old_groups=len(M), old_finest=int(leaf.max()) + 1, levels={n: dict(groups=int(y.max()) + 1, new=f(N, y), old=f(M, y), full=f(W, y), chance=float(np.quantile([f(N, g.permutation(y)) for _ in range(100)], .975)), new_pieces=L.pieces(N, y), old_pieces=L.pieces(M, y), rand_new=adjusted_rand_score(y, R.finest), rand_old=adjusted_rand_score(y, leaf)) for n, y in levels.items()})
    r = np.random.default_rng([seed, kind, k, 1]); texts, levels = L.words(kind, r); T = A.text_table(texts, token_pattern=r'\S+'); bags = [t.split() for t in texts]; go = lambda b: [T([' '.join(x) for x in b])]; V = go(bags); N = [q for q, _ in A.find_levels(V, A.lucky_deal(bags, go), k).nodes]; M = O.machine(V, 'counted', k)[0]
    return dict(what=what, step=L.STEPS[kind], set=k, **{n: dict(groups=len(q), climbed=(not q if not levels else min(L.fit(q, y) for y in levels) >= .9), fit=[L.fit(q, y) for y in levels], pieces=L.pieces(q, levels[-1]) if levels else 0) for n, q in (('new', N), ('old', M))})


if __name__ == '__main__':
    seed, real, cpu = int(sys.argv[1]), float(sys.argv[2]) >= 1, int(sys.argv[3]); a, b = (20, 40) if real else (2, 1); O.check(); [raw(k, real, 35) for k in O.KINDS]; say('data ready')
    jobs = [('known', k, 0, seed, real) for k in O.KINDS] + [('nothing', k, i, seed, real) for k in O.KINDS for i in range(a)] + [('ladder', s, i, seed, real) for s in range(6) for i in range(b)]; R = []
    if cpu > 1:
        with mp.get_context('fork').Pool(cpu) as p: R = list(p.imap_unordered(one, jobs))
    else: R = [one(j) for j in jobs]
    json.dump(R, open('ex37.json', 'w')); say('done', len(R))
