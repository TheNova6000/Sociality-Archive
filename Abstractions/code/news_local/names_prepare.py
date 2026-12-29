"""look98, on the laptop: which word numbers of look97 are names or numbers? Bay's tagger on the labelled articles only. Writes Abstractor/code/recursive/name_numbers.py (true/false per word number, no words).   names_prepare.py"""
import collections, json, sqlite3, numpy as np
import news_prepare as N, bay_tagger as B
from bay_prepare import one
A = N.CODE.parent; J = json.load(open(A / 'results/look97/words.json')); db = sqlite3.connect(f"file:{(N.MAIN / 'data/archive.db').as_posix()}?mode=ro", uri=True); T = B.load(); out = {}
for s, r in J.items():
    c, n = collections.Counter(), collections.Counter()
    for u in r['urls']:
        t, x = db.execute('select title, excerpt from articles where url = ?', (u,)).fetchone(); w = B.tokens(f"{t} . {x or ''}")
        for a, g in zip(w, T.tag(w) if w else []): c[one(a)] += 1; n[one(a)] += g == 'PROPN'
    out[s] = ''.join('1' if any(q.isdigit() for q in w) or n[w] > .5 * c[w] else '0' for w in r['words']); print(s, len(r['words']), 'words, names or numbers', out[s].count('1'))
(A / 'Abstractor/code/recursive/name_numbers.py').write_text('DATA = ' + repr(out) + '\n', encoding='ascii')
