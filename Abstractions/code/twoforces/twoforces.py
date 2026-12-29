"""Two forces, one equation. Card C96.

    height of a cut = (order - ties torn) / price        above 1: a real border.  No cut above 1: one whole.

Items are the rows of a table in the order of time. Needs numpy and machine.py (highest_split). No copies, no network.
Self-check: twoforces.py"""
import numpy as np
from machine import highest_split

SMALLEST = 6


def entropy(p):
    """bits to say yes or no when yes has the share p"""
    return 0. if p <= 0 or p >= 1 else float(-(p * np.log2(p) + (1 - p) * np.log2(1 - p)))


def left_over(y, known):
    """spread of y that is left when these columns are known (a straight-line guess)"""
    A = np.column_stack([np.ones(len(y)), *known]); rest = y - A @ np.linalg.lstsq(A, y, rcond=None)[0]
    return max(float(rest @ rest), 1e-12)


def height(D, items, half, past=2):
    """D: whole table. items: row numbers of this box, rising. half: which of them lie in the first part.
    past = 0 counts one force only: every item alone (card C95). past = 1, 2: the steps before are known, so ties are counted.
    -> dict: height, order, torn (ties torn), price; all in bits for the whole box"""
    line = D[items[half]].mean(0) - D[items[~half]].mean(0); y = D[items] @ (line / max(np.linalg.norm(line), 1e-12)); box = half.astype(float)
    n = len(items); place = D.shape[1] / 2 * np.log2(n)                                         # price of saying where the new part lies
    order = lambda i: len(i) / 2 * np.log2(left_over(y[i], []) / left_over(y[i], [box[i]]))
    if not past:
        price = n * entropy(half.mean()) + place; o = order(np.arange(n))
        return dict(height=o / price, order=o, torn=0., price=price)
    now = np.flatnonzero(items[past:] - items[:-past] == past) + past                            # steps whose last `past` steps lie in this box too
    if len(now) < 2 * (past + 3): return dict(height=0., order=0., torn=0., price=place)         # too few steps in a row to judge
    before = [y[now - k] for k in range(1, past + 1)]
    left = len(now) / 2 * np.log2(left_over(y[now], before) / left_over(y[now], [box[now], *before]))
    price = len(now) * entropy((box[now] != box[now - 1]).mean()) + place; o = order(now)
    return dict(height=left / price, order=o, torn=o - left, price=price)


def climb(D, past=2, smallest=SMALLEST):
    """Ward's highest split, kept if its height is above 1; then the same inside. -> list of (items, height of the cut that made them), height of the first cut"""
    todo, nodes, first = [np.arange(len(D))], [], None
    while todo:
        items = todo.pop(0)
        if len(items) < smallest: continue
        half = highest_split(D[items])[1]; h = height(D, items, half, past)['height']
        if first is None: first = h
        if h > 1:
            for part in (items[half], items[~half]): nodes.append((part, h)); todo.append(part)
    return nodes, first


if __name__ == '__main__':
    g = np.random.default_rng(0); n = 20000
    y = np.cumsum(g.random(n) < .1) % 2; X = g.normal(size=(n, 1)) + 8 * y[:, None]; a = height(X, np.arange(n), y == 1, 1); one = height(X, np.arange(n), y == 1, 0)
    assert abs(a['height'] - 3.07) < .15 and abs(one['height'] - 2.04) < .1, ('hand sum of card C96: 3.1 with both forces, 2.0 with one', a, one)
    assert abs(a['torn'] / n - .60) < .05, 'hand sum: ties torn .60 bits a step'
    N = g.normal(size=(n, 1)); b = height(N, np.arange(n), N[:, 0] > 0, 0)
    assert abs(b['height'] - .73) < .03, ('hand sum of card C95: a bell cut in the middle has .73', b)
    s = np.array([0, 1, 2, 10, 11, 12.])[:, None]; c = height(s, np.arange(6), s[:, 0] > 5, 0)
    assert abs(c['order'] - 15.8) < .01 and abs(c['price'] - 7.29) < .01, ('hand sum of card C95', c)
    print(f"twoforces: hand sums hold; two places 8 apart {one['height']:.2f} with one force, {a['height']:.2f} with both; a bell {b['height']:.2f}")
