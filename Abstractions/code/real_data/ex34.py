"""EX34: the last test, our system and the live app's way on the Miranda news stream. Card C77.   ex34.py <0> <scale> <processors>   (Kaggle, internet)
scale 1: the one real run. Below 1: a trial on the earliest share of the LEARNING part, whose later stories play the test; the real test part is thrown away unread. Voices, split and copies as in ex31.py. No language model.
Writes groups, stories and days, no text."""
import json, sys, time
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
import ex31 as X, stream

CUTS = np.round(np.arange(.02, .71, .02), 2); HOURS = (24, 48, 96, 192, 384, None); OPEN = (72, 168, 336, 720, None); BAG = {}; t0 = time.time(); say = lambda *a: print(*a, f'| {time.time() - t0:.0f} s', flush=True)
fade = lambda gap, x: 1 if x is None else np.exp(-gap / x).astype(np.float32)
at = lambda T, c: np.unique(fcluster(T, 1 - c + 1e-9, 'distance'), return_inverse=True)[1]
tree = lambda s: linkage(np.clip(1 - s, 0, 1).astype(np.float64), 'average')
def f1(y, g): m = np.unique(y.astype(np.int64) * (g.max() + 1) + g, return_counts=True)[1]; two = lambda c: (c * (c - 1) / 2).sum(); return 2 * two(m) / max(two(np.bincount(y)) + two(np.bincount(g)), 1)


def online(C, h, cut, open_):
    """the live app's way: articles in order of time; an article joins the event with the highest cosine to its sum, if over the cut and still open"""
    n = len(h); S = np.zeros((256, n), np.float32); L, last, lab, k = np.zeros(n), np.full(n, -np.inf), np.empty(n, int), 0
    for i in np.argsort(h, kind='stable'):
        s = S[:k, i] / np.sqrt(np.maximum(L[:k], 1e-9)); s[h[i] - last[:k] > (np.inf if open_ is None else open_)] = -1
        if k and s.max() >= cut: j = int(s.argmax())
        else:
            j = k; k += 1
            if k > len(S): S = np.vstack([S, np.zeros_like(S)])
        L[j] += 2 * S[j, i] + 1; S[j] += C[i]; last[j] = h[i]; lab[i] = j
    return lab


def slow(C, h, cut, open_):
    lab = np.empty(len(h), int); M = []
    for i in np.argsort(h, kind='stable'):
        s = [(C[i, m].sum() / np.sqrt(C[np.ix_(m, m)].sum()), -k) for k, m in enumerate(M) if open_ is None or h[i] - h[m[-1]] <= open_]; s = [x for x in s if x[0] >= cut]
        if s: k = -max(s)[1]; M[k].append(i)
        else: k = len(M); M.append([i])
        lab[i] = k
    return lab


def tables(rows, part, base):
    d, b = X.documents(rows, part), X.documents(rows, base); X.BAG['docs'] = {'here': d, 'base': b}; V = {v: X.voice(('here', v)) for v in X.VOICE}; n = len(part); has = np.array([bool(t) for t in d['text']]); i, j = np.triu_indices(n, 1)
    both = (has[i] & has[j]).astype(np.float32); h = np.array([rows[a]['date'] for a in part]) / 3.6e6; gap = np.abs(h[i] - h[j]).astype(np.float32); return dict(E=(V['letters'] + V['words'] + V['lead'] + V['text'] * both) / (3 + both), L=V['letters'], gap=gap, h=h, y=np.unique([rows[a]['story'] for a in part], return_inverse=True)[1])


def smooth(v): v = np.array(v); return np.r_[-1, (v[:-2] + v[1:-1] + v[2:]) / 3, -1]
def one_time(x): d = BAG['d']; T = tree(d['E'] * fade(d['gap'], x)); return [f1(d['y'], at(T, c)) for c in CUTS]
def one_live(q): d = BAG['d']; return f1(d['y'], online(BAG['C'], d['h'], *q))
def square(v): C = squareform(v); np.fill_diagonal(C, 1); return C


def main(scale, procs):
    X.check(); g = np.random.default_rng(1); A = g.random((90, 5)) ** 3; A /= np.linalg.norm(A, axis=1, keepdims=True); C = (A @ A.T).astype(np.float32); h = g.integers(0, 40, 90) * 24.
    for c, o in ((.6, 72), (.9, 168), (.95, None)): assert np.array_equal(online(C, h, c, o), slow(C, h, c, o)), 'live way'
    say('checks passed'); rows = stream.load(); day, story = np.array([r['date'] for r in rows]), np.array([r['story'] for r in rows]); learn, _, test, left = X.split(day, story); number = np.arange(len(rows))
    if scale < 1: keep = learn[:int(len(learn) * scale)]; rows, number, day, story = [rows[a] for a in keep], number[keep], day[keep], story[keep]; learn, _, test, left = X.split(day, story); print('TRIAL: learning part only')
    say('learning', len(learn), 'articles', len(set(story[learn].tolist())), 'stories | test', len(test), 'articles', len(set(story[test].tolist())), 'stories | left out', left)
    d = BAG['d'] = tables(rows, learn, learn); BAG['C'] = square(d['L']); say('learning tables'); R = {x: smooth(v) for x, v in X.spread(one_time, HOURS, procs)}; x = max(HOURS, key=lambda q: R[q].max()); cut = float(CUTS[R[x].argmax()])
    for q in HOURS: print(f'  fading {q}: best {R[q].max():.3f} at {CUTS[R[q].argmax()]:.2f}')
    Q = dict(X.spread(one_live, [(float(c), o) for o in OPEN for c in CUTS], procs)); W = {o: smooth([Q[float(c), o] for c in CUTS]) for o in OPEN}; o = max(OPEN, key=lambda q: W[q].max()); lc = float(CUTS[W[o].argmax()])
    for q in OPEN: print(f'  live, open {q}: best {W[q].max():.3f} at {CUTS[W[q].argmax()]:.2f}')
    say('CHOSEN: fading', x, 'cut', cut, '| live open', o, 'cut', lc); d = tables(rows, test, learn); C = square(d['L']); say('test tables'); T48, T = tree(d['E'] * fade(d['gap'], 48)), tree(d['E'] * fade(d['gap'], x)); n = len(test)
    G = {'FROZEN': at(T48, .22), 'LIVE': online(C, d['h'], .38, 72), 'TUNED': at(T, cut), 'LIVE TUNED': online(C, d['h'], lc, o), 'RECIPE': at(tree(d['L'] * fade(d['gap'], 48)), .24), 'SAME DAY': np.unique(d['h'], return_inverse=True)[1], 'ALONE': np.arange(n)}
    np.savez_compressed('ex34.npz', y=d['y'], day=d['h'] / 24, row=number[test], **{k: np.unique(v, return_inverse=True)[1].astype(np.int32) for k, v in G.items()}, **{f'cut {c:.2f}': at(T, c).astype(np.int32) for c in CUTS})
    json.dump(dict(scale=scale, fading=x, cut=cut, live_open=o, live_cut=lc, learning=len(learn), test=n, left_out=left, learning_scores={str(k): v.tolist() for k, v in R.items()}, live_scores={str(k): v.tolist() for k, v in W.items()}), open('ex34.json', 'w')); say('done')


if __name__ == '__main__': main(float(sys.argv[2]), int(sys.argv[3]))
