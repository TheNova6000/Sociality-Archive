"""look112: is a sentence known, changed or new? Card C83.   look112.py <seed> <scale> <processors>"""
import base64, json, sys, time, zlib
import numpy as np
import recursive as R
from event_numbers import DATA
def said(B, article, p, K=5):
    """for every sentence: the largest share of its weight found in one earlier sentence of another article, and which one"""
    w = -np.log((B.sum(0) + K * p) / (len(B) + K)); M = B * w; S = (M @ B.T.astype(float)) / np.maximum(M.sum(1, keepdims=True), 1e-9); a = np.array(article); S[a[None, :] >= a[:, None]] = 0; return S.max(1), S.argmax(1)
def decide(B, d, copies, seed):
    s, m = said(B, d['article'], np.array(d['p'])); L = np.array([said(R.shuffle(B, np.random.default_rng([seed, c])), d['article'], np.array(d['p']))[0] for c in range(copies)]); luck = s > np.quantile(L, .95, 0); dig = np.array(d['digit']); X = B[:, dig]; other = np.array([(X[i] & ~X[j]).any() and (X[j] & ~X[i]).any() for i, j in enumerate(m)])
    known = luck & (s >= .5); fact = np.arange(len(B))
    for i in np.flatnonzero(known): fact[i] = fact[m[i]]
    return dict(said=s.tolist(), match=m.tolist(), luck=luck.tolist(), answer=['n' if not k else 'c' if o else 'k' for k, o in zip(known, other)], fact=fact.tolist(), copies_known=float((L >= .5).mean()), copies_both=float(((L >= .5) & (L > np.quantile(L, .95, 0))).mean()))
if __name__ == '__main__':
    t0 = time.time(); a = np.zeros((4, 9), bool); a[0, [0, 1, 2, 7]] = a[1, [0, 1, 2, 8]] = a[2, [3, 4, 5]] = a[3, [3, 4, 5]] = True; r = said(a, [0, 1, 2, 2], np.full(9, .01)); assert r[0][0] == 0 and r[1][1] == 0 and r[0][1] > .5 and r[0][3] == 0  # own article does not count
    d = json.loads(zlib.decompress(base64.b85decode(DATA))); B = np.zeros((len(d['rows']), len(d['p'])), bool)
    for i, x in enumerate(d['rows']): B[i, x] = True
    json.dump(decide(B, d, 200 if float(sys.argv[2]) >= 1 else 5, int(sys.argv[1])), open('look112.json', 'w')); print('done', len(B), f'{time.time() - t0:.0f} s')
