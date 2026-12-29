"""The groups of a method of EX27 that mix events: list them, to judge by reading whether the events are one story. Card C45, section 9.   wrong_joins.py <FROZEN|TEXT>"""
import json, sys, collections, numpy as np
R = json.load(open('results/news-fresh/pool.json', encoding='utf8')); n = len(R); o = sorted(range(n), key=lambda i: R[i]['published']); J = json.load(open('results/ex27/kaggle-ex27.json')); g, y = np.empty(n, int), np.empty(n, int); g[o] = J['groups'][sys.argv[1]]; y[o] = J['labels']['strict']; k = 0; tot = 0
for c in np.unique(g):
    m = np.flatnonzero(g == c); e = collections.defaultdict(list)
    for a in m: e[y[a]].append(int(a))
    if len(e) < 2: continue
    bad = (len(m) * (len(m) - 1) - sum(len(v) * (len(v) - 1) for v in e.values())) // 2; k += 1; tot += bad; print(f'G{k} wrong pairs {bad}')
    for v in e.values(): print('  *', ' / '.join(f"{a} {R[a]['title'][:95]}" for a in v[:2]), f'(+{len(v) - 2})' if len(v) > 2 else '')
print('groups that mix', k, 'wrong pairs', tot)
