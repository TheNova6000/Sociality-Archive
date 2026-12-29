"""EX26, step 1, on the laptop: labelled news as numbers. Card C45.   news_prepare.py
Reads the main project READ-ONLY and uses its own functions for the four clues (headline letters, title words, text words, names). Nothing with words leaves the laptop: only cosines between articles, hours since the first article, and events renumbered 0, 1, 2...
Word rarity comes from the articles known when the main project ran its final test (first seen up to 2026-12-23 03:15 UTC), for both sets. Writes news_numbers.py (both sets, cosines) and news_points.py (the 379 test articles as 50 columns, for the unchanged system)."""
import base64, io, json, lzma, sqlite3, sys
from datetime import datetime
from pathlib import Path
import numpy as np
MAIN = Path(__file__).resolve().parents[3]; CODE = Path(__file__).resolve().parents[1]; UNTIL = '2026-12-23T03:15'
sys.path[:0] = [str(MAIN / 'pipeline' / f) for f in ('process', 'collect', 'validate')]
import clean, compare_miranda, events, network, textdata
from scores import pairwise
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction import DictVectorizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfTransformer
from sklearn.preprocessing import normalize
SETS = {'old': 'events-2026-12-20.json', 'new': 'events-2026-12-22.json'}
def pack(**a): b = io.BytesIO(); np.savez(b, **a); return base64.b85encode(lzma.compress(b.getvalue(), preset=9)).decode()
if __name__ == '__main__':
    db = sqlite3.connect(f"file:{(MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row
    every = [r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles WHERE first_seen < ?', (UNTIL,))]) if not r['reason']]; db.close(); by = {r['url']: r for r in every}
    F = textdata.load(by); urls = list(F); at = {u: i for i, u in enumerate(urls)}; background = [r['title'] for r in every]; T = {}
    for part in ('words', 'names'):
        have = [i for i, u in enumerate(urls) if F[u][part]]; c = DictVectorizer(dtype=np.float32).fit_transform({w: n for w, n in F[urls[i]][part].items() if w not in ENGLISH_STOP_WORDS} for i in have); T[part] = TfidfTransformer(sublinear_tf=True).fit_transform(c), {i: j for j, i in enumerate(have)}
    letters, words = (events.make_vectorizer(k).fit(background) for k in ('letters', 'words')); out = {}
    for name, f in SETS.items():
        key = {r['url']: r['event'] for r in json.loads((MAIN / 'pipeline/labels' / f).read_text('utf-8'))}; rows = sorted((by[u] for u in key if u in by), key=lambda r: r['published']); n = len(rows); print(name, len(key), 'labelled,', n, 'found')
        def text(part):
            M, pos = T[part]; w = [pos.get(at.get(r['url'], -1), -1) for r in rows]; ok = np.array([j >= 0 for j in w]); t = np.full((n, n), np.nan, np.float32); Z = M[[j for j in w if j >= 0]]; t[np.ix_(ok, ok)] = (Z @ Z.T).toarray(); return t
        A = letters.transform([f"{r['title']} {r['excerpt']}" for r in rows]); B = words.transform([r['title'] for r in rows]); C = dict(headline=(A @ A.T).toarray(), title=(B @ B.T).toarray(), text=text('words'), names=text('names')); times = [r['published'] for r in rows]; h = np.array([datetime.fromisoformat(t).timestamp() / 3600 for t in times]); y = np.unique([key[r['url']] for r in rows], return_inverse=True)[1]
        old = events.group_online(C['headline'].astype(np.float32), times, .38); new = network.linked(network.pair_scores([C[c].astype(float) for c in C], h, 'exp', 48), .30); side = network.linked(network.pair_scores([C[c].astype(float) for c in ('headline', 'text')], h, 'exp', 48), .24)
        if name == 'old': loose = np.unique([str(s) for s in compare_miranda.stories(C['headline'].astype(np.float32), times, y.tolist())], return_inverse=True)[1]; assert all(len(set(loose[y == e])) == 1 for e in set(y.tolist())); print('  stories', len(set(loose)))      # no event is cut in two (review, finding 5)
        print('  events', len(set(y)), 'hours', round(h.max() - h.min(), 1), *(f'| {m} P %.3f R %.3f F1 %.3f' % pairwise(y, g) for m, g in (('live', old), ('012', new), ('side', side)))); i, j = np.triu_indices(n, 1)
        for c in C: v = C[c][i, j]; out[f'{name}_{c}'] = np.where(np.isnan(v), 65535, np.rint(np.clip(np.nan_to_num(v), 0, 1) * 1000)).astype(np.uint16)
        out |= {f'{name}_hours': np.round(h - h.min(), 2).astype(np.float32), f'{name}_y': y.astype(np.int16), f'{name}_live': np.asarray(old, np.int16)}
        if name == 'old': out['old_loose'] = np.asarray(loose, np.int16)
        else: X = normalize(TruncatedSVD(50, random_state=0).fit(letters.transform(background)).transform(A)); (CODE / 'news_same' / 'news_points.py').write_text(f"DATA = r'''{pack(X=X.astype(np.float32), y=y.astype(np.int16))}'''\n", encoding='ascii')
    s = pack(**out); (CODE / 'news' / 'news_numbers.py').write_text(f"DATA = r'''{s}'''\n", encoding='ascii'); print('size', len(s) // 1024, 'KB')
