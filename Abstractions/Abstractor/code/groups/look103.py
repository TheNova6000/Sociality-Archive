"""look103: adjust the space on three branches, check it on the fourth. Card C66.   look103.py <0> <scale> <processors>   (Kaggle)
Likeness = weighted mean of the likenesses a pair has, times fading. Weights, width and cut go downhill (one number at a time) on the mean F1 of the learning sets, averaged over three neighbouring cuts."""
import base64, io, json, sys, time, numpy as np, look102 as K
from multiprocessing import get_context
S = K.S; PART = ('letters', 'words', 'lead', 'text', 'names', 'map', 'glove'); STEP = (0, .5, 1, 1.5, 2, 3); WIDE = (24, 48, 96); CUTS = np.round(np.arange(.10, .46, .02), 2); START = (1, 1, 1, 1, 0, 0, 0, 48); EQUAL = START
def like(s, w):
    C = S[s]['C']; a = sum(x * C[p] for x, p in zip(w, PART) if p != 'text' and x) + w[3] * C['text'] * (C['both'] > .5); b = sum(x for x, p in zip(w, PART) if p != 'text') + w[3] * (C['both'] > .5); return a / np.maximum(b, 1e-9) * S[s]['t'] ** (48 / w[7])
def curve(q):
    """F1 at every cut"""
    s, w = q; t = K.tree(s, like(s, w)); return [K.f1(K.count(s, K.cut(t, c))) for c in CUTS]
def goal(F): m = np.mean(F, 0); z = (m[:-2] + m[1:-1] + m[2:]) / 3; return float(z.max()), int(z.argmax()) + 1
def adjust(q):
    learn, first = q; seen = {}
    def value(w):
        if sum(w[:4]) == 0: return -1, 0
        if w not in seen: seen[w] = goal([curve((s, w)) for s in learn])
        return seen[w]
    w = first; best = value(w)
    while True:
        tries = [w[:k] + (v,) + w[k + 1:] for k in range(8) for v in (STEP if k < 7 else WIDE) if v != w[k]]; r = max(tries, key=lambda x: value(x)[0])
        if value(r)[0] <= best[0] + 5e-4: break
        w, best = r, value(r)
    return learn, w, best, len(seen)
if __name__ == '__main__':
    import group_numbers as G
    t0 = time.time(); D = {s: np.load(io.BytesIO(base64.b85decode(d))) for s, d in G.DATA.items()}
    if float(sys.argv[2]) < 1: STEP = (0, 1, 2)
    K.load(D); Q = [tuple(s for s in S if s != x) for x in S] + [tuple(S)]; out = dict(scale=float(sys.argv[2]), parts=PART, sets={s: dict(y=S[s]['y'].tolist(), true=S[s]['true'], arms={}) for s in S})
    with get_context('fork').Pool(int(sys.argv[3])) as p: R = {l: (w, b, n) for l, w, b, n in p.imap_unordered(adjust, [(l, START) for l in Q])}
    for x in S:
        l = tuple(s for s in S if s != x); w, b, n = R[l]; put = lambda a, v, c, **k: out['sets'][x]['arms'].update({a: dict(groups=K.cut(K.tree(x, v), c).tolist(), cut=float(c), **k)}); put('RECIPE', S[x]['C']['letters'] * S[x]['t'], .24); put('EQUAL', like(x, EQUAL), CUTS[goal([curve((s, EQUAL)) for s in l])[1]]); put('ADJUSTED', like(x, w), CUTS[b[1]], w=w, learned=b[0], tried=n); L = (1, 0, 1, 1, 0, 0, 0, 48); put('LEAD', like(x, L), CUTS[goal([curve((s, L)) for s in l])[1]]); print(x, 'weights', w, 'cut', CUTS[b[1]], 'on the learning sets %.3f' % b[0], n, 'tried', f'{time.time() - t0:.0f} s', flush=True)
    w, b, n = R[tuple(S)]; out['all'] = dict(w=w, cut=float(CUTS[b[1]]), learned=b[0], equal=dict(zip(('learned', 'at'), goal([curve((s, EQUAL)) for s in S])))); out['all']['equal']['cut'] = float(CUTS[out['all']['equal']['at']]); print('all four', out['all']); json.dump(out, open('look103.json', 'w')); print('done')
