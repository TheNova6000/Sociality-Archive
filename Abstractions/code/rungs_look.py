"""look119, second part: the boxes stay (.30); a rung above them from the same tree. Preview."""
import sys; sys.path.insert(0, 'Abstractions/code'); from two_levels import *
E = json.load(open('data/events.json', encoding='utf8'))['events']; A = X.Archive([a for e in E for a in e['articles']], 'data/word-vectors.npz'); O = analyse.read_openings()
for key in ('Trade Truce For 6', 'Dense fog disrupts Delhi airport', 'accuse each other of violating'):
    e = max((e for e in E if key in e['title'] and e['pieces']), key=lambda e: len(e['articles'])); r, t = rows_of(e, O, A); box = {i: k for k, c in enumerate(clusters(t, list(range(len(r))))) for i in c}
    for up in (.20,):
        G = [[i for i in c if r[i]['headline']] for c in clusters(t, list(range(len(r))), up)]; G = [c for c in G if c]; print(f"\n== {e['title'][:70]} | boxes {len({box[i] for c in G for i in c})} | rung above ({up}) {len(G)}")
        for c in sorted(G, key=min):
            B = {}; [B.setdefault(box[i], []).append(i) for i in c]; print(f' ({len(c)} articles)')
            for b in B.values(): print(f"     [{len(b)}] {r[max(b, key=lambda i: t[i, b].sum())]['text'][:100]}")
