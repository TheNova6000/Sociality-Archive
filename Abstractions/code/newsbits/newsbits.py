"""The two forces on news. Card C102.   newsbits.py = self-check
A box is a set of articles. Its length in bits = its words + its times + naming it:
    words   for every word: in how many of these articles is it? A box has word habits of its own (beta-binomial), A says how strongly it is held to the common ones
            (a first version counted words as if they could repeat inside a headline; it joined everything in the self-check)
    times   the first article anywhere in the period, every next one after a gap, on average F hours
    name    a new box costs log2(1/theta), joining a box of m articles costs less the larger it is (Chinese restaurant process)
Divide a box if its parts, each at its best, are shorter together than the whole: differentiation - integration > boundary cost.
Every box of Sociality's own tree is asked, from single articles up. A, F and theta are those that make the WHOLE archive shortest: no labels, no threshold."""
import re
import numpy as np
from scipy.special import gammaln
from events_live import one
from sklearn.feature_extraction.text import CountVectorizer

A, F, THETA = np.array([.1, .3, 1, 3, 10, 30, 100.]), np.array([12, 24, 48, 96, 192.]), np.array([10, 30, 100, 300, 1000, 3000, 10000.])


def table(titles):
    """articles x words, 1 if the word is there; common words left out, plural and singular are one word: Sociality's own rule"""
    texts = [' '.join(one(w) for w in re.findall(r'[a-z0-9]+', t.lower())) for t in titles]; X = CountVectorizer(stop_words='english', binary=True).fit_transform(texts).tocsr(); X.sort_indices(); return X


def divide(X, hours, tree, timed=True):
    """tree: scipy linkage. -> group of every article, dict of what was chosen"""
    n = X.shape[0]; q = np.asarray(X.mean(0)).ravel() * n / (n + 1); yes, no = A[:, None] * q, A[:, None] * (1 - q); none = {}; spanned = max(hours.max() - hours.min(), 1.); L = np.log(2)
    a, f, t = (x.ravel() for x in np.meshgrid(A, F if timed else F[:1], THETA, indexing='ij')); ai = np.searchsorted(A, a)
    def bits(w, c, lo, hi, m):
        """length of one box for every setting"""
        if m not in none: none[m] = (gammaln(no + m) - gammaln(no)).sum(1) - len(q) * (gammaln(A + m) - gammaln(A))          # a box of m articles without any word
        words = -(none[m] + (gammaln(yes[:, w] + c) - gammaln(yes[:, w]) + gammaln(no[:, w] + m - c) - gammaln(no[:, w] + m)).sum(1)) / L
        times = (np.log(spanned) + (m - 1) * np.log(f) + (hi - lo) / f) / L if timed else 0.
        return words[ai] + times - (np.log(t) + gammaln(m)) / L
    box, best, whole = {}, {}, np.zeros((2 * n - 1, len(a)), bool)
    for i in range(n): w = X.indices[X.indptr[i]:X.indptr[i + 1]]; box[i] = (w, np.ones(len(w)), hours[i], hours[i], 1); best[i] = bits(*box[i]); whole[i] = True
    for k, (l, r) in enumerate(tree[:, :2].astype(int)):
        (w1, c1, lo1, hi1, m1), (w2, c2, lo2, hi2, m2) = box.pop(l), box.pop(r); w, at = np.unique(np.concatenate([w1, w2]), return_inverse=True); c = np.bincount(at, np.concatenate([c1, c2])); box[n + k] = (w, c, min(lo1, lo2), max(hi1, hi2), m1 + m2)
        apart, together = best.pop(l) + best.pop(r), bits(*box[n + k]); whole[n + k] = together <= apart; best[n + k] = np.minimum(together, apart)
    total = best[2 * n - 2] + (gammaln(t + n) - gammaln(t)) / L; s = int(total.argmin()); name = np.empty(n, int); todo, used = [2 * n - 2], 0
    while todo:
        i = todo.pop()
        if not whole[i, s]: todo += [int(tree[i - n, 0]), int(tree[i - n, 1])]; continue
        inside = [i]
        while inside:
            j = inside.pop()
            if j < n: name[j] = used
            else: inside += [int(tree[j - n, 0]), int(tree[j - n, 1])]
        used += 1
    return name, dict(A=float(a[s]), F=float(f[s]) if timed else None, theta=float(t[s]), bits=float(total[s]), groups=used)


def made(g, events=150, each=3):
    """made-up titles: every event has 7 words of its own and shares 40 common ones with all"""
    y = np.repeat(np.arange(events), each); common = [f'common{chr(97 + i % 26)}{chr(97 + i // 26)}' for i in range(40)]; own = [[f'own{chr(97 + e % 26)}{chr(97 + e // 26)}{chr(97 + b)}' for b in range(7)] for e in range(events)]
    return [' '.join([*g.choice(own[e], 4, replace=False), *g.choice(common, 4, replace=False)]) for e in y], np.repeat(g.random(events) * 380, each) + g.random(len(y)) * 20, y


def deal(titles, g):
    """all words mixed and dealt out again, every title as long as before: no events are left"""
    bags = [t.split() for t in titles]; pool = g.permutation([w for b in bags for w in b]); ends = np.cumsum([len(b) for b in bags]); return [' '.join(p) for p in np.split(pool, ends[:-1])]


def pairs(name, y):
    """precision, recall and F1 over pairs of articles; B-cubed F1"""
    C = np.zeros((name.max() + 1, y.max() + 1)); np.add.at(C, (name, y), 1); two = lambda x: (x * (x - 1) / 2).sum(); s, a, b = two(C), two(C.sum(1)), two(C.sum(0)); p, r = s / max(a, 1), s / max(b, 1)
    P, R = (C ** 2 / np.maximum(C.sum(1, keepdims=True), 1)).sum() / len(y), (C ** 2 / np.maximum(C.sum(0, keepdims=True), 1)).sum() / len(y); return float(p), float(r), float(2 * p * r / max(p + r, 1e-12)), float(2 * P * R / (P + R))


def live_tree(titles, hours):
    """Sociality's own views and likeness, joined all the way up"""
    from scipy.cluster.hierarchy import linkage
    from scipy.spatial.distance import squareform
    import events_live as E
    empty = [''] * len(titles); at = np.arange(len(titles)); far = np.clip(1 - E.likeness(E.three_views(titles, empty, empty), hours, at, at), 0, 1); np.fill_diagonal(far, 0); return linkage(squareform(far, checks=False), 'average')


if __name__ == '__main__':
    from scipy.cluster.hierarchy import fcluster
    g = np.random.default_rng(0); titles, hours, y = made(g); order = np.argsort(hours); titles, hours, y = [titles[i] for i in order], hours[order], y[order]
    tree = live_tree(titles, hours); name, how = divide(table(titles), hours, tree); p, r, f, _ = pairs(name, y); cut = lambda c: np.unique(fcluster(tree, 1 - c, 'distance'), return_inverse=True)[1]; top = max(pairs(cut(c), y)[2] for c in np.arange(.02, .9, .02)); fixed = pairs(cut(.22), y)[2]
    empty = deal(titles, g); none = live_tree(empty, hours); nothing, _ = divide(table(empty), hours, none); joined = lambda v: np.mean(np.bincount(v)[v] > 1); old = np.unique(fcluster(none, 1 - .22, 'distance'), return_inverse=True)[1]
    print(f'newsbits: made-up events: F1 {f:.2f} (P {p:.2f} R {r:.2f}), live cut .22 {fixed:.2f}, best cut seen with the labels {top:.2f} | {how}\n   words dealt out (no events): {nothing.max() + 1} box, live cut puts {joined(old):.1%} of the articles into invented events'); assert f > top - .05 and nothing.max() == 0, "events are found; without events the archive is one whole"
