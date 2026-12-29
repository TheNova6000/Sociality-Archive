"""Reads look98 by the plan of card C59: what works, part by part.   recount98.py [folder]"""
import json, sys, numpy as np
from pathlib import Path
D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('results/look98'); J = json.load(open(D / 'kaggle-look98.json')); S = J['sets']; lab = D / 'stories.json'; lab = lab if lab.exists() else Path('results/news-fresh/stories.json'); wd = D / 'words.json'; wd = wd if wd.exists() else Path('results/look97/words.json'); by = {r['url']: r['story'] for r in json.load(open(lab))}; y = np.unique([by[u] for u in json.load(open(wd))['fresh']['urls']], return_inverse=True)[1]
if len(sys.argv) < 2:
    old = json.load(open('results/look97/kaggle-look97.json'))['sets']['fresh']['arms']['REC']
    if J['scale'] < 1 or [S[s]['true'] for s in ('old', 'mid', 'fresh')] != [211, 158, 276] or S['fresh']['rooms']['NARROW'] != old['groups']: raise SystemExit('NOT VALID, no score shown')
c2 = lambda n: n * (n - 1) / 2; tidy = lambda p: np.unique(p, return_inverse=True)[1]
def table(y, p): p = tidy(p); m = np.zeros((y.max() + 1, p.max() + 1)); np.add.at(m, (y, p), 1); return c2(m).sum(1), np.triu(m @ m.T, 1), c2(np.bincount(y))
def score(t, w): r = w @ t[0]; return np.array([r, r + w @ t[1] @ w, w @ t[2]])
f = lambda c: 2 * c[0] / max(c[1] + c[2], 1e-9); ones = lambda y: np.ones(y.max() + 1); F = lambda y, p: f(score(table(y, p), ones(y)))
def b3(y, p): p = tidy(p); m = np.zeros((y.max() + 1, p.max() + 1)); np.add.at(m, (y, p), 1); a, b = (m ** 2 / m.sum(0)).sum() / len(y), (m ** 2 / m.sum(1, keepdims=True)).sum() / len(y); return 2 * a * b / (a + b)
def compare(y, a, b, n=5000): A, B = table(y, a), table(y, b); g = np.random.default_rng(98); v = [f(score(A, w)) - f(score(B, w)) for w in (np.bincount(g.integers(0, y.max() + 1, y.max() + 1), minlength=y.max() + 1).astype(float) for _ in range(n))]; return f(score(A, ones(y))) - f(score(B, ones(y))), *np.quantile(v, [.0125, .9875])
def put(s, where, arm, rung):
    """groups of all articles after `rung` splits in every room"""
    n = len(S[s].get('y') or S[s]['story']); base = np.zeros(n, int) if where == 'TOP' else np.array(S[s]['rooms'][where]); out = base * 10000
    for r in S[s]['res']:
        if r['where'] == where and r['arm'] == arm: out[np.flatnonzero(base == r['room'])] += np.array(r['ladder'][min(rung, len(r['ladder']) - 1)])
    return tidy(out)
def line(name, y, p): c = score(table(y, p), ones(y)); k = y != np.bincount(y).argmax(); print('  %-34s groups %4d | P %.3f R %.3f F1 %.3f | B3 %.3f | without the largest story %.3f' % (name, tidy(p).max() + 1, c[0] / max(c[1], 1), c[0] / c[2], f(c), b3(y, p), F(tidy(y[k]), p[k])))
fr = S['fresh']; wide = np.array(fr['rooms']['WIDE']); new = put('fresh', 'WIDE', 'NEW', 1); R = {(r['arm'], r['room']): r for r in fr['res'] if r['where'] == 'WIDE'}; g = np.random.default_rng(5)
print(f'STORIES, fresh news, {len(y)} articles, {y.max() + 1} stories. After the FIRST split'); line('events only', y, np.array(fr['events'])); line('TREE normal, no time', y, np.array(fr['tree'])); line('rooms of look97, second round', y, np.array(fr['rooms']['NARROW'])); line('UNSPLIT wide rooms', y, wide)
for a in ('NEW', 'OLD', 'SWAP', 'NAMES', 'EQUAL', 'JOINS', 'UNTESTED'): line(a + ' split in %d rooms of %d' % (sum(len(r['ladder']) > 1 for (b, _), r in R.items() if b == a), sum(b == a for b, _ in R)), y, put('fresh', 'WIDE', a, 1))
line('NEW in the narrow rooms', y, put('fresh', 'NARROW', 'NEW', 1)); v = []
for _ in range(50):
    q = new.copy()
    for a in np.unique(wide): i = np.flatnonzero(wide == a); q[i] = g.permutation(q[i])
    v.append(F(y, q))
print('  same splits, members drawn by lot: F1 %.3f (%.3f to %.3f)' % (np.mean(v), *np.quantile(v, [.025, .975])))
print('QUESTIONS (97.5% intervals)')
for n, a, b in (('Z1 NEW - OLD weights', new, put('fresh', 'WIDE', 'OLD', 1)), ('Z2 NEW - UNSPLIT', new, wide)): d = compare(y, a, b); print('  %-36s %+.3f (%+.3f to %+.3f) %s' % (n, *d, 'PASSED' if d[1] > 0 else 'not passed'))
for n, b in [(f'NEW - {a}', put('fresh', 'WIDE', a, 1)) for a in ('SWAP', 'NAMES', 'EQUAL', 'JOINS', 'UNTESTED')] + [('NEW - normal tree', np.array(fr['tree'])), ('NEW - second round', np.array(fr['rooms']['NARROW']))]: print('  %-36s %+.3f (%+.3f to %+.3f) described' % (n, *compare(y, new, b)))
print('WHERE IS IT LOST? best stopping place in every room, seen with labels')
for a in ('NEW', 'OLD'):
    q = wide * 10000
    for (b, k), r in R.items():
        if b != a: continue
        i = np.flatnonzero(wide == k); n = len(i); node = {u: [u] for u in range(n)}; z = np.arange(n); yy = tidy(y[i]); val = lambda z: (lambda c: c[0] - .375 * (c[1] + c[2]))(score(table(yy, z), ones(yy))); best = (val(z), z.copy())
        for m, (u, w) in enumerate(r['tree']): node[n + m] = node[u] + node[w]; z[node[n + m]] = n + m; v = val(z); best = (v, z.copy()) if v > best[0] else best
        best = (0, 0, tidy(best[1]))
        q[i] += np.array(best[2])
    line(f'{a}: right place in its own trees', y, q); own = put('fresh', 'WIDE', a, 1); assert F(y, q) >= F(y, own) - .03, 'reader wrong'
q = wide * 10000
for k in np.unique(wide): i = np.flatnonzero(wide == k); q[i] += tidy(y[i]) if len(i) >= 4 else 0
line('perfect splits (limit of the rooms)', y, q)
print('LADDER, rung by rung: F1 for stories (fresh) and events (all sets)')
for w in ('WIDE', 'TOP'):
    for s in ('old', 'mid', 'fresh'):
        e = np.array(S[s]['y']); m = max(len(r['ladder']) for r in S[s]['res'] if r['where'] == w and r['arm'] == 'NEW'); print('  %-5s %-6s' % (w, s), ' | '.join('rung %d: %d groups, events %.3f%s' % (k, (z := put(s, w, 'NEW', k)).max() + 1, F(e, z), ', stories %.3f' % F(y, z) if s == 'fresh' else '') for k in range(m)))
if 'hlgd' in S:
    h = np.array(S['hlgd']['story'])
    for a in ('NEW', 'OLD'): m = max(len(r['ladder']) for r in S['hlgd']['res'] if r['arm'] == a); print('  public headlines, all in one room,', a, '|', ' | '.join('rung %d: %d groups, stories %.3f' % (k, (z := put('hlgd', 'TOP', a, k)).max() + 1, F(h, z)) for k in range(m)))
print('MADE-UP ROOMS: story F1 after the first split, by how clear a story is (chance that an article has a word of its story)')
M = J['made_up']
for z in ([1, 1], [1, 3]):
    for a in ('NEW', 'OLD'): print('  %d-%d articles per event, %s:' % (*z, a), ' | '.join('%.2f: %.2f (split %.0f%%)' % (c, np.mean([m[3] for m in M if m[:3] == [c, z, a]]), 100 * np.mean([m[4] > 0 for m in M if m[:3] == [c, z, a]])) for c in (.7, .5, .35, .2)))
