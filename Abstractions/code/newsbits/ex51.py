"""EX51: stray articles are pulled back to their story. Card C107.   ex51.py <seed> <scale> <processors>   (Kaggle, internet)
Data and app as in EX47 (Olympics news, titles, sorted by people). scale below 1 = made-up titles, the data is not opened.
LIVE the app, cut .22 | PULL the repair (pull.py) | ALONE only single articles may move | LOOSE the same tree cut lower, as many stories as PULL | PERFECT every stray goes to the largest piece of its event that shares a word and is within reach (uses the labels, described only)
Writes groups, events, hours and counts; no titles, no addresses."""
import json, sys, time
from datetime import datetime, timezone
import numpy as np
from scipy.cluster.hierarchy import fcluster
import events_live as E, newsbits as B
from ex47 import data
from pull import REACH, Pull, bag

t0 = time.time(); say = lambda *a: print(*a, f'| {time.time() - t0:.0f} s', flush=True)


def live(titles, hours): empty = [''] * len(titles); return np.array(E.group_together(E.three_views(titles, empty, empty), [datetime.fromtimestamp(h * 3600, timezone.utc).isoformat() for h in hours]))


def loose(tree, stories):
    """the cut of the app's own tree with the number of stories nearest to this"""
    cuts = np.unique(tree[:, 2]); a, b = 0, len(cuts) - 1; count = lambda c: fcluster(tree, c, 'distance').max()
    while b - a > 1: m = (a + b) // 2; a, b = (m, b) if count(cuts[m]) > stories else (a, m)
    c = min(cuts[[a, b]], key=lambda c: abs(count(c) - stories)); return fcluster(tree, c, 'distance') - 1, float(1 - c)


def perfect(titles, hours, y, v):
    bags, v = [set(bag(t)) for t in titles], v.copy(); start = v.copy()
    for e in range(y.max() + 1):
        rows = np.flatnonzero(y == e); names, n = np.unique(start[rows], return_counts=True); whole = {s: np.bincount(y[start == s]).argmax() == e for s in names}; homes = [s for s in names if whole[s]] or [names[0]]; home = max(homes, key=lambda s: n[list(names).index(s)]); inside = rows[start[rows] == home]
        if not whole[home]: v[inside] = v.max() + 1; home = v.max()
        for i in rows[v[rows] != home]:
            if any(abs(hours[i] - hours[j]) <= REACH and bags[i] & bags[j] for j in inside): v[i] = home
    return np.unique(v, return_inverse=True)[1]


if __name__ == '__main__':
    seed, real = int(sys.argv[1]), float(sys.argv[2]) >= 1; g = np.random.default_rng(seed); titles, hours, y = data() if real else B.made(g); order = np.argsort(hours, kind='stable'); titles, hours, y = [titles[i] for i in order], hours[order], np.unique(y[order], return_inverse=True)[1]; say(len(y), 'articles', y.max() + 1, 'events')
    v = live(titles, hours); say('app', v.max() + 1, 'stories'); p = Pull(titles, hours, v); pulled, moved = p.run(); say('pulled', moved, 'L', p.L); alone, moved1 = Pull(titles, hours, v).run(only_alone=True); say('only single ones', moved1)
    tree = B.live_tree(titles, hours); low, cut = loose(tree, pulled.max() + 1); say('looser cut', round(cut, 4), low.max() + 1, 'stories for', pulled.max() + 1); out = dict(y=y, hours=hours, LIVE=v, PULL=pulled, ALONE=alone, LOOSE=low, PERFECT=perfect(titles, hours, y, v)); dealt = []
    for k in range(3): d = B.deal(titles, g); w = live(d, hours); q = Pull(d, hours, w); _, m = q.run(); dealt.append(dict(n=len(d), L=q.L, **m)); say('words dealt out', k, dealt[-1])
    np.savez_compressed('ex51.npz', **out); json.dump(dict(seed=seed, real=real, L=p.L, moved=moved, alone=moved1, cut=cut, dealt=dealt), open('ex51.json', 'w')); say('done')
