"""EX27, after the verdict: does the gain hang on a few big events, and what kinds of errors are left? Describes only.   after27.py"""
import collections, json, numpy as np
J = json.load(open('results/ex27/kaggle-ex27.json')); y = np.array(J['labels']['strict']); G = {k: np.array(v) for k, v in J['groups'].items()}; R = sorted(json.load(open('results/news-fresh/pool.json', encoding='utf8')), key=lambda r: r['published']); i, j = np.triu_indices(len(y), 1)
def f(p, w): a, b = (y[i] == y[j]) & w, (p[i] == p[j]) & w; r = (a & b).sum(); return round(float(r / b.sum()), 3), round(float(r / a.sum()), 3), round(float(2 * r / (a.sum() + b.sum())), 3)
big = [e for e, _ in collections.Counter(y.tolist()).most_common(5)]; print('largest events', [int((y == e).sum()) for e in big])
for n in (0, 1, 3, 5): w = ~np.isin(y[i], big[:n]) & ~np.isin(y[j], big[:n]); print(f'without the {n} largest: LIVE {f(G["LIVE"], w)} FROZEN {f(G["FROZEN"], w)} TEXT {f(G["TEXT"], w)}')
p = G['TEXT']; bad = collections.Counter(); size = {}
for g in set(p.tolist()):
    m = np.flatnonzero(p == g); e = collections.Counter(y[m].tolist())
    if len(e) > 1: bad[g] = sum(1 for a in range(len(m)) for b in range(a) if y[m[a]] != y[m[b]]); size[g] = m
print('TEXT: wrong pairs', sum(bad.values()), 'in', len(bad), 'groups; the five worst hold', sum(v for _, v in bad.most_common(5)))
for g, v in bad.most_common(9): print(f'  [{v} wrong]', ' || '.join(f"{R[k]['title'][:62]} <{y[k]}>" for k in size[g][:7]))
miss = collections.Counter(int(y[a]) for a, b in zip(i, j) if y[a] == y[b] and p[a] != p[b]); print('TEXT: missed pairs', sum(miss.values()), 'in', len(miss), 'events')
for e, v in miss.most_common(9): m = np.flatnonzero(y == e); print(f'  [{v} missed]', ' || '.join(f"{R[k]['title'][:60]} <{p[k]}>" for k in m[:7]))
