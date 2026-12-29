"""look106: does zooming with new weights FIND levels or INVENT them? Made-up news whose true inside is known. Card C70.   invent.py <seed> <rooms>
NOTHING: articles share the words of a kind, nothing else. ONE EVENT: 12 reports of one thing. STORIES: 5 stories, no events inside. BOTH: 4 stories of 3 events of 2 to 5 reports.
Weights: new = rarity inside the room, counted again on every level; old = rarity in the archive. Check: tested = only if more bits are saved than in 95% of copies with exchanged words; untested = whenever bits are saved.
invented = articles that end in a group of two or more although no true group joins them (share of all articles); levels = how many times the ladder goes down (truth: 0, 0, 1, 2)."""
import sys, numpy as np, zoom as Z, recursive as R
seed, rooms = int(sys.argv[1]), int(sys.argv[2])
def make(k, g):
    if k == 'NOTHING': return Z.room(g, 24, 1, (1, 1), 0.)
    if k == 'ONE EVENT': return Z.room(g, 1, 1, (12, 12))
    if k == 'STORIES': return Z.room(g, 5, 1, (4, 6))
    return Z.room(g, 4, 3, (2, 5))
for k, truth in (('NOTHING', 0), ('ONE EVENT', 0), ('STORIES', 1), ('BOTH', 2)):
    for w in ('new', 'old'):
        for rule in ('tested', 'untested'):
            lev, inv, fs, fe, split = [], [], [], [], []
            for r in range(rooms):
                g = np.random.default_rng(1000 * seed + r); B, p, S, E = make(k, g); L = Z.zoom(B, p, seed=r, copies=20, kind=w, rule=rule); lev.append(len(L) - 1); y = L[-1]; bad = 0
                for q in range(y.max() + 1):
                    m = np.flatnonzero(y == q)
                    if len(L) > 1 and len(m) > 1: bad += len(m) - np.bincount(S[m]).max()
                inv.append(bad / len(B)); split.append(len(L) > 1); fs.append(R.f1(L[min(1, len(L) - 1)], S)); fe.append(R.f1(y, E))
            print(f'{k}|{truth}|{w}|{rule}|{np.mean(split):.2f}|{np.mean(lev):.2f}|{np.mean(inv):.3f}|{np.mean(fs):.2f}|{np.mean(fe):.2f}', flush=True)
