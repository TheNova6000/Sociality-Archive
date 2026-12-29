"""look82, step 1, on the laptop: our three labelled sets as numbers (555 by the written rule, 379, first fresh 563). Card C46.   pairs_prepare.py
For every pair: letters of headline and excerpt (the recipe of EX27). For pairs alike at all (.08 or more in letters or words): the clues of clues.py. No words or links leave the laptop. Writes code/news_pairs/ours_numbers.py."""
import json, sqlite3, sys
from datetime import datetime
import numpy as np
import news_prepare as N, clean, events
sys.path.insert(0, str(N.CODE / 'news_pairs')); import clues
A = N.CODE.parent; SETS = {'old': (A / 'results/news-labels/old-555-rule.json', 'event'), 'mid': (N.MAIN / 'pipeline/labels/events-2026-12-22.json', 'event'), 'fresh': (A / 'results/news-fresh/labels2.json', 'strict')}
if __name__ == '__main__':
    db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row; every = [r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles')]) if not r['reason']]; db.close(); by = {r['url']: r for r in every}; back = [r['title'] for r in every]; v = events.make_vectorizer('letters').fit(back); out = {}
    for s, (f, k) in SETS.items():
        L = sorted((r for r in json.loads(f.read_text('utf-8')) if r['url'] in by), key=lambda r: by[r['url']]['published']); rows = [by[r['url']] for r in L]; n = len(rows); h = np.array([datetime.fromisoformat(r['published']).timestamp() / 3600 for r in rows]); X = v.transform([f"{r['title']} {r['excerpt']}" for r in rows]); E = (X @ X.T).toarray(); i, j = np.triu_indices(n, 1); T = [r['title'] for r in rows]; F = clues.pairs(T, h / 24, i, j, back); near = (np.maximum(F[:, 0], F[:, 1]) >= .08) | (E[i, j] >= .08); y = np.unique([r[k] for r in L], return_inverse=True)[1]; same = y[i] == y[j]
        out |= {f'{s}_E': np.rint(E[i, j] * 1000).astype(np.uint16), f'{s}_near': np.flatnonzero(near).astype(np.int32), f'{s}_F': np.rint(np.minimum(F[near], 60) * 1000).astype(np.uint16), f'{s}_h': np.round(h - h.min(), 2).astype(np.float32), f'{s}_y': y.astype(np.int16)}; print(s, n, 'articles', y.max() + 1, 'events', int(same.sum()), 'true pairs, of these alike', int((same & near).sum()), '| pairs alike', int(near.sum()))
    t = N.pack(**out); (N.CODE / 'news_pairs' / 'ours_numbers.py').write_text(f"DATA = r'''{t}'''\n", encoding='ascii'); print('size', len(t) // 1024, 'KB')
