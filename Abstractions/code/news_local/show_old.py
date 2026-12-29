"""Show the 555 with their present events, for relabelling by the written rule.   show_old.py groups | alone <from> <to>"""
import collections, json, sys
P = {r['url']: r for r in json.load(open('../data/label_pool.json', encoding='utf8'))}; L = json.load(open('../pipeline/labels/events-2026-12-20.json', encoding='utf8')); n = {r['url']: i for i, r in enumerate(json.load(open('../data/label_pool.json', encoding='utf8')))}; G = collections.defaultdict(list)
for r in L: G[r['event']].append(r['url'])
show = lambda u, m: f"{n[u]} {P[u]['source'][:5]} | {P[u]['title'][:m]}"
if sys.argv[1] == 'groups':
    for e, U in G.items():
        if len(U) > 1: print(f'[{e}]', *(f"\n   {show(u, 125)} | {' '.join((P[u].get('excerpt') or '').split())[:70]}" for u in sorted(U, key=n.get)))
else:
    one = sorted((U[0] for U in G.values() if len(U) == 1), key=n.get)
    for u in one[int(sys.argv[2]):int(sys.argv[3])]: print(show(u, 105))
