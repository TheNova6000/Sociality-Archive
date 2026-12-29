"""LOOP-NEWS step 3 on real articles: same groups as the full table on the 555 and the 379? How long are the chains in the whole archive? No labels are read.   archive_check.py
Clue: letters of headline and excerpt (all articles have it)."""
import json, sqlite3, sys, time
from datetime import datetime
from pathlib import Path
import numpy as np
import news_prepare as N, clean, events
sys.path.insert(0, str(N.CODE / 'news')); import whole_archive as W
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
t0 = time.time(); db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row
R = sorted((r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles')]) if not r['reason'] and r['published'] and r['published'] >= '2026-12-19'), key=lambda r: r['published']); v = events.make_vectorizer('letters').fit([r['title'] for r in R]); X = v.transform([f"{r['title']} {r['excerpt'] or ''}" for r in R]).astype(np.float32).tocsr(); h = np.array([datetime.fromisoformat(r['published']).timestamp() / 3600 for r in R]); at = {r['url']: i for i, r in enumerate(R)}; print(len(R), 'articles, numbers made at %.0f s' % (time.time() - t0), flush=True)
same = lambda a, b: len(set(zip(a, b))) == len(set(a)) == len(set(b))
for f in N.SETS.values():
    i = np.array([at[r['url']] for r in json.loads((N.MAIN / 'pipeline/labels' / f).read_text('utf-8')) if r['url'] in at]); c = [(X[i], np.ones(len(i), bool))]
    for cut in (.24, .30, .38): S = W.scores(c, h[i], np.arange(len(i)), np.arange(len(i)), 48.); np.fill_diagonal(S, 1); S = (S + S.T) / 2; assert same(fcluster(linkage(squareform(np.clip(1 - S, 0, 1), checks=False), 'average'), 1 - cut + 1e-9, 'distance'), W.group(c, h[i], cut)), (f, cut)
print('labelled sets: same groups as with the full table at three cuts', flush=True)
for cut in (.38, .30, .24):
    t = time.time(); c, n = W.chains([(X, np.ones(len(R), bool))], h, cut, 48.); z = np.sort(np.bincount(c))[::-1]; print(f'cut {cut}: {n} pairs, chains {len(z)}, longest {z[:5].tolist()}, memory for the longest {z[0] ** 2 * 8 / 1e6:.0f} MB, {time.time() - t:.0f} s', flush=True)
    if time.time() - t0 > 150: break
