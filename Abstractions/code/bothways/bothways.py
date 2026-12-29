"""The ladder both ways. Card C97.

    a) hold: every item gets the name that costs least: distance to the middle of its box + the price of a change
    b) height of a division into k parts = (order - ties torn) / price.   No division above 1: the box is one whole

Items are the rows of a table in the order of time. Needs numpy, scipy, machine.py. No copies, no network.   Self-check: bothways.py"""
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from machine import distances

SMALLEST, MOST, PAST, ROUNDS = 6, 9, 2, 5


def entropy(p): return 0. if p <= 0 or p >= 1 else float(-(p * np.log2(p) + (1 - p) * np.log2(1 - p)))
def follow(items): return items[1:] == items[:-1] + 1                                   # does this item come right after the one before it?
def changes(name, next_to): return float((name[1:] != name[:-1])[next_to].mean()) if next_to.any() else 0.
def tidy(name): return np.unique(name, return_inverse=True)[1]


def hold(Z, name, items, wide=False):
    """pull stray items back (a jump model whose price of a change comes from the bits). -> names, or None if fewer than two parts are left"""
    next_to = follow(items)
    for _ in range(ROUNDS):
        k = name.max() + 1; middle = np.stack([Z[name == i].mean(0) for i in range(k)]); far = ((Z[:, None] - middle[None]) ** 2).sum(2)
        spread = max(far[np.arange(len(Z)), name].mean() / Z.shape[1], 1e-9); cost = far / (2 * spread * np.log(2))                 # bits
        if wide: size = np.maximum(np.array([far[name == i, i].mean() for i in range(k)]) / Z.shape[1], spread / 20); cost = far / (2 * size * np.log(2)) + Z.shape[1] / 2 * np.log2(size)      # every part its own spread (card C101)
        c = min(max(changes(name, next_to), 1 / len(Z)), .5); stay, move = -np.log2(1 - c), -np.log2(c / (k - 1))
        best, came = cost[0].copy(), np.zeros((len(Z), k), int)
        for i in range(1, len(Z)):
            j = int(best.argmin())
            if next_to[i - 1]: jump = best[j] + move < best + stay; came[i] = np.where(jump, j, np.arange(k)); best = np.where(jump, best[j] + move, best + stay) + cost[i]
            else: came[i] = j; best = best[j] + cost[i]                                 # a gap in time: any name may follow
        new = np.zeros(len(Z), int); new[-1] = best.argmin()
        for i in range(len(Z) - 1, 0, -1): new[i - 1] = came[i, new[i]]
        big = np.flatnonzero(np.bincount(new, minlength=k) >= SMALLEST)
        if len(big) < 2: return None
        if len(big) < k: new = big[((Z[:, None] - middle[big][None]) ** 2).sum(2).argmin(1)] * ~np.isin(new, big) + new * np.isin(new, big)      # too small parts go to the nearest other one
        new = tidy(new)
        if len(new) == len(name) and (new == name).all(): break
        name = new
    return name


def spread_left(Y, known):
    """log2 of the determinant of what is left of Y when these columns are known"""
    A = np.column_stack([np.ones(len(Y)), *known]); rest = Y - A @ np.linalg.lstsq(A, Y, rcond=None)[0]
    return float(np.linalg.slogdet(rest.T @ rest / len(Y) + 1e-9 * np.eye(Y.shape[1]))[1] / np.log(2))


def tightness(rest, name, k):
    """rest: what is left of every step. Spread of part i = s[i] x one common shape. -> log2 det of the shape, log2 of every s"""
    m, r = rest.shape; s = np.ones(k); count = np.maximum(np.bincount(name, minlength=k), 1)
    for _ in range(20):
        S = (rest / s[name][:, None]).T @ rest / m + 1e-9 * np.eye(r); far = (rest @ np.linalg.inv(S) * rest).sum(1); s = np.maximum(np.bincount(name, far, k) / count / r, 1 / 20)
    S = (rest / s[name][:, None]).T @ rest / m + 1e-9 * np.eye(r); return np.linalg.slogdet(S)[1] / np.log(2), np.log2(s), float((rest @ np.linalg.inv(S) * rest / s[name][:, None]).sum())


def height(Z, name, items, past=PAST, own=False, wide=False, entry=False):
    """own: every part pays for the place of its middle by its own size (card C99), else by the size of the whole box (EX43)
    -> dict: height, order, torn, price, changes; bits for the whole box"""
    k, (n, d) = name.max() + 1, Z.shape; middle = np.stack([Z[name == i].mean(0) for i in range(k)]); size = np.bincount(name)
    Y = Z @ np.linalg.svd((middle - Z.mean(0)) * np.sqrt(size)[:, None], full_matrices=False)[2][:min(k - 1, d)].T                          # the space spanned by the middles
    now = np.flatnonzero(items[past:] - items[:-past] == past) + past; place = d / 2 * (np.log2(size).sum() - np.log2(n)) if own else (k - 1) * d / 2 * np.log2(n); none = dict(height=0., order=0., torn=0., price=place, changes=0.)
    if len(now) < 3 * (past * Y.shape[1] + k): return none                              # too few steps in a row to judge
    box = [(name[now] == i).astype(float) for i in range(1, k)]; before = [Y[now - t] for t in range(1, past + 1)]
    order = len(now) / 2 * (spread_left(Y[now], []) - spread_left(Y[now], box)); left = len(now) / 2 * (spread_left(Y[now], before) - spread_left(Y[now], [*box, *before]))
    c = float((name[now] != name[now - 1]).mean()); price = len(now) * (entropy(c) + c * np.log2(max(k - 1, 1))) + place
    if wide:
        A = np.column_stack([np.ones(len(now)), *box, *before]); rest = Y[now] - A @ np.linalg.lstsq(A, Y[now], rcond=None)[0]; shape, s, far = tightness(rest, name[now], k); m = np.maximum(np.bincount(name[now], minlength=k), 1); r = Y.shape[1]
        more = len(now) / 2 * spread_left(Y[now], before) - len(now) / 2 * shape - r / 2 * float(m @ s) - (far - len(now) * r) / 2 / np.log(2); dear = price + (np.log2(m).sum() - np.log2(len(now))) / 2 + 1
        if more - dear > left - price: order, left, price = order + more - left, more, dear           # the shorter description wins
    if entry:                                                                          # card C106: the first item after a gap has no past in this box; here the name must tell all
        new = np.flatnonzero(np.r_[True, items[1:] != items[:-1] + 1]); T = Y - Y.mean(0); W = Y - np.stack([Y[name == i].mean(0) for i in range(k)])[name]; eye = 1e-9 * np.eye(Y.shape[1]); A, V = T.T @ T / n + eye, W.T @ W / n + eye
        bits = lambda E, S: float((np.einsum('ij,jk,ik->i', E[new], np.linalg.inv(S), E[new]).sum() / np.log(2) + len(new) * np.linalg.slogdet(S)[1] / np.log(2)) / 2); share = np.bincount(name[new], minlength=k) / len(new); share = share[share > 0]
        more = bits(T, A) - bits(W, V); order += more; left += more; price += len(new) * -float((share * np.log2(share)).sum())
    return dict(height=left / price, order=order, torn=order - left, price=price, changes=c)


def divide(Z, items, most=MOST, pull=True, own=False, wide=False, wide_pull=False, entry=False):
    """-> the smallest division that pays (names), and the best height seen.   wide_pull 'best': both ways of pulling back are tried, the shorter description wins (card C103)"""
    tree, best = linkage(distances(Z), 'ward'), 0.
    for k in range(2, most + 1):
        start = tidy(fcluster(tree, k, 'maxclust'))
        if start.max() + 1 < k: break
        if not pull and np.bincount(start).min() < SMALLEST: continue
        names = [hold(Z, start, items, way) for way in ((False, True) if wide_pull == 'best' else (wide_pull,))] if pull else [start]
        tried = [(height(Z, name, items, own=own, wide=wide, entry=entry), name) for name in names if name is not None]
        if not tried: continue
        h, name = max(tried, key=lambda t: (t[0]['height'] - 1) * t[0]['price']); h = h['height']; best = max(best, h)
        if h > 1: return name, h
    return None, best


def climb(D, most=MOST, pull=True, own=False, wide=False, wide_pull=False, entry=False):
    """-> list of (items, height of the division that made them), and the height of the whole table"""
    todo, nodes, first = [np.arange(len(D))], [], None
    while todo:
        items = todo.pop(0)
        if len(items) < 2 * SMALLEST: continue
        name, h = divide(D[items], items, most, pull, own, wide, wide_pull, entry); first = h if first is None else first
        if name is not None:
            for i in range(name.max() + 1): nodes.append((items[name == i], h)); todo.append(items[name == i])
    return nodes, first


if __name__ == '__main__':
    g = np.random.default_rng(0); n = 1200; at = np.arange(n)
    y = np.cumsum(g.random(n) < .0125) % 2; Z = g.normal(size=(n, 4)); Z[:, 0] += 4 * y
    stray = np.where(g.random(n) < .05, 1 - y, y); held = hold(Z, stray, at); wrong = lambda a: min((a != y).mean(), (a == y).mean())
    assert wrong(stray) > .03 and wrong(held) < .01, ('stray names must be pulled back', wrong(stray), wrong(held))
    a, b = height(Z, stray, at), height(Z, held, at); assert b['height'] > 1 > a['height'] and abs(a['order'] - a['torn'] - a['height'] * a['price']) < 1e-6, (a, b)
    c = height(Z, held, at, own=True); one, two = np.bincount(held); assert abs(b['price'] - c['price'] - 2 * (2 * np.log2(n) - np.log2(one) - np.log2(two))) < 1e-6 and abs(b['order'] - c['order']) < 1e-9, 'own size: only the place cost changes'
    u = np.cumsum(g.random(n) < .05) % 2; W = g.normal(size=(n, 4)) * np.where(u, 4, 1)[:, None]; W[:, 0] += 4 * u; e, f = height(W, u, at, own=True), height(W, u, at, own=True, wide=True)
    assert abs(tightness(W - np.where(u[:, None], W[u == 1].mean(0), W[u == 0].mean(0)), u, 2)[1] @ [-1, 1] - 4) < .3, 'one part is 4 times wider: log2 of the ratio of its square is 4'
    assert f['height'] > e['height'] and abs(height(Z, held, at, own=True, wide=True)['height'] - c['height']) < .1, 'own spread: helps when spreads differ, changes nothing when they are equal'
    three = np.repeat(g.integers(3, size=n // 40), 40); X = g.normal(size=(n, 4)); X[:, :3] += 6 * np.eye(3)[three]; nodes, first = climb(X)
    fine = max((min((np.isin(at, q) == (three == 0)).mean() for _ in [0]) for q, _ in nodes), default=0); assert first > 1 and fine > .98, (first, fine)
    print(f"bothways: 5% stray names, height {a['height']:.2f}; pulled back {b['height']:.2f}, wrong names {wrong(held):.1%}; three clear groups found, {len(nodes)} boxes")
