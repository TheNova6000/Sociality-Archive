"""Why do these articles belong together? The words that hold a story together, strongest first.

It explains a finished story; it never changes one. For every word we ask: is it in the article, yes or no?
In the whole archive the word has a share pi (Warangal: rare, minister: common). Two ways to write down who uses it here:
    alone      every article follows the share of the whole archive
    together   the story has a habit of its own for this word (beta-binomial, held to pi with strength A)
The bits saved by "together" are the tie. A rare word in many of the articles ties strongly, a common one hardly.
From the lab: Abstractions, idea book O16; the integration half of the ladder's equation.
"""
import html
import re
from collections import Counter

import numpy as np
from scipy.special import gammaln
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, CountVectorizer

from events import one

ENOUGH = 3   # stories with fewer articles get no explanation
MOST = 5     # words or phrases shown
A = 0.3      # the value that described a labelled news archive in the fewest bits (experiment EX47)
SHARE = 1 / 3  # shown only if at least this share of the articles says it

# The usual list of small words throws these away; in news they carry the matter.
NEWS = {"fire", "bill", "mine", "cry", "interest", "system", "serious"}
EMPTY = {"say", "said", "news", "read", "new", "video", "watch", "live", "update", "nbsp", "amp", "http", "https", "www", "com"}


def bag(text):
    """The words of a text, small letters, plural and singular as one."""
    return [one(w) for w in re.findall(r"[^\W_]+", text.lower()) if len(w) > 1]


def text_of(article):
    return f"{article['title']} {re.sub('<[^>]+>', ' ', html.unescape(article['excerpt'] or ''))}"


class Why:
    def __init__(self, articles):
        self.count = CountVectorizer(analyzer=lambda a: set(bag(text_of(a))), binary=True)
        self.table = self.count.fit_transform(articles).tocsr()
        self.words = self.count.get_feature_names_out()
        n = self.table.shape[0]
        self.share = (np.asarray(self.table.sum(0)).ravel() + .5) / (n + 1)
        papers = {one(part) for a in articles for part in re.split(r"[./]+", a["url"])[1:4] if len(part) > 5}  # a paper's own name ties nothing
        self.may = np.array([w not in ENGLISH_STOP_WORDS - NEWS and w not in EMPTY and w not in papers for w in self.words])

    def ties(self, rows):
        """bits saved, for every word that at least two of these articles use -> places of the words, bits"""
        m, c = len(rows), np.asarray(self.table[rows].sum(0)).ravel()
        at = np.flatnonzero((c >= max(2, m * SHARE)) & self.may)
        c, pi = c[at], self.share[at]
        a, b = A * pi, A * (1 - pi)
        together = gammaln(A) - gammaln(A + m) + gammaln(a + c) - gammaln(a) + gammaln(b + m - c) - gammaln(b)
        alone = c * np.log(pi) + (m - c) * np.log(1 - pi)
        return at, (together - alone) / np.log(2)

    def of(self, rows, articles):
        """-> [{"words": "Christmas truce", "in": 17, "bits": 135.2}, ...], or None for a small story"""
        if len(rows) < ENOUGH:
            return None
        at, bits = self.ties(rows)
        texts = [text_of(a) for a in articles]
        said = [bag(t) for t in texts]
        has = lambda words: sum(all(w in s for w in words) for s in said)
        beside = lambda words: sum(any(s[k:k + len(words)] == words for k in range(len(s) - len(words) + 1)) for s in said)
        found = []
        for i in np.argsort(-bits)[:30]:
            if bits[i] <= 1:
                break
            word, joined = str(self.words[at[i]]), False
            for f in found:  # words that nearly always stand side by side are one phrase and count once
                for phrase in (f["parts"] + [word], [word] + f["parts"]):
                    if len(phrase) <= 3 and beside(phrase) >= .6 * max(has([word]), has(f["parts"])):
                        f["parts"], joined = phrase, True
                        break
                if joined:
                    break
            if not joined:
                found.append({"parts": [word], "bits": float(bits[i])})
        written = {}
        for t in texts:
            for w in re.findall(r"[^\W_]+", t):
                written.setdefault(one(w.lower()), Counter())[w] += 1
        shown = [{"words": " ".join(written[w].most_common(1)[0][0] for w in f["parts"]), "in": has(f["parts"]), "bits": round(f["bits"], 1)} for f in found]
        return [s for s in shown if s["in"] >= max(2, len(rows) * SHARE)][:MOST]
