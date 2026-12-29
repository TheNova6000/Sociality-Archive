"""look118, card C86: message and extras. Preview only, the app is not changed. Reads data only.   two_levels.py"""
import json, sys, numpy as np
from collections import Counter
sys.path.insert(0, 'pipeline/process'); import analyse, pieces as X
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
SAME_MEANING = '''begin start commence|truce ceasefire|accuse blame allege accusation allegation|violate breach break violation|kill dead die death fatal|
injure hurt wound|arrest nab held detain|say tell claim state|agree accept approve nod|announce declare unveil|cancel scrap ground|delay late postpone|win beat defeat clinch|
meet talk discuss|protest rally agitation demonstration|attack strike raid bombing bombardment assault|warn caution|urge ask seek call demand|resign quit|hike raise increase rise|
cut reduce drop fall decline|court bench|police cop|student pupil|crash collision accident mishap|blaze fire|flood inundate|probe investigate inquiry investigation|price rate cost'''
PHRASES = [(r'\\b(?:takes?|took|taking|comes?|came|goes|went) (?:into |in )?(?:effect|force|hold)\\b', 'begins'), (r'\\bgets? underway\\b', 'begins'), (r'\\bcease-fire\\b', 'ceasefire'), (r'\\bcall(?:s|ed)? off\\b', 'cancels'), (r'\\bdeath toll\\b', 'killed')]
def with_meaning():
    """words of one line count as one word; phrases are rewritten first"""
    import re; plain, cut0 = X.stem, X.cut; one = {plain(w): plain(line.split()[0]) for line in SAME_MEANING.replace('\n', '').split('|') for w in line.split()}
    X.stem = lambda w: one.get(plain(w), plain(w))
    def cut(t):
        for a, b in PHRASES: t = re.sub(a, b, t, flags=re.I)
        return cut0(t)
    X.cut = cut
TOP = 6
HOLDS, LEAST, SMALLEST = .8, 3, 3   # a headline holds a message with this share of its core; a core has 3 words or more; a message has 3 headlines or more
def stems(r): return {X.stem(w) for w in r['words']}
def clusters(table, idx, line=X.SAME):
    if len(idx) < 2: return [list(idx)]
    F = 1 - table[np.ix_(idx, idx)]; np.fill_diagonal(F, 0); g = fcluster(linkage(squareform(F, checks=False), 'average'), 1 - line + 1e-9, 'distance'); return [[idx[i] for i in np.flatnonzero(g == k)] for k in dict.fromkeys(g)]
def core(rows, m): c = Counter(x for i in m for x in stems(rows[i])); keep = [x for x, n in c.items() if n > len(m) / 2]; return set(sorted(keep, key=lambda x: (-c[x], x))[:TOP])
def messages(rows, table, holds=HOLDS):
    """-> list of (members, core). Largest box first: it takes every headline that holds its core; what is left is grouped again."""
    idx = [i for i, r in enumerate(rows) if r['headline']]; allq = list(range(len(rows))); left = [[i for i in c if rows[i]['headline']] for c in clusters(table, allq)]; left = [c for c in left if c]; out = []
    while left:
        big = max(left, key=lambda c: (len(c), -c[0])); left.remove(big); k = core(rows, big)
        if len(big) >= SMALLEST and len(k) >= LEAST:
            take = lambda i: len(stems(rows[i]) & k) >= holds * len(k); stay = [i for i in big if take(i) or len(stems(rows[i]) & k) >= .5 * len(k) and not stems(rows[i]) - k]
            gone = [i for i in big if i not in stay]; more = [i for c in left for i in c if take(i)]; left = [c for c in ([i for i in c if i not in more] for c in left) if c]
            if len(stay) >= SMALLEST: big = sorted(stay + more); left += [c for c in clusters(table, gone)] if gone else []; k = core(rows, big)
        out.append((big, k))
    return sorted(out, key=lambda m: m[0][0])
def extras(rows, table, m, k):
    """headlines that add two words or more to the core, those with the same addition together"""
    add = {i: [w for w in rows[i]['words'] if X.stem(w) not in k] for i in m}; long = [i for i in m if len(add[i]) >= 2]; groups = []
    for i in long:
        s = {X.stem(w) for w in add[i]}; g = next((g for g in groups if len(s & g[1]) >= .5 * min(len(s), len(g[1]))), None)
        if g: g[0].append(i); g[1].update(s)
        else: groups.append([[i], set(s)])
    return [g for g, _ in groups]
def rows_of(e, O, A): r = X.split_articles(e['articles'], O, A); return r, X.likeness(r, A)
if __name__ == '__main__':
    if 'plain' not in sys.argv: with_meaning()
    E = json.load(open('data/events.json', encoding='utf8'))['events']; A = X.Archive([a for e in E for a in e['articles']], 'data/word-vectors.npz'); O = analyse.read_openings()
    for key in ('Trade Truce For 6', 'Dense fog disrupts Delhi airport', 'accuse each other of violating'):
        e = max((e for e in E if key in e['title'] and e['pieces']), key=lambda e: len(e['articles'])); r, t = rows_of(e, O, A); M = messages(r, t); print('\n==', e['title'], '| boxes now', len(e['pieces']), '| messages', len(M))
        for m, k in M:
            name = max(m, key=lambda i: (round(t[i, m].sum(), 6) - .15 * len({X.stem(w) for w in r[i]['words']} - k), -i)); print(f"\n[{len(m)}] {r[name]['text'][:110]}   core: {' '.join(sorted(k)) if len(m) > 2 else ''}")
            for g in extras(r, t, m, k) if len(m) > 2 else []: print('      also:', f'({len(g)})', r[g[0]]['text'][:120])
            if len(m) == 2: print('      and:', r[[i for i in m if i != name][0]]['text'][:110])
