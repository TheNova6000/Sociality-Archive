"""look94, step 1, on the laptop: our labelled articles as sets of word numbers, for the levels test. Abstractor/docs/PLAN-LEVELS-1.md.   levels_prepare.py
Words as in look92 (Bay's tagger); importance = rarity in the archive. The list of words stays here (results/look94/words.json), with it the articles' addresses, for reading the groups afterwards. Writes Abstractor/code/levels/levels_numbers.py."""
import collections, io, json, sqlite3, time, numpy as np
from datetime import datetime
import news_prepare as N, clean, pairs_prepare as PP, bay_tagger as B
from bay_prepare import INSIDE, LIGHT, STOP, one
def words(T, text):
    w = B.tokens(text); out = set()
    for a, t in zip(w, T.tag(w) if w else []):
        c = one(a)
        if c not in STOP and (len(c) > 1 or c.isdigit()) and (t in INSIDE or t == 'VERB' and c not in LIGHT and len(c) > 2): out.add(c)
    return out
t0 = time.time(); db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row; R = [r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles')]) if not r['reason'] and r['published']]; db.close(); at = {r['url']: i for i, r in enumerate(R)}; T = B.load(); W = [words(T, f"{r['title']} . {r['excerpt'] or ''}") for r in R]; df = collections.Counter(c for w in W for c in w); out, keep = {}, {}
for s, (f, key) in PP.SETS.items():
    q = sorted((r for r in json.loads(f.read_text('utf-8')) if r['url'] in at), key=lambda r: R[at[r['url']]]['published']); r = [at[x['url']] for x in q]; voc = sorted({c for a in r for c in W[a] if df[c] > 1}); k = {c: i for i, c in enumerate(voc)}; L = [sorted(k[c] for c in W[a] if c in k) for a in r]; h = np.array([datetime.fromisoformat(R[a]['published']).timestamp() / 3600 for a in r]); h -= np.floor(h.min() / 24) * 24; out |= {s + '_n': np.array([len(l) for l in L], np.uint8), s + '_w': np.concatenate([np.array(l, np.uint16) for l in L if l]), s + '_idf': np.array([np.log(len(R) / df[c]) for c in voc], np.float32), s + '_h': h.astype(np.float32), s + '_y': np.unique([x[key] for x in q], return_inverse=True)[1].astype(np.int16)}; keep[s] = dict(words=voc, urls=[R[a]['url'] for a in r]); print(s, len(r), 'articles', len(voc), 'words', f'{time.time() - t0:.0f} s')
(N.CODE.parent / 'results/look94').mkdir(exist_ok=True); (N.CODE.parent / 'results/look94/words.json').write_text(json.dumps(keep), encoding='utf-8'); t = N.pack(**out); (N.CODE.parent / 'Abstractor/code/levels/levels_numbers.py').write_text(f"DATA = r'''{t}'''\n", encoding='ascii'); print('size', len(t) // 1024, 'KB')
