"""look89, part 2: the same blocks on the Gun Violence Corpus (development data since EX28). Card C53.   gvc_memory.py <0> <scale> <processors>   (Kaggle, internet)
All settings are computed; the reader uses the one chosen on OUR news. Concepts here are words and neighbouring pairs seen in 3 or more articles, without the tagger (it stays at home). Likeness under .06 (letters) and .04 (support) = 0, as in our numbers."""
import collections, json, re, numpy as np, gvc, memory3 as M
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as STOP, TfidfVectorizer
C1 = np.round(np.arange(.20, .42, .02), 2); C2 = [*np.round(np.arange(.30, .81, .05), 2), 2.]
s, l, h, y = gvc.corpus(); out = {}
for name, t in (('opening', s), ('body', l)):
    L = gvc.cosine(t)[1]; W = [[w for w in re.findall(r"[a-z0-9]+", x.lower()) if w not in STOP and (len(w) > 1 or w.isdigit())] for x in t]; P = [{a + ' ' + b for a, b in zip(w, w[1:])} for w in W]; f = collections.Counter(p for q in P for p in q); S = [set(w) | {p for p in q if f[p] >= 3} for w, q in zip(W, P)]; X = TfidfVectorizer(analyzer=lambda c: c, use_idf=True, binary=True).fit_transform([sorted(c) for c in S]); K = np.sqrt(M.surprise(S, range(len(S))) * (X @ X.T).toarray()); L, K = np.where(L < .06, 0, L), np.where(K < .04, 0, K); np.fill_diagonal(L, 1); np.fill_diagonal(K, 1); B = (L + K) / 2; r, b = M.running(L, h, C1), M.running(B, h, C1)
    O = dict(LETTERS={str(c): g for c, g in r.items()}, SESSION={f'{c} {q}': g for c in r for q, g in M.session(L, h, r[c], C2).items()}, THREE={f'{c} {q}': g for c in b for q, g in M.session(B, h, b[c], C2).items()}, SLOW={str(c): g for c, g in M.running(L, h, C1, True).items()}, MEMORY={str(c): g for c, g in M.running(B, h, C1, True).items()}); out[name] = {a: {k: g.tolist() for k, g in o.items()} for a, o in O.items()}
json.dump(dict(y=y.tolist(), h=h.tolist(), options=out), open('gvc_memory.json', 'w')); print('done')
