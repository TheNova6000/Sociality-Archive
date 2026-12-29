"""EX26, checks before sending: known scores from the packed file; no event cut in two; equal groupings once; made-up news with tiny groups runs end to end. No score of our system on the 379.   check26.py"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'news'))
import numpy as np, news
D = news.unpack(); want = {('old', 'live'): .573, ('old', '012'): .658, ('old', 'side'): .718, ('new', 'live'): .518, ('new', '012'): .612, ('new', 'side'): .671}
def recipe(d, r, c): return news.fcluster(news.linkage(news.squareform(np.clip(1 - news.score(d, r, 48), 0, 1), checks=False), 'average'), 1 - c + 1e-9, 'distance')
for s, d in D.items():
    for m, p in (('live', d['live']), ('012', recipe(d, 'all', .30)), ('side', recipe(d, 'text', .24))): v = news.f1(d['y'], p)[2]; assert abs(v - want[s, m]) < .0006, (s, m, v)
o = D['old']; assert all(len(set(o['loose'][o['y'] == e])) == 1 for e in set(o['y'])); print('known scores hold after rounding; no event is cut in two')
g = np.random.default_rng(0); n = 90; y = np.sort(g.integers(0, 60, n)); T = np.clip((y[:, None] == y[None]) * .45 + g.uniform(0, .2, (4, n, n)), 0, 1); T = (T + T.transpose(0, 2, 1)) / 2; T[2:, :9] = np.nan; T[2:, :, :9] = np.nan
for t in T: np.fill_diagonal(t, 1)
d = dict(T=T, h=np.sort(g.uniform(0, 36, n)), y=y, live=y, loose=y); r = news.one((d, 1)); P = news.propose(d); Q = news.once(P); assert len({tuple(news.np.unique(p, return_inverse=True)[1]) for p in Q.values()}) <= len(Q) < len(P) and set(r['f1'].round(9)) == set(r['aim'].round(9)); z = {a: p for a, p in P.items()}; first = P[next(iter(P))]; z['again'] = first.max() - first; assert len(news.once(z)) == len(Q); m = news.judge([r, r], 20, 0); print('made-up news:', len(P), 'groupings', len(Q), 'different, best F1 %.2f, judge %.2f' % (r['f1'].max(), r['aim'][int(m.predict(r['F']).argmax())])); assert np.isfinite(r['F']).all()
