"""EX27, step 1, on the laptop: the fresh 563 articles as numbers. No method but the live app's own grouping is run, nothing is scored.   ex27_prepare.py
Clues as in news_prepare.py; article text from the main project's features.db and from results/news-text/text.db (read on the cloud server). Word rarity from every article collected so far, as the live app does. Writes code/news_fresh/fresh_numbers.py: similarities, hours, event numbers; no words or links."""
import json, sqlite3
from datetime import datetime
import numpy as np
import news_prepare as N, clean, events, textdata
from sklearn.feature_extraction import DictVectorizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfTransformer
if __name__ == '__main__':
    A = N.CODE.parent; db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row
    every = [r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles')]) if not r['reason']]; db.close(); by = {r['url']: r for r in every}; L = json.loads((A / 'results/news-fresh/labels2.json').read_text('utf-8')); old = {r['url']: r['event'] for r in json.loads((A / 'results/news-fresh/labels.json').read_text('utf-8'))}; L = sorted(L, key=lambda r: by[r['url']]['published']); rows = [by[r['url']] for r in L]; n = len(rows); assert n == 563
    F = {**textdata.load(by), **textdata.load(by, A / 'results/news-text/text.db')}; urls = list(F); at = {u: i for i, u in enumerate(urls)}
    def text(part):
        have = [i for i, u in enumerate(urls) if F[u][part]]; M = TfidfTransformer(sublinear_tf=True).fit_transform(DictVectorizer(dtype=np.float32).fit_transform({w: c for w, c in F[urls[i]][part].items() if w not in ENGLISH_STOP_WORDS} for i in have)); pos = {i: j for j, i in enumerate(have)}; w = [pos.get(at.get(r['url'], -1), -1) for r in rows]; ok = np.array([j >= 0 for j in w]); t = np.full((n, n), np.nan, np.float32); Z = M[[j for j in w if j >= 0]]; t[np.ix_(ok, ok)] = (Z @ Z.T).toarray(); return t
    title = [r['title'] for r in every]; a = events.make_vectorizer('letters').fit(title).transform([f"{r['title']} {r['excerpt']}" for r in rows]); b = events.make_vectorizer('words').fit(title).transform([r['title'] for r in rows]); C = dict(headline=(a @ a.T).toarray(), title=(b @ b.T).toarray(), text=text('words'), names=text('names')); times = [r['published'] for r in rows]; h = np.array([datetime.fromisoformat(t).timestamp() / 3600 for t in times]); live = events.group_online(C['headline'].astype(np.float32), times, .38); i, j = np.triu_indices(n, 1)
    out = {c: np.where(np.isnan(t[i, j]), 65535, np.rint(np.clip(np.nan_to_num(t[i, j]), 0, 1) * 10000)).astype(np.uint16) for c, t in C.items()}; ids = lambda v: np.unique(v, return_inverse=True)[1].astype(np.int16)
    s = N.pack(**out, h=np.round(h - h.min(), 3).astype(np.float64), live=ids(live), strict=ids([r['strict'] for r in L]), wide=ids([r['wide'] for r in L]), first=ids([old[r['url']] for r in L])); (N.CODE / 'news_fresh' / 'fresh_numbers.py').write_text(f"DATA = r'''{s}'''\n", encoding='ascii'); print(n, 'articles, with text', int((~np.isnan(np.diag(C['text']))).sum()), 'size', len(s) // 1024, 'KB')
