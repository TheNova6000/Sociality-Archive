"""look81: the best grouping of news from headline and excerpt alone. Card C45, section 6.   look81.py <0> <scale> <processors>   (Kaggle)
Only the 555, their article text hidden. 40 times: practice on half of the stories, choice and score on the other half. No judge: plain tuning only.
RECIPE = best mix of the four clues, time width, join and cut. RULE = a small trained rule for each pair (logistic regression) on the same clues, then average or complete link. RULE+FACTS = the same rule with action, numbers, place, day. For each: the best F1, and the best F1 among settings with precision of at least .80 on the practice parts. Writes look81.json."""
import base64, io, json, lzma, sys, time, numpy as np, news, notext_numbers, look80
from multiprocessing import get_context
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
CLUES = ('letters', 'title', 'words', 'title letters'); FACTS = ('action', 'numbers', 'place', 'day', 'conflict'); look80.FACTS = FACTS
MIX = {'letters': (0,), 'words': (2,), 'letters+title': (0, 1), 'letters+words': (0, 2), 'three': (0, 1, 2), 'four': (0, 1, 2, 3)}; WIDTH = (0, 24, 48, 96); JOIN = ('average', 'complete'); CUTS = np.round(np.arange(.10, .62, .02), 2); CHANCE = np.round(np.linspace(.05, .90, 35), 3); ARMS = ('RECIPE', 'RULE', 'RULE+FACTS')
def load():
    Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(notext_numbers.DATA)))); y = Z['y'].astype(int); n = len(y); i, j = np.triu_indices(n, 1); G = {}
    for c in (*CLUES, *FACTS, 'paper'): v = Z[c].astype(float); v = np.where(v == 65535, np.nan, v / 1000); t = np.full((n, n), np.nan); t[i, j] = t[j, i] = v; np.fill_diagonal(t, 0 if c == 'conflict' else 1); G[c] = t
    return dict(T=np.array([G.pop(c) for c in CLUES]), h=Z['h'].astype(float), y=y, live=Z['live'].astype(int), loose=Z['loose'].astype(int)), G
def groups(D, L, w):
    """-> {arm: {setting: (P, R, F1)}} for the articles w"""
    x = np.ix_(w, w); T, h, y = D['T'][np.ix_(range(4), w, w)], D['h'][w], D['y'][w]; out = {}
    def add(arm, name, S, cuts):
        S = S.copy(); np.fill_diagonal(S, 1); d = squareform(np.clip(1 - S, 0, 1), checks=False)
        for m in JOIN:
            t = linkage(d, m)
            for c in cuts: out.setdefault(arm, {})[f'{name} {m} {c:.3f}'] = news.f1(y, np.unique(fcluster(t, 1 - c + 1e-9, 'distance'), return_inverse=True)[1])
    for k, c in MIX.items():
        for f in WIDTH: S = news.mean(T[list(c)]); add('RECIPE', f'{k} {f}', S * np.exp(-abs(h[:, None] - h[None]) / f) if f else S, CUTS)
    for arm, P in L.items(): add(arm, 'rule', P[x], CHANCE)
    return out
def half(job):
    b, scale = job; D, G = load(); g = np.random.default_rng([81, b]); q = g.permutation(np.unique(D['loose'])); a, o = q[:len(q) // 2], q[len(q) // 2:]; m = 24 if scale >= 1 else 4; L = {arm: look80.chance(D, G, a, o, arm == 'RULE+FACTS', np.random.default_rng(b)) for arm in ARMS[1:]}; W = [np.sort(np.concatenate([np.flatnonzero(D['loose'] == t) for t in g.permutation(a)[:max(2, int(len(a) * g.uniform(.5, 1)))]])) for _ in range(m)]; T = np.flatnonzero(np.isin(D['loose'], o)); R = [groups(D, L, w) for w in W]; t = groups(D, L, T); out = dict(b=b, n=len(T), live=news.f1(D['y'][T], D['live'][T]))
    for arm in ARMS:
        N = list(t[arm]); V = np.array([[r[arm][k] for k in N] for r in R]).mean(0); safe = np.where(V[:, 0] >= .80, V[:, 2], -1); j, k = int(V[:, 2].argmax()), int(safe.argmax()); out[arm] = dict(free=t[arm][N[j]], free_name=N[j], safe=t[arm][N[k]], safe_name=N[k], best=max(v[2] for v in t[arm].values()))
    return out
if __name__ == '__main__':
    scale, procs = float(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); n = 40 if scale >= 1 else 4; R = []
    with get_context('fork').Pool(procs) as pool:
        for r in pool.imap_unordered(half, [(b, scale) for b in range(n)]): R.append(r); print(len(R), 'halves', f'at {time.time() - t0:.0f} s', flush=True)
    D, G = load(); w = np.arange(len(D['y'])); g = np.random.default_rng(81); s = np.unique(D['loose']); V = groups(D, {}, w)['RECIPE']; json.dump(dict(scale=scale, halves=sorted(R, key=lambda r: r['b']), whole={k: v for k, v in V.items()}, live=news.f1(D['y'], D['live'])), open('look81.json', 'w'), default=float); print('done', len(R), f'{time.time() - t0:.0f} s')
