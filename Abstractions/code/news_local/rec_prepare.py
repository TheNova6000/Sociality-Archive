"""look97, step 1, on the laptop: labelled articles as sets of word numbers, with the worth of word pairs that are not equal (word vectors and learned pairs as in look92). Card C58.   rec_prepare.py
The word list and the addresses stay here (results/look97/words.json). The story labels are not read. Writes Abstractor/code/recursive/rec_numbers.py."""
import collections, json, sqlite3, time, numpy as np
from datetime import datetime
import news_prepare as N, clean, pairs_prepare as PP, bay_tagger as B
from bay_prepare import INSIDE, LIGHT, STOP, one
LIMIT, PAIR = .55, .9
def words(T, text):
    w = B.tokens(text); out = {}
    for a, t in zip(w, T.tag(w) if w else []):
        c = one(a)
        if c in STOP or len(c) < 2 and not c.isdigit(): continue
        if t in INSIDE or t == 'VERB' and c not in LIGHT and len(c) > 2: out[c] = out.get(c, False) or t == 'PROPN' or any(x.isdigit() for x in c)
    return out
t0 = time.time(); A = N.CODE.parent; db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row; R = [r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles')]) if not r['reason'] and r['published']]; db.close(); at = {r['url']: i for i, r in enumerate(R)}; T = B.load(); W = [words(T, f"{r['title']} . {r['excerpt'] or ''}") for r in R]; df = collections.Counter(c for w in W for c in w); name = collections.Counter(c for w in W for c, x in w.items() if x); Z = np.load(A / 'results/glove/kaggle-glove-small.npz'); gl = {x: i for i, x in enumerate(Z['words'].tolist())}; V = Z['vectors'].astype(np.float32); V /= np.linalg.norm(V, axis=1, keepdims=True); L2 = {}
for a, b, _ in json.loads((A / 'results/same-info/pairs.json').read_text('utf-8')):
    a, b = a.strip('>'), b.strip('>')
    if ' ' not in a + b: L2.setdefault(a, set()).add(b); L2.setdefault(b, set()).add(a)
strict = {c for c in df if name[c] > .5 * df[c] or c not in gl}; print(len(R), 'articles', len(df), 'words', f'{time.time() - t0:.0f} s', flush=True); out, keep = {}, {}
for s, (f, key) in PP.SETS.items():
    q = sorted((r for r in json.loads(f.read_text('utf-8')) if r['url'] in at), key=lambda r: R[at[r['url']]]['published']); r = [at[x['url']] for x in q]; voc = sorted({c for a in r for c in W[a]}); k = {c: i for i, c in enumerate(voc)}; L = [sorted(k[c] for c in W[a]) for a in r]; E = np.zeros((len(voc), V.shape[1]), np.float32); g = [i for i, c in enumerate(voc) if c not in strict]; E[g] = V[[gl[voc[i]] for i in g]]; C = np.clip((E @ E.T - LIMIT) / (1 - LIMIT), 0, 1)
    for a in voc:
        for b in L2.get(a, ()):
            if b in k: C[k[a], k[b]] = C[k[b], k[a]] = max(C[k[a], k[b]], (PAIR - LIMIT) / (1 - LIMIT))
    a, b = np.nonzero(np.triu(C, 1) >= .02); h = np.array([datetime.fromisoformat(R[x]['published']).timestamp() / 3600 for x in r]); out |= {s + '_n': np.array([len(l) for l in L], np.uint8), s + '_w': np.concatenate([np.array(l, np.uint16) for l in L if l]), s + '_idf': np.array([np.log(len(R) / df[c]) for c in voc], np.float32), s + '_h': (h - h.min()).astype(np.float32), s + '_y': np.unique([x[key] for x in q], return_inverse=True)[1].astype(np.int16), s + '_a': a.astype(np.uint16), s + '_b': b.astype(np.uint16), s + '_v': np.rint(C[a, b] * 250).astype(np.uint8)}; assert max(map(len, L)) < 256; keep[s] = dict(words=voc, urls=[R[x]['url'] for x in r]); print(s, len(r), 'articles', len(voc), 'words', len(a), 'pairs of unlike words with worth', f'{time.time() - t0:.0f} s')
d = A / 'results/look97'; d.mkdir(exist_ok=True); (d / 'words.json').write_text(json.dumps(keep), encoding='utf-8'); t = N.pack(**out); (A / 'Abstractor/code/recursive/rec_numbers.py').write_text(f"DATA = r'''{t}'''\n", encoding='ascii'); print('size', len(t) // 1024, 'KB')
