"""look87, step 1, on the laptop: word counts of our archive as numbers. Card C52.   hbcl_prepare.py
Every word gets a number; the list of words stays here. Per article: the word numbers of headline and of excerpt, sorted (no order, no words, no links). Stop words out; words seen in one article only are counted, not named. Beside it: LETTERS, hours, events of the three labelled sets (from compared_numbers.py) and which archive rows they are.
Writes code/hbcl_clue/hbcl_numbers.py."""
import base64, collections, io, json, lzma, re, sqlite3, sys, numpy as np
import news_prepare as N, clean, pairs_prepare as PP
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as STOP
sys.path.insert(0, str(N.CODE / 'news_compare')); import compared_numbers
db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row; every = [r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles')]) if not r['reason'] and r['published']]; db.close(); at = {r['url']: i for i, r in enumerate(every)}
words = lambda t: [w for w in re.findall(r"[a-z]+|\d[\d,.]*\d|\d", (t or '').lower()) if w not in STOP and len(w) > 1]; T = [(words(r['title']), words(r['excerpt'])) for r in every]; df = collections.Counter(w for h, x in T for w in set(h) | set(x)); ids = {w: i for i, (w, c) in enumerate(df.most_common()) if c > 1}; out = {}
for k, name in enumerate('hx'): L = [sorted(ids[w] for w in t[k] if w in ids) for t in T]; out[name + '_n'] = np.array([len(l) for l in L], np.uint8); out[name + '_i'] = np.concatenate([np.array(l, np.uint16) for l in L if l])
assert len(ids) < 65536; out['once'] = np.array([sum(w not in ids for w in set(h) | set(x)) for h, x in T], np.uint8); Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(compared_numbers.DATA))))
for s, (f, key) in PP.SETS.items(): L = sorted((r for r in json.loads(f.read_text('utf-8')) if r['url'] in at), key=lambda r: every[at[r['url']]]['published']); out[s + '_row'] = np.array([at[r['url']] for r in L], np.int32); assert len(L) == len(Z[s + '_y'])
for k in Z.files:
    if k.endswith(('_h', '_y')) or 'LETTERS' in k: out[k] = Z[k]
t = N.pack(**out); (N.CODE / 'hbcl_clue' / 'hbcl_numbers.py').write_text(f"DATA = r'''{t}'''\n", encoding='ascii'); print(len(every), 'articles', len(ids), 'words numbered,', len(df) - len(ids), 'seen once', 'size', len(t) // 1024, 'KB')
