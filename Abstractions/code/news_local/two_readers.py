"""How far do two readers agree on the fresh 563, and how do the methods score against either? Card C45, section 8.   two_readers.py <groups of the second reader: one line per event, article numbers>
Pairwise F1 is the same whichever reader is called the truth. Both readers are AI. Describes; decides nothing about a method."""
import json, sys, numpy as np
R = json.load(open('results/news-fresh/pool.json', encoding='utf8')); n = len(R); one = np.array([r['strict'] for r in sorted(json.load(open('results/news-fresh/labels2.json')), key=lambda r: r['n'])]); G = [list(map(int, l.split())) for l in open(sys.argv[1]) if l.strip()]; flat = [a for g in G for a in g]; assert len(flat) == len(set(flat)) and 0 <= min(flat) and max(flat) < n, 'an article stands in two groups'
two = n + np.arange(n)
for k, g in enumerate(G): two[g] = k
J = json.load(open('results/ex27/kaggle-ex27.json')); o = sorted(range(n), key=lambda i: R[i]['published']); M = {}
for k, v in J['groups'].items(): a = np.empty(n, int); a[o] = v; M[k] = a
s = np.empty(n, int); s[o] = J['labels']['strict']; i, j = np.triu_indices(n, 1); assert ((s[i] == s[j]) == (one[i] == one[j])).all(), 'order of the articles differs'
f = lambda a, b: (lambda x, y: (float((x & y).sum() / y.sum()), float((x & y).sum() / x.sum()), float(2 * (x & y).sum() / (x.sum() + y.sum()))))(a[i] == a[j], b[i] == b[j]); g = np.random.default_rng(0); print('true pairs: first reader', int((one[i] == one[j]).sum()), 'second reader', int((two[i] == two[j]).sum()))
A, B = one[i] == one[j], two[i] == two[j]; ev = np.unique(one, return_inverse=True)[1]; boot = []
for _ in range(2000): w = np.bincount(g.integers(0, ev.max() + 1, ev.max() + 1), minlength=ev.max() + 1).astype(float); u = np.where(ev[i] == ev[j], w[ev[i]], w[ev[i]] * w[ev[j]]); boot.append(2 * u[A & B].sum() / (u[A].sum() + u[B].sum()))
print('the two readers agree: F1 %.3f (%.2f to %.2f)' % (f(one, two)[2], *np.quantile(boot, [.025, .975])))
for k in ('LIVE', '012', 'FROZEN', 'TEXT'): a, b = f(one, M[k]), f(two, M[k]); print('  %-7s against the first reader P %.3f R %.3f F1 %.3f | against the second P %.3f R %.3f F1 %.3f' % (k, *a, *b))
p = M['TEXT']; bad = (p[i] == p[j]) & ~A; print('wrong joins of TEXT by the first reader', int(bad.sum()), 'of these right for the second', int((bad & B).sum())); print('only first reader', int((A & ~B).sum()), 'only second reader', int((B & ~A).sum()))
