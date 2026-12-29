"""Reads look97 by the plan of card C58.   recount97.py [folder with kaggle-look97.json, words.json, stories.json]"""
import json, sys, numpy as np
from pathlib import Path
D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('results/look97'); J = json.load(open(D / 'kaggle-look97.json')); S = J['sets']; lab = D / 'stories.json'; lab = lab if lab.exists() else Path('results/news-fresh/stories.json'); by = {r['url']: r['story'] for r in json.load(open(lab))}; y = np.unique([by[u] for u in json.load(open(D / 'words.json'))['fresh']['urls']], return_inverse=True)[1]
if len(sys.argv) < 2 and (J['scale'] < 1 or [S[s]['true'] for s in ('old', 'mid', 'fresh')] != [211, 158, 276] or len(y) != 563): raise SystemExit('NOT VALID, no score shown')
c2 = lambda n: n * (n - 1) / 2
def table(y, p): p = np.unique(p, return_inverse=True)[1]; m = np.zeros((y.max() + 1, p.max() + 1)); np.add.at(m, (y, p), 1); return c2(m).sum(1), np.triu(m @ m.T, 1), c2(np.bincount(y))
def score(t, w): r = w @ t[0]; return np.array([r, r + w @ t[1] @ w, w @ t[2]])
f = lambda c: 2 * c[0] / max(c[1] + c[2], 1e-9); g = np.random.default_rng(97)
def compare(sets, n=5000):
    """sets: list of (labels, groups A, groups B); true groups drawn again inside each set"""
    T = [(table(y, a), table(y, b), y.max() + 1) for y, a, b in sets]; d = lambda W: f(sum(score(t[0], w) for t, w in zip(T, W))) - f(sum(score(t[1], w) for t, w in zip(T, W))); v = [d([np.bincount(g.integers(0, t[2], t[2]), minlength=t[2]).astype(float) for t in T]) for _ in range(n)]; return d([np.ones(t[2]) for t in T]), *np.quantile(v, [.0125, .9875])
def b3(y, p): m = np.zeros((y.max() + 1, p.max() + 1)); np.add.at(m, (y, p), 1); a, b = (m ** 2 / m.sum(0)).sum() / len(y), (m ** 2 / m.sum(1, keepdims=True)).sum() / len(y); return 2 * a * b / (a + b)
def show(y, arms, title):
    print(title)
    for a, r in arms.items():
        p = np.array(r['groups']); c = score(table(y, p), np.ones(y.max() + 1)); best = max((f(score(table(y, np.array(q)), np.ones(y.max() + 1))), x) for q, x in zip(r['all'], J['coarse'])) if 'all' in r else (0, 0); print('  %-7s cut %-6s groups %4d | P %.3f R %.3f F1 %.3f | item by item (B3) %.3f | best seen with labels %.3f at %.2f' % (a, r.get('cut'), p.max() + 1, c[0] / max(c[1], 1), c[0] / c[2], f(c), b3(y, p), *best), '| rounds', [(q['cut'], q['things']) for q in r['rounds']] if 'rounds' in r else '-')
A = S['fresh']['arms']; show(y, A, f'STORIES, fresh news: {len(y)} articles, {y.max() + 1} stories'); G = {a: np.array(r['groups']) for a, r in A.items()}
for name, a, b in (('W1 recursion - events only', 'REC', 'EVENTS'), ('W2 recursion - normal tree', 'REC', 'PLAIN'), ('   recursion - bag (described)', 'REC', 'BAG'), ('   recursion - no correction (described)', 'REC', 'RAW')): d, lo, hi = compare([(y, G[a], G[b])]); print('%-42s %+.3f (%+.3f to %+.3f)' % (name, d, lo, hi), ('PASSED' if lo > 0 else 'not passed') if name[0] == 'W' else '')
q = [(np.array(S[s]['y']), np.array(S[s]['two']), np.array(S[s]['one'])) for s in ('old', 'mid', 'fresh')]; d, lo, hi = compare(q); F = [[f(score(table(y, p), np.ones(y.max() + 1))) for p in (a, b)] for y, a, b in q]; n = sum(a > b for a, b in F); tot = [f(sum(score(table(y, x[i]), np.ones(y.max() + 1)) for y, *x in q)) for i in (0, 1)]; print('E  events, two rounds %.3f, one round %.3f: %+.3f (%+.3f to %+.3f), better on %d of 3' % (*tot, d, lo, hi, n), 'PASSED' if lo > 0 and n > 1 else 'not passed', '|', ' '.join('%.3f/%.3f' % tuple(x) for x in F), '| settings', [S[s]['two_cut'] for s in ('old', 'mid', 'fresh')])
if 'hlgd' in S: show(np.array(S['hlgd']['story']), S['hlgd']['arms'], 'STORIES, public headlines (described)')
for s in ('old', 'mid'): print(s, 'rounds of the climb', [(q['cut'], q['things']) for q in S[s]['arms']['REC']['rounds']])
