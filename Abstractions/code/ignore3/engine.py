"""While comparing, ignore what an event has said already. Card C84. Nothing is deleted: a word is only given the weight 0."""
import numpy as np
import attention as T
K, NEAR = 5, .75
def weights(rows, article, p):
    """rarity in what the event said before this article: one row of weights per sentence"""
    out = []; n = np.zeros(len(p)); m = 0; open_ = []
    for i, r in enumerate(rows):
        if i and article[i] != article[i - 1]:
            for q in open_: n[q] += 1
            m += len(open_); open_ = []
        out.append(-np.log((n[r] + K * p[r]) / (m + K))); open_.append(r)
    return out
def moved(rows, order, V, centre):
    """attention: every word takes one step towards the words of its sentence; order = places of the words of rows[i]"""
    return [T.attend(V[r].astype(float), r, o, np.zeros(len(r), int), .3, 2., 3., centre=centre) for r, o in zip(rows, order)]
def said(rows, W, V=None, soft=None, own=None):
    """share of every sentence said before by ALL sentences above it. V None: same words only; own: vectors per sentence (attention)"""
    out, seen, bank = [], set(), []
    for i, r in enumerate(rows):
        a = np.array([float(w in seen) for w in r])
        if V is not None or own is not None:
            X = V[r] if own is None else own[i]; s = soft[r]
            if bank and s.any(): a[s] = np.maximum(a[s], np.clip((X[s] @ np.concatenate(bank).T).max(1) / 1 - NEAR, 0, None) / (1 - NEAR))
            if s.any(): bank.append(X[s])
        out.append(float((W[i] * np.minimum(a, 1)).sum() / max(W[i].sum(), 1e-9))); seen |= set(r.tolist())
    return np.array(out)
def cover(rows, W, i, j): return float(W[i][np.isin(rows[i], rows[j])].sum() / max(W[i].sum(), 1e-9))
def one(rows, W): return np.array([max((cover(rows, W, i, j) for j in range(i)), default=0.) for i in range(len(rows))])
def bundles(rows, W, s, line, title, article, number):
    """-> per sentence: answer, bundle (-1: told, no clear bundle); per bundle: opener, sentence whose headline names it, own headline used?"""
    ans, b, opener, seen = [], [], [], set(); left = {}
    for i, r in enumerate(rows):
        rest = [w for w in r.tolist() if w not in seen]
        if s[i] < line: ans.append('n'); b.append(len(opener)); left[len(opener)] = {w: x for w, x in zip(r.tolist(), W[i]) if w not in seen}; opener.append(i)
        else:
            ans.append('c' if any(w in number[i] for w in rest) else 'k'); c = [cover(rows, W, i, o) for o in opener]; q = int(np.argmax(c)) if c else -1; b.append(q if c and c[q] >= .30 else -1)
        seen |= set(r.tolist())
    names = []
    for k, o in enumerate(opener):
        H = [i for i in range(len(rows)) if b[i] == k and title[i]]
        names.append((max(H, key=lambda i: (round(sum(left[k].get(w, 0) for w in rows[i].tolist()), 9), -i)), False) if H else (next(i for i in range(len(rows)) if article[i] == article[o] and title[i]), True))
    return ans, b, opener, names
def auc(v, k): return float(np.mean((v[k][:, None] > v[~k]) + .5 * (v[k][:, None] == v[~k]))) if 0 < k.sum() < len(k) else np.nan
def balanced(told, k): return (told[k].mean() + (~told[~k]).mean()) / 2
def line(v, k):
    """the middle of the lines with the best balanced accuracy"""
    g = np.arange(.02, .99, .01); q = np.array([balanced(v >= x, k) for x in g]); return float(np.median(g[q >= q.max() - 1e-9]))
if __name__ == '__main__':
    R = [np.array(x) for x in ([0, 1, 2], [0, 1, 3], [4, 5], [0, 1, 2, 4])]; art = [0, 1, 1, 2]; p = np.full(6, .01); W = weights(R, art, p); assert np.allclose(W[0], -np.log(.01)) and np.allclose(W[1], W[2][0] * 0 + -np.log(np.array([1.05, 1.05, .05]) / 6))
    s = said(R, W); assert s[0] == 0 and s[2] == 0 and s[3] == 1 and one(R, W)[3] < 1  # all together knows it, no single sentence does
    V = np.eye(6); V[5] = V[3]; soft = np.ones(6, bool); assert said(R, W, V, soft)[2] > .4 and said(R, W, V, soft & (np.arange(6) != 5))[2] == 0 and np.allclose(said(R, W, V * 0, soft), s)
    t = [True, False, True, True]; a = bundles(R, W, s, .5, t, art, [[], [3], [], []]); assert a[0] == ['n', 'n', 'n', 'k'] and a[1] == [0, 1, 2, 0] and a[3] == [(0, False), (2, True), (2, False)]; a = bundles(R, W, s, .4, t, art, [[], [3], [], []]); assert a[0] == ['n', 'c', 'n', 'k'] and a[1] == [0, 0, 1, 0]  # by hand: sentence 1 is covered to .42; assert line(np.array([.1, .2, .8, .9]), np.array([False, False, True, True])) > .2; print('engine ok')
