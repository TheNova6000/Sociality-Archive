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


def useful(voices):
    """leave out columns that are the same for all items"""
    voices = [v[:, v.std(0) > 0] for v in voices]
    return [v for v in voices if v.shape[1]]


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


def first_cuts(Z):
    """How much of the spread do the first 1, 2 and 3 cuts of the tree take? Seen in all directions, and along the 2 and 3 strongest."""
    C = Z - Z.mean(0)
    size, side = np.linalg.eigh(C @ C.T) if C.shape[1] > len(C) else (None, None)
    if size is None:
        u, s, _ = np.linalg.svd(C, full_matrices=False)
        along = u * s
    else:
        along = side[:, ::-1] * np.sqrt(np.maximum(size[::-1], 0))
    shares = []
    for X in (C, along[:, :2], along[:, :3]):
        cuts = linkage(distances(X), 'ward')[::-1, 2] ** 2 / 2
        shares += [cuts[:k].sum() / max((X ** 2).sum(), 1e-12) for k in (1, 2, 3)]
    return shares


def beats_luck(real, copies):
    """Every share is measured against the mean and the spread of all 20. The real data must have the most striking one."""
    S = np.array([real] + copies)
    striking = ((S - S.mean(0)) / np.maximum(S.std(0), 1e-9)).max(1)
    return striking[0] > striking[1:].max()


def lucky_curve(voices):
    """Luck for measured data: one bell curve with the same directions and spreads as the items at hand."""
    def luck(items, random):
        X = np.hstack([v[items] for v in voices])
        middle = X.mean(0)
        size, direction = np.linalg.svd(X - middle, full_matrices=False)[1:]
        Y = middle + (random.normal(size=(len(X), len(size))) * size / np.sqrt(len(X) - 1)) @ direction
        return np.split(Y, np.cumsum([v.shape[1] for v in voices])[:-1], 1)
    return luck


def lucky_deal(bags, translate):
    """Luck for counted data: all words (or traits) of the items at hand are mixed and dealt out again, every item gets as many as before.
    The RAW pieces are dealt, before the translation. Dealing the translated columns would be wrong: the letter pieces of one word
    always come together, and that alone would look like a level."""
    def luck(items, random):
        pool = [w for i in items for w in bags[i]]
        ends = np.cumsum([len(bags[i]) for i in items])
        order = random.permutation(len(pool))
        return translate([[pool[k] for k in part] for part in np.split(order, ends[:-1])])
    return luck


class Levels:
    """nodes: list of (items, depth), from large to small groups. finest: the number of the finest group of every item."""
    def __init__(self, nodes, finest):
        self.nodes, self.finest = nodes, finest

    def __str__(self):
        if not self.nodes:
            return f'{len(self.finest)} items, no levels: nothing here beats luck'
        return f'{len(self.finest)} items, {len(self.nodes)} groups in the tree, {self.finest.max() + 1} finest groups, {max(d for _, d in self.nodes)} steps deep'


def find_levels(voices, luck, seed=0):
    """voices: list of tables (items x numbers). luck: a function that makes a copy without groups; the translators below give both."""
    random, nodes = np.random.default_rng(seed), []
    finest, number, todo = np.zeros(len(voices[0]), int), 0, [(np.arange(len(voices[0])), 0)]
    while todo:
        items, depth = todo.pop()
        real = False
        if len(items) >= SMALLEST:
            here = useful([v[items] for v in voices])
            if here:
                Z = join(here)
                real = beats_luck(first_cuts(Z), [first_cuts(join(useful(luck(items, random)) or here)) for _ in range(COPIES)])
                half = highest_split(Z)[1] if real else None
        if real:
            for part in (items[half], items[~half]):
                nodes.append((part, depth + 1))
                todo.append((part, depth + 1))
        else:
            finest[items] = number
            number += 1
    return Levels(nodes, finest)


# ---------------------------------------------------------------- translators: any data -> (voices, luck)
def text_table(texts, **how):
    """TF-IDF: a word counts more if it is frequent in this text and rare in the others. Returns a function text -> numbers."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    table = TfidfVectorizer(sublinear_tf=True, min_df=2, max_features=4000, **how).fit(texts)
    return lambda t: table.transform(t).toarray().astype(np.float32)


def translate_texts(texts, letters=True):
    """headlines or other short texts: words, and pieces of 3 to 5 letters"""
    tables = [text_table(texts, stop_words='english')] + ([text_table(texts, analyzer='char_wb', ngram_range=(3, 5))] if letters else [])
    translate = lambda bags: [t([' '.join(b) for b in bags]) for t in tables]
    bags = [t.split() for t in texts]
    return translate(bags), lucky_deal(bags, translate)


def translate_code(functions):
    """functions of a program, each a list of (name, is it called here?): words in the names, called functions, pieces of letters"""
    words = lambda t: [w.lower() for x in re.findall(r'[A-Za-z]+', t) for w in re.findall(r'[A-Z]?[a-z]{2,}|[A-Z]{2,}', x)]
    names = lambda bags: [' '.join(n for n, _ in b) for b in bags]
    calls = lambda bags: [' '.join(n for n, called in b if called) for b in bags]
    a, b, c = text_table(names(functions), analyzer=words), text_table(calls(functions), analyzer=str.split), text_table(names(functions), analyzer='char_wb', ngram_range=(3, 4))
    translate = lambda bags: [a(names(bags)), b(calls(bags)), c(names(bags))]
    return translate(functions), lucky_deal(functions, translate)


def translate_traits(X):
    """a table of yes/no or few-valued traits: one column for every value. Luck deals every trait out anew."""
    X = np.asarray(X)
    columns = [(c, v) for c in range(X.shape[1]) for v in np.unique(X[:, c])]
    translate = lambda T: [np.stack([T[:, c] == v for c, v in columns], 1).astype(np.float32)]
    return translate(X), lambda items, random: translate(np.stack([random.permutation(X[items, c]) for c in range(X.shape[1])], 1))


def standard(X):
    return ((X - X.mean(0)) / np.maximum(X.std(0), 1e-9)).astype(np.float32)


def translate_numbers(X):
    """a table of measurements: every column gets mean 0 and spread 1"""
    voices = [standard(np.asarray(X, float))]
    return voices, lucky_curve(voices)


def translate_sensors(over_time, frequencies):
    voices = [standard(over_time), standard(frequencies)]
    return voices, lucky_curve(voices)


def translate_pictures(X, side):
    """square grey pictures: pixels, sums of rows and columns, blurred pixels"""
    P = np.asarray(X, float).reshape(len(X), side, side)
    B = (P + np.roll(P, 1, 1) + np.roll(P, -1, 1) + np.roll(P, 1, 2) + np.roll(P, -1, 2)) / 5
    flat = P.reshape(len(P), -1)
    voices = [flat - flat.mean(0), standard(np.hstack([P.sum(1), P.sum(2)])), (B - B.mean(0)).reshape(len(P), -1)]
    return voices, lucky_curve(voices)
