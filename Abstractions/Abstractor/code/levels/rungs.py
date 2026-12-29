"""The ladder, rung by rung: which groups live longer than in shuffled data? Plan: docs/PLAN-LEVELS-1.md.   Self-check: rungs.py
Items = sets of words with an importance, and a time span. Likeness = matching with equal words, both ways, fading with the gap in time. Tree by average link.
Life of a group = log(likeness where it forms / likeness where it joins something else). Shuffle: items of one day exchange words; every item keeps its number of words, every word its number of items.
A group's p = share of the groups of its size class (2, 3-4, 5-8, 9 and more) in all shuffled copies that live at least as long. Real = kept by Benjamini and Hochberg at 5%: of the groups called real about one in twenty may be chance. Real groups become single items (nested ones: the longest-lived first), and the next rung starts.
Down: inside every real group of 4 or more the same question is asked again, with words exchanged only among its own members. So an event hidden in a story is compared with its story, not with all news."""
import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import squareform
FLOOR = .02
size_class = lambda s: 0 if s == 2 else 1 if s <= 4 else 2 if s <= 8 else 3
def likeness(B, idf, t0, t1, width):
    """B: items x words, true/false"""
    I = B * idf; I = I / np.maximum(I.sum(1, keepdims=True), 1e-9); S = I @ B.T.astype(np.float32); S = (S + S.T) / 2; gap = np.maximum(np.maximum(t0[:, None] - t1[None], t0[None] - t1[:, None]), 0); S *= np.exp(-gap / width); np.fill_diagonal(S, 1); return S
def lives(S):
    """-> members, size, birth, life of every group in the tree"""
    n = len(S); D = np.clip(1 - S, 0, 1); np.fill_diagonal(D, 0); Z = linkage(squareform(D, checks=False), 'average'); up = np.full(2 * n - 1, FLOOR); hi = np.maximum(1 - Z[:, 2], FLOOR); up[Z[:, 0].astype(int)] = hi; up[Z[:, 1].astype(int)] = hi; return Z, Z[:, 3].astype(int), hi, np.log(hi / up[n:])
def members(Z):
    n = len(Z) + 1; M = [[i] for i in range(n)]
    for a, b in Z[:, :2].astype(int): M.append(M[a] + M[b])
    return M[n:]
def shuffle(B, day, g, rounds=6):
    """exchange of words inside a day (curveball: two items pool what only one of them has and deal it out again)"""
    rows = [set(np.flatnonzero(b)) for b in B]
    for d in np.unique(day):
        i = np.flatnonzero(day == d)
        if len(i) < 2: continue
        for _ in range(rounds):
            p = g.permutation(i)
            for a, b in zip(p[::2], p[1::2]):
                x, y = rows[a] - rows[b], rows[b] - rows[a]
                if x and y: pool = g.permutation(np.array(list(x | y))); c = rows[a] & rows[b]; rows[a] = c | set(pool[:len(x)].tolist()); rows[b] = c | set(pool[len(x):].tolist())
    out = np.zeros_like(B)
    for a, r in enumerate(rows): out[a, list(r)] = True
    return out
def dead(B, idf, t0, t1, day, width, seed):
    """lives and size classes of all groups in one shuffled copy"""
    g = np.random.default_rng(seed); _, s, _, l = lives(likeness(shuffle(B, day, g), idf, t0, t1, width)); return l, np.array([size_class(x) for x in s])
def pick(s, l, null, q=.05, skip=None):
    """null: per class the sorted lives of all shuffled groups. -> true for every group kept"""
    c = np.array([size_class(x) for x in s]); p = np.array([(1 + len(null[k]) - np.searchsorted(null[k], v - 1e-12)) / (1 + len(null[k])) for k, v in zip(c, l)]); use = np.flatnonzero((l > 0) & (np.ones(len(l), bool) if skip is None else ~skip)); keep = np.zeros(len(l), bool)
    if len(use): o = use[np.argsort(p[use])]; ok = np.flatnonzero(p[o] <= q * np.arange(1, len(o) + 1) / len(use)); keep[o[:ok[-1] + 1] if len(ok) else []] = True
    return keep
pool = lambda R: [np.sort(np.concatenate([l[c == k] for l, c in R] or [np.zeros(0)])) for k in range(4)]
def real(Z, l, ok):
    M = members(Z); used, out = set(), []
    for a in np.argsort(-l):
        if ok[a] and not used & set(M[a]): used |= set(M[a]); out.append((sorted(M[a]), float(l[a])))
    return out
def climb(B, idf, h, width=48., copies=400, test=100, most=5, seed=0, run=map):
    """-> list of rungs: groups of ARTICLES, their lives, bars, share of shuffled copies that wrongly show something"""
    items = [[a] for a in range(len(B))]; B, t0, t1, out = B.copy(), h.copy(), h.copy(), []
    for r in range(most):
        if len(items) < 8: break
        day = np.floor(t0 / 24).astype(int); L = list(run(_job, [(B, idf, t0, t1, day, width * 2 ** r, seed + 100000 * r + c) for c in range(copies + test)])); null = pool(L[:copies]); of = np.array([2, 4, 8, 9]); false = float(np.mean([pick(of[c], l, null).any() for l, c in L[copies:]])); Z, s, b, l = lives(likeness(B, idf, t0, t1, width * 2 ** r)); G = real(Z, l, pick(s, l, null)); out.append(dict(items=len(items), false=false, groups=[sorted(a for i in m for a in items[i]) for m, _ in G], parts=[[items[i] for i in m] for m, _ in G], life=[v for _, v in G]))
        if not G: break
        used = {i for m, _ in G for i in m}; keep = [i for i in range(len(items)) if i not in used]; new = [m for m, _ in G] + [[i] for i in keep]; B = np.stack([B[m].any(0) for m in new]); t0, t1 = np.array([t0[m].min() for m in new]), np.array([t1[m].max() for m in new]); items = [sorted(a for i in m for a in items[i]) for m in new]
    return out
def descend(B, idf, h, group, width=48., copies=400, seed=0, run=map):
    """real groups inside one group, and inside those: -> list of (depth, members, life); depth 1 = directly inside"""
    out, todo = [], [(1, sorted(group))]
    while todo:
        d, m = todo.pop()
        if len(m) < 4: continue
        b, t = B[m], h[m]; k = b.any(0); b = b[:, k]; L = list(run(_job, [(b, idf[k], t, t, np.zeros(len(m), int), width, seed + 1000 * m[0] + 7 * d + c) for c in range(copies)])); Z, s, _, l = lives(likeness(b, idf[k], t, t, width))
        for g, v in real(Z, l, pick(s, l, pool(L), skip=s == len(m))): g = [m[i] for i in g]; out.append((d, g, v)); todo.append((d + 1, g))
    return out
def _job(q): return dead(*q)
def made(levels, seed=0, n=120, clear=5):
    """made-up news: 2 = events inside stories, 1 = events only, 0 = no structure"""
    g = np.random.default_rng(seed); V = 1500; ev, st = np.repeat(np.arange(n // 4), 4), np.repeat(np.arange(n // 20), 20); pool = lambda k: g.choice(np.arange(300, V), k, replace=False); E, S = {e: pool(10) for e in set(ev)}, {s: pool(24) for s in set(st)}; B = np.zeros((n, V), bool)
    for a in range(n):
        w = list(g.choice(300, 8, replace=False)) + (list(g.choice(E[ev[a]], clear, replace=False)) if levels else list(pool(clear))) + (list(g.choice(S[st[a]], 7, replace=False)) if levels > 1 else list(pool(7))); B[a, w] = True
    B = B[:, B.any(0)]; return B, np.log(5 * n / B.sum(0)).astype(np.float32), np.sort(g.uniform(0, 47, n)), ev, st
if __name__ == '__main__':
    for k in (2, 1, 0):
        B, idf, h, ev, st = made(k, k); s = shuffle(B, np.zeros(len(B), int), np.random.default_rng(1)); assert (s.sum(0) == B.sum(0)).all() and (s.sum(1) == B.sum(1)).all() and (s != B).any(); R = climb(B, idf, h, copies=300, test=100); T = [len(r['groups']) for r in R]; pure = lambda G, y: np.mean([len(set(y[g])) == 1 for g in G]) if G else 1.
        inside = [g for m in R[0]['groups'] for _, g, _ in descend(B, idf, h, m, copies=200)]; both = lambda y: [g for g in R[0]['groups'] + inside if len(set(y[g])) == 1]
        print(f'made-up with {k} levels: rungs upwards {T}, wrong alarms {[round(r["false"], 2) for r in R]} | found inside them {len(inside)} | groups that are one event {len([g for g in both(ev) if len(g) > 1])} of 30, one story {len([g for g in both(st) if len(g) > 8])} of 6')
