"""LOOP-NEWS: the fresh labels, second version, after the outside review of 2026-12-24 and BEFORE any method was scored on them. AI labels. The first version stays (labels.json).
THE RULE. One event = one happening, one decision, or one person's one speech. Reports of it from any side belong to it: numbers, reactions and tributes to a death, the immediate aftermath on the same day, a portrait written because of it. A later step is its own event: arrest after custody, a hearing after the appeal, the next day's mood. In a long debate each announcement or speech is its own event; the two sides of one demand are one event. Figures for another area are another event.
WIDE = the other reading, reported beside it: each long Assembly debate (sports; El Nino) is one event."""
import json
from pathlib import Path
import fresh_labels as F
SPLIT = [166]; MOVE = {427: 329, 181: 73, 304: 303, 223: 15, 252: 315}      # article: joins the event of this one
WIDE = [[4, 32], [303, 367, 344, 357]]
def group(wide=False):
    G = [set(map(int, g.split())) for g in F.SAME.split('|')]
    for a in SPLIT: next(g for g in G if a in g).discard(a)
    for a, b in MOVE.items():
        for g in G: g.discard(a)
        h = next((g for g in G if b in g), None)
        if h is None: h = {b}; G.append(h)
        h.add(a)
    if wide:
        for w in WIDE: J = set(w).union(*(g for g in G if g & set(w))); G = [g for g in G if not g & J] + [J]
    return [sorted(g) for g in G if len(g) > 1]
if __name__ == '__main__':
    d = Path(__file__).resolve().parents[2] / 'results/news-fresh'; R = json.loads((d / 'pool.json').read_text('utf-8')); out = {}
    for name, w in (('strict', False), ('wide', True)): e = {i: k for k, g in enumerate(group(w)) for i in g}; k = len(group(w)); out[name] = [e[i] if i in e else k + i for i in range(len(R))]; print(name, len(set(out[name])), 'events', sum(len(g) * (len(g) - 1) // 2 for g in group(w)), 'true pairs')
    p = d / 'labels2.json'; assert not p.exists(), 'labels2 exist'; p.write_text(json.dumps([dict(url=r['url'], n=r['n'], strict=a, wide=b) for r, a, b in zip(R, out['strict'], out['wide'])]), encoding='utf-8')
