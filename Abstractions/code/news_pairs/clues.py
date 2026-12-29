"""The same clues for any two headlines, for public ones (on Kaggle) and for ours (on the laptop). Card C46.   Self-check: clues.py
LETTERS and WORDS as in the main project (pieces of 3 to 5 letters; whole words; rare ones weigh more), NUMBERS shared, DIFFERENT numbers on both sides, DAYS apart."""
import re, numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
SMALL = {'a', 'an', 'the', 'of', 'in', 'on', 'at', 'to', 'for', 'and', 'by', 'from'}; NAMES = ('letters', 'words', 'numbers', 'no numbers', 'different', 'days')
stem = lambda w: re.sub(r'(ing|ed|es|s)$', '', w.lower())
def numbers(t):
    w = re.findall(r"[\w.,']+", t.lower()); out = set()
    for a, b in zip(w, w[1:] + ['']):
        d = a.replace(',', '').strip(".'")
        if re.fullmatch(r'\d+(\.\d+)?', d) and not 1990 < float(d) < 2035: out.add((d, '' if b in SMALL else stem(b)))
    return out
def pairs(titles, days, i, j, background=None):
    """-> one row per pair (i[k], j[k]), columns NAMES"""
    f = background or titles; i, j = np.asarray(i), np.asarray(j); C = []
    for v in (TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), sublinear_tf=True), TfidfVectorizer(stop_words='english', sublinear_tf=True)): X = v.fit(f).transform(titles).tocsr(); C.append(np.concatenate([np.asarray(X[i[a:a + 20000]].multiply(X[j[a:a + 20000]]).sum(1)).ravel() for a in range(0, len(i), 20000)]))
    q = [numbers(t) for t in titles]; val = [{n for n, _ in s} for s in q]; share = np.array([(len(q[a] & q[b]) / min(len(q[a]), len(q[b])) + len(val[a] & val[b]) / min(len(val[a]), len(val[b]))) / 2 if q[a] and q[b] else 0. for a, b in zip(i, j)]); none = np.array([not (q[a] and q[b]) for a, b in zip(i, j)], float); differ = np.array([bool(val[a] - val[b]) and bool(val[b] - val[a]) for a, b in zip(i, j)], float); d = np.asarray(days, float)
    return np.column_stack([*C, share, none, differ, abs(d[i] - d[j])])
if __name__ == '__main__':
    t = ['Bus crash kills 11 workers in Sharjah', '11 Indian workers killed in Sharjah bus crash', 'Bus crash kills 3 pilgrims in Ayodhya', 'Assembly passes the budget']; F = pairs(t, [0, .5, 1, 9], [0, 0, 0], [1, 2, 3]); print(np.round(F, 2)); assert F[0, 0] > F[1, 0] > F[2, 0] and F[0, 2] > .4 and F[1, 4] == 1 and F[2, 3] == 1 and F[2, 5] == 9
