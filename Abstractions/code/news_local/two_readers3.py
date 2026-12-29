"""Clean set 3: how well do two blind AI readers agree, and how do the systems score against each?   two_readers3.py"""
import collections, json, numpy as np
c2 = lambda n: n * (n - 1) // 2; R = json.load(open('results/news-clean3/pool.json', encoding='utf-8')); a, b = ([r['event'] for r in json.load(open(f'results/news-clean3/{f}.json'))] for f in ('labels', 'labels-second')); assert [r['url'] for r in json.load(open('results/news-clean3/labels-second.json'))] == [r['url'] for r in R]
def f(p, y): p, y = np.asarray(p), np.asarray(y); r = sum(c2(v) for v in collections.Counter(zip(p.tolist(), y.tolist())).values()); m, n = (sum(c2(v) for v in collections.Counter(x.tolist()).values()) for x in (p, y)); return r / m, r / n, 2 * r / (m + n), r
a, b = np.array(a), np.array(b); print('first reader', c2(1) + sum(c2(v) for v in collections.Counter(a.tolist()).values()), 'pairs; second', sum(c2(v) for v in collections.Counter(b.tolist()).values()), '| both', f(a, b)[3], '| agreement, F1 over pairs %.3f' % f(a, b)[2]); m = a != collections.Counter(a.tolist()).most_common(1)[0][0]; print('without the match (first reader) %.3f' % f(a[m], b[m])[2])
U = json.load(open('results/news-clean3/order.json')); at = {r['url']: i for i, r in enumerate(R)}; k = np.array([at[u] for u in U]); G = json.load(open('results/ex30/kaggle-ex30.json'))['groups']; J = json.load(open('results/look104/look104.json'))['sets']['clean3']['arms']; S = {n: G[n] for n in ('LIVE', 'RECIPE', 'EQUAL')} | {'EQUAL + MODEL (look104)': J['EQUAL + MODEL']['groups']}; q = m[k]
for n, g in S.items(): g = np.array(g); print('  %-24s against the first %.3f, the second %.3f | without the match %.3f, %.3f' % (n, f(g, a[k])[2], f(g, b[k])[2], f(g[q], a[k][q])[2], f(g[q], b[k][q])[2]))
t = lambda i: ' '.join(R[i]['title'].split())[:70]; print('largest differences:'); D = collections.Counter()
for x, y in ((a, b), (b, a)):
    for e, n in collections.Counter(x.tolist()).items():
        if n > 1:
            i = np.flatnonzero(x == e); c = collections.Counter(y[i].tolist())
            if len(c) > 1: D['joined by the ' + ('first' if x is a else 'second') + ' only: ' + ' || '.join(t(i[y[i] == z][0]) for z, _ in c.most_common(3))] = c2(n) - sum(c2(v) for v in c.values())
for s, v in D.most_common(16): print('  ', v, s)
