"""look98: zooming in, taken apart. Every arm changes ONE thing of NEW. Card C59.   look98.py <0> <scale> <processors>   (Kaggle, internet for HLGD)
Rooms are rebuilt exactly as in look97 (same numbers, same seeds). No story labels here. Writes look98.json: groupings and trees only."""
import base64, io, json, lzma, sys, time, traceback, numpy as np, recursive as R, zoom as Z, look97 as A
from multiprocessing import get_context
SETS = ('old', 'mid', 'fresh'); G = {}
ARMS = dict(NEW={}, OLD=dict(kind='old'), SWAP=dict(kind='swap'), NAMES=dict(kind='names'), EQUAL=dict(equal=True), JOINS=dict(rule='joins'), UNTESTED=dict(rule='untested'))
def one(q):
    """one room, one arm -> ladder of groupings; for the first split also the tree"""
    s, where, a, arm, ids, seed, copies = q; B, p, C, name = G[s]; kw = dict(ARMS[arm]); C = None if kw.pop('equal', False) else C; ids = np.array(ids); L = Z.zoom(B[ids], p, C, seed=seed, copies=copies, name=name, **kw); out = dict(ladder=[y.tolist() for y in L])
    if arm in ('NEW', 'OLD') and len(ids) < 300: y, v, bar, t = Z.split(B[ids], p, C, seed=seed, copies=2, name=name, **kw); out['tree'] = t[:, :2].astype(int).tolist(); out['saved'] = v
    return s, where, a, arm, out
def trial(q):
    """made-up rooms: how clear must stories be?"""
    clear, size, arm, seed, copies = q; g = np.random.default_rng(seed); B, p, S, E = Z.room(g, size=size, clear=clear); L = Z.zoom(B, p, copies=copies, seed=seed, **ARMS[arm]); return clear, size, arm, R.f1(L[min(1, len(L) - 1)], S), len(L) - 1
if __name__ == '__main__':
    import rec_numbers, name_numbers
    t0 = time.time(); scale = float(sys.argv[2]); copies = max(8, int(40 * scale)); N = np.load(io.BytesIO(lzma.decompress(base64.b85decode(rec_numbers.DATA)))); H, Y, W = {}, {}, {}; out = dict(scale=scale, sets={})
    for s in SETS:
        n = N[s + '_n'].astype(int); idf = N[s + '_idf'].astype(float); B = np.zeros((len(n), len(idf)), bool); B[np.repeat(np.arange(len(n)), n), N[s + '_w'].astype(int)] = True; C = np.eye(len(idf), dtype=np.float32); a, b = N[s + '_a'].astype(int), N[s + '_b'].astype(int); C[a, b] = C[b, a] = N[s + '_v'] / 250; A.G[s] = B, idf, C; G[s] = B, np.exp(-idf), C, np.array([int(c) for c in name_numbers.DATA[s]], float); H[s], Y[s] = N[s + '_h'].astype(float), N[s + '_y'].astype(int)
    try: B, idf, _, st = A.hlgd(); G['hlgd'] = B, np.exp(-idf), None, np.zeros(len(idf))
    except Exception: traceback.print_exc(); st = None
    with get_context('fork').Pool(int(sys.argv[3])) as p:
        J = []
        nulls = {s: p.map(A.copy, [(s, 1000 + c) for c in range(max(4, int(40 * scale)))], chunksize=1) for s in SETS}; K = {s: R.match(*A.G[s]) for s in SETS}; T = {s: R.tree(A.fade(K[s], H[s])) for s in SETS}; cost = {s: {float(c): A.counts(R.cut(T[s], c), Y[s]) for c in A.COARSE} for s in SETS}
        for s in SETS:
            o = [x for x in SETS if x != s]; c = max(cost[o[0]], key=lambda c: A.f1(cost[o[0]][c] + cost[o[1]][c])); g = R.cut(T[s], c); r = [q['groups'] for q in R.climb(K[s], nulls[s], g) if q['groups'] is not None]; t = R.tree(K[s]); h = R.height(t, [R.tree(x) for x in nulls[s]]); out['sets'][s] = dict(y=Y[s].tolist(), true=int(cost[s][c][2]), events=g.tolist(), rooms={w: x.tolist() for w, x in (('WIDE', r[-1]), ('NARROW', r[0]))} if r else {}, tree=(np.arange(len(g)) if h is None else R.cut(t, h)).tolist(), res=[]); print(s, 'event cut', c, 'rounds', [int(x.max()) + 1 for x in r], f'{time.time() - t0:.0f} s', flush=True)
            for w, x in out['sets'][s]['rooms'].items():
                x = np.array(x); J += [(s, w, a, arm, np.flatnonzero(x == a).tolist(), 7 + a, copies) for a in range(x.max() + 1) if (x == a).sum() >= 4 for arm in (ARMS if w == 'WIDE' else ('NEW',))]
            J.append((s, 'TOP', 0, 'NEW', list(range(len(g))), 7, copies)); J.append((s, 'TOP', 0, 'OLD', list(range(len(g))), 7, copies))
        if st is not None: out['sets']['hlgd'] = dict(story=st.tolist(), res=[]); J += [('hlgd', 'TOP', 0, a, list(range(len(st))), 7, copies // 2) for a in ('NEW', 'OLD')]
        json.dump(out, open('part.json', 'w')); J.sort(key=lambda q: -len(q[4])); M = [(c, z, a, 100 * i + int(c * 10), copies // 2) for c in (.7, .5, .35, .2) for z in ((1, 1), (1, 3)) for a in ('NEW', 'OLD') for i in range(int(20 * scale))]
    with get_context('fork').Pool(int(sys.argv[3])) as p:
        f = p.imap_unordered(trial, M, chunksize=4)
        for s, w, a, arm, r in p.imap_unordered(one, J, chunksize=1): out['sets'][s]['res'].append(dict(where=w, room=a, arm=arm, **r))
        print('rooms done', len(J), f'{time.time() - t0:.0f} s', flush=True); out['made_up'] = [[c, list(z), a, float(v), d] for c, z, a, v, d in f]
    json.dump(out, open('look98.json', 'w')); print('done', f'{time.time() - t0:.0f} s')
