"""VOID since 2026-12-25 (card C70): splits rooms without the check against shuffled copies and so invents groups. Kept as record. Was: the system for the second clean test (card C60).   Self-check: final.py
Up: events (48 hours, cut .26), one round of joining without time (recursive.py). Down: every room of 4 or more is split where most bits are saved, if any are; weights = rarity in the archive; once. Opponent: the normal tree without time, its cut by the same rule as the climb."""
import numpy as np, recursive as R, zoom as Z
CUT, COPIES = .26, 40
def down(B, p, C, rooms):
    out = rooms * 10000
    for a in range(rooms.max() + 1):
        i = np.flatnonzero(rooms == a); y = Z.split(B[i], p, C, kind='old', rule='untested')[0] if len(i) >= 4 else None
        if y is not None: out[i] += y
    return R.tidy(out)
def run(B, idf, C, h):
    """B: articles x words; idf: log(all articles / articles with the word); C: worth of word pairs; h: hours -> groups per method"""
    K = R.match(B, idf, C); N = [R.match(R.shuffle(B, np.random.default_rng(1000 + c)), idf, C) for c in range(COPIES)]; F = K * np.exp(-abs(h[:, None] - h[None]) / 48); np.fill_diagonal(F, 1); g = R.cut(R.tree(F), CUT); r = R.climb(K, N, g, most=1); rooms = g if not r or r[0]['groups'] is None else r[0]['groups']
    t = R.tree(K); c = R.height(t, [R.tree(x) for x in N]); return dict(EVENTS=g, ROOMS=rooms, ZOOM=down(B, np.exp(-idf), C, rooms), TREE=np.arange(len(B)) if c is None else R.cut(t, c))
if __name__ == '__main__':
    q = [Z.room(np.random.default_rng(s), 4, 2) for s in range(5)]; B = np.vstack([x[0] for x in q]); st = np.concatenate([x[2] + 100 * i for i, x in enumerate(q)]); ev = np.concatenate([x[3] + 100 * i for i, x in enumerate(q)]); r = run(B, -np.log(q[0][1]), None, ev * 3.); f = {a: round(float(R.f1(y, st)), 2) for a, y in r.items()}; w = np.repeat(np.arange(5), [len(x[0]) for x in q]); d = R.f1(down(B, q[0][1], None, w), st); print('made-up news, stories:', f, '| rooms made too wide: %.2f, after the split %.2f' % (R.f1(w, st), d)); assert f['ZOOM'] > .9 and f['ZOOM'] >= f['ROOMS'] and d > .9 > R.f1(w, st)
