"""Abstractor: finds levels of groups in data, or says that there are none.

    any data -> translator -> points in one space -> the machine -> a tree of groups

    from abstractor import find_levels, translate_texts
    result = find_levels(*translate_texts(["fire at a warehouse", "blaze at a warehouse", ...]))
    print(result)

Needs numpy, scipy and scikit-learn. No language model, no neural network."""
import re
import numpy as np
from scipy.cluster.hierarchy import linkage

COPIES = 19       # a split must beat 19 copies made by luck: 1 chance in 20
SMALLEST = 6      # groups with fewer items are not split further


# ---------------------------------------------------------------- the machine
def unit(X):
    """every row gets length 1, so that a dot product is a likeness"""
    return X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9)


def join(voices):
    """lay several measurements side by side; the likeness becomes their plain average"""
    return np.hstack([unit(v) for v in voices]) / np.sqrt(len(voices))


def distances(Z):
    n = (Z * Z).sum(1)
    i, j = np.triu_indices(len(Z), 1)
    return np.sqrt(np.maximum((n[:, None] + n[None] - 2 * Z @ Z.T)[i, j], 0))


def highest_split(Z):
    """Ward's tree. Returns the share of the spread that its highest split takes, and which items lie in the first half."""
    tree, n = linkage(distances(Z), 'ward'), len(Z)
    half, todo = np.zeros(n, bool), [int(tree[-1, 0])]
    while todo:
        a = todo.pop()
        if a < n:
            half[a] = True
        else:
            todo += [int(tree[a - n, 0]), int(tree[a - n, 1])]
    spread = ((Z - Z.mean(0)) ** 2).sum()
    return tree[-1, 2] ** 2 / 2 / max(spread, 1e-12), half


def copy_by_luck(voices, luck, random):
    """The same kind of data without groups.
    counted  (words, traits):   every column is dealt anew among the items
    measured (pixels, sensors): one bell curve with the same directions and spreads"""
    if luck == 'counted':
        return [np.take_along_axis(v, random.random(v.shape).argsort(0), 0) for v in voices]
    X = np.hstack(voices)
    middle = X.mean(0)
    size, direction = np.linalg.svd(X - middle, full_matrices=False)[1:]
    Y = middle + (random.normal(size=(len(X), len(size))) * size / np.sqrt(len(X) - 1)) @ direction
    return np.split(Y, np.cumsum([v.shape[1] for v in voices])[:-1], 1)


class Levels:
    """nodes: list of (items, depth), from large to small groups. finest: the number of the finest group of every item."""
    def __init__(self, nodes, finest):
        self.nodes, self.finest = nodes, finest

    def __str__(self):
        if not self.nodes:
            return f'{len(self.finest)} items, no levels: nothing here beats luck'
        return f'{len(self.finest)} items, {len(self.nodes)} groups in the tree, {self.finest.max() + 1} finest groups, {max(d for _, d in self.nodes)} steps deep'


def find_levels(voices, luck, seed=0):
    """voices: list of tables (items x numbers). luck: 'counted' or 'measured'."""
    random, nodes = np.random.default_rng(seed), []
    finest, number, todo = np.zeros(len(voices[0]), int), 0, [(np.arange(len(voices[0])), 0)]
    while todo:
        items, depth = todo.pop()
        real = False
        if len(items) >= SMALLEST:
            here = [v[items][:, v[items].std(0) > 0] for v in voices]
            here = [v for v in here if v.shape[1]]
            if here:
                share, half = highest_split(join(here))
                real = all(share > highest_split(join(copy_by_luck(here, luck, random)))[0] for _ in range(COPIES))
        if real:
            for part in (items[half], items[~half]):
                nodes.append((part, depth + 1))
                todo.append((part, depth + 1))
        else:
            finest[items] = number
            number += 1
    return Levels(nodes, finest)


# ---------------------------------------------------------------- translators: any data -> (voices, luck)
def tfidf(texts, **how):
    from sklearn.feature_extraction.text import TfidfVectorizer
    return TfidfVectorizer(sublinear_tf=True, min_df=2, max_features=4000, **how).fit_transform(texts).toarray().astype(np.float32)


def translate_texts(texts):
    """headlines or other short texts: pieces of 3 to 5 letters, and words"""
    return [tfidf(texts, analyzer='char_wb', ngram_range=(3, 5)), tfidf(texts, stop_words='english')], 'counted'


def translate_code(names, calls):
    """functions of a program: names: all names used in it, as one text; calls: the functions it calls"""
    words = lambda t: [w.lower() for x in re.findall(r'[A-Za-z]+', t) for w in re.findall(r'[A-Z]?[a-z]{2,}|[A-Z]{2,}', x)]
    return [tfidf(names, analyzer=words), tfidf(calls, analyzer=str.split), tfidf(names, analyzer='char_wb', ngram_range=(3, 4))], 'counted'


def translate_numbers(X):
    """a table of measurements: every column gets mean 0 and spread 1"""
    X = np.asarray(X, float)
    return [((X - X.mean(0)) / np.maximum(X.std(0), 1e-9)).astype(np.float32)], 'measured'


def translate_traits(X):
    """a table of yes/no or few-valued traits: one column for every value"""
    X = np.asarray(X)
    return [np.hstack([(X[:, [c]] == v) for c in range(X.shape[1]) for v in np.unique(X[:, c])]).astype(np.float32)], 'counted'


def translate_pictures(X, side):
    """square grey pictures: pixels, sums of rows and columns, blurred pixels"""
    P = np.asarray(X, float).reshape(len(X), side, side)
    B = (P + np.roll(P, 1, 1) + np.roll(P, -1, 1) + np.roll(P, 1, 2) + np.roll(P, -1, 2)) / 5
    flat, sums = P.reshape(len(P), -1), np.hstack([P.sum(1), P.sum(2)])
    return [flat - flat.mean(0), (sums - sums.mean(0)) / np.maximum(sums.std(0), 1e-9), (B - B.mean(0)).reshape(len(P), -1)], 'measured'
