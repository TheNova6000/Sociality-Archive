"""look83, step 1, on the laptop: the clue MEANING for our labelled pairs. Card C47.   meaning_prepare.py
Mean of the GloVe vectors of the words of headline and excerpt, rare words of our archive weighing more (a / (a + share), a = .001, Arora et al. 2017), the common direction of the archive taken out, cosine. For the pairs of pairs_prepare.py that are alike at all; negative = 0. Writes code/news_pairs/meaning_numbers.py."""
import collections, json, re, sqlite3
import numpy as np
import news_prepare as N, clean, pairs_prepare as PP, sys
sys.path.insert(0, str(N.CODE / 'news_pairs')); import look82_data
words = lambda t: re.findall(r'[a-z]+', t.lower())
if __name__ == '__main__':
    A = N.CODE.parent; Z = np.load(A / 'results/glove/kaggle-glove-small.npz'); at = {w: i for i, w in enumerate(Z['words'].tolist())}; V = Z['vectors'].astype(np.float32); db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); db.row_factory = sqlite3.Row; every = [r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles')]) if not r['reason']]; db.close(); by = {r['url']: i for i, r in enumerate(every)}; T = [words(f"{r['title']} {r['excerpt']}") for r in every]; c = collections.Counter(w for t in T for w in t); n = sum(c.values()); known = sum(v for w, v in c.items() if w in at) / n
    def mean(t): w = [x for x in t if x in at]; return np.mean([V[at[x]] * (.001 / (.001 + c[x] / n)) for x in w], 0) if w else np.zeros(100, np.float32)
    M = np.array([mean(t) for t in T]); u = np.linalg.svd(M[np.random.default_rng(0).permutation(len(M))[:4000]], full_matrices=False)[2][0]; M = M - np.outer(M @ u, u); M /= np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9); out = {}; near = look82_data.near()
    for s, (f, key) in PP.SETS.items(): L = sorted((r for r in json.loads(f.read_text('utf-8')) if r['url'] in by), key=lambda r: every[by[r['url']]]['published']); X = M[[by[r['url']] for r in L]]; i, j = np.triu_indices(len(L), 1); k = near[s]; assert k.max() < len(i); out[s] = np.rint(np.clip((X[i[k]] * X[j[k]]).sum(1), 0, 1) * 250).astype(np.uint8)
    t = N.pack(**out); (N.CODE / 'news_pairs' / 'meaning_numbers.py').write_text(f"DATA = r'''{t}'''\n", encoding='ascii'); print(len(every), 'articles; words of ours known to GloVe %.0f%%' % (100 * known), 'size', len(t) // 1024, 'KB')
