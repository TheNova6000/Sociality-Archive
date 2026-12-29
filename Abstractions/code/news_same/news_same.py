"""EX26, the UNCHANGED system on the 379 news articles.   news_same.py <0> <scale> <processors>   (Kaggle)   Card C45.
Articles as 50 columns (letters of headline and excerpt, reduced by SVD). Judge DW of EX21 and EX24, practice on the 15 made-up kinds, four draws; no ladder (EX25: not on tables without a new test). It can make at most about 75 groups. Writes ex26s.json."""
import base64, io, json, lzma, sys, time, numpy as np, ex11, ex21, ex21m, panel, news_points
from sklearn.ensemble import ExtraTreesRegressor
KINDS = (*ex21.ex18.SHAPES, *ex21.ex18.TAB)      # as in EX24: without lone, thin, swarm and drops (review, finding 1)
if __name__ == '__main__':
    scale = float(sys.argv[2]); t0 = time.time(); trees, draws = (100, 4) if scale >= 1 else (5, 2); Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(news_points.DATA)))); X, y = Z['X'].astype(float), Z['y'].astype(int); given = panel.load; panel.load = lambda name, seed: (X, y) if name == 'news' else given(name, seed); ex11.told = lambda X, y: {}      # no classifier told the labels: most events have one article
    R = ex21m.one(('R', 'news', 0, None, None))
    if 'error' in R[0]: raise SystemExit(R[0]['error'])
    x = R[-1]; r = ex21.row('R', 'news', 0, x['k'], x['names'], x['ar'], x['F'], x['rep'], x['number']); print(len(r['names']), 'groupings, most groups', max(len(set(v)) for v in x['answers'].values()), f'at {time.time() - t0:.0f} s', flush=True)
    P, _, _ = ex21.load(); P = {q: v for q, v in P.items() if q[1] in KINDS}; assert len(P) == 2250, len(P); print('practice sets', len(P), flush=True); L = [v.get('W2', v['W0']) for q, v in P.items() if scale >= 1 or q[2] < 3]; pick = []
    for d in range(draws):
        g = np.random.default_rng([24, d]); U = [np.sort(g.permutation(len(a['ar']))[:ex21.MOST]) for a in L]; m = ExtraTreesRegressor(trees, min_samples_leaf=5, max_features=.4, n_jobs=-1, random_state=d).fit(np.concatenate([a['num'][u] for a, u in zip(L, U)]), np.concatenate([a['ar'][u] for a, u in zip(L, U)]), sample_weight=np.concatenate([np.full(len(u), 1 / len(u)) for u in U])); pick.append(r['names'][int(m.predict(r['num']).argmax())]); print(pick[-1], f'at {time.time() - t0:.0f} s', flush=True)
    json.dump(dict(scale=scale, practice=len(L), chosen=pick, truth=y.tolist(), groups=[np.asarray(x['answers'][p]).tolist() for p in pick], all={p: np.asarray(v).tolist() for p, v in x['answers'].items()}), open('ex26s.json', 'w')); print('done', f'{time.time() - t0:.0f} s')
