"""Group articles into events.

Each article becomes a vector: one number per word, larger when the word is rare (TF-IDF).
Two vectors pointing the same way are about the same thing (cosine similarity).
Articles are read in time order. Each joins the most similar open event, or starts a new one.
"""
import re
from datetime import datetime, timedelta

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import squareform
from sklearn.feature_extraction.text import TfidfVectorizer

OPEN_FOR = timedelta(hours=72)


def make_vectorizer(kind):
    """words: whole words. letters: pieces of 3 to 5 letters, so Ekadasi is close to Ekadashi."""
    if kind == "words":
        return TfidfVectorizer(stop_words="english", sublinear_tf=True)
    return TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)


def vectors(background, texts, kind):
    """One row per text, each of length 1 (sparse)."""
    return make_vectorizer(kind).fit(background).transform(texts)


def similarities(background, texts, kind):
    """Cosine between every pair. Rows have length 1, so cosine is just the dot product."""
    rows = vectors(background, texts, kind)
    return (rows @ rows.T).toarray()


class CosineRows:
    """The same table as similarities(), but a block of rows is computed only when asked for.

    The full table for all 13,000 articles would need 1.4 GB; a block of 256 rows needs about 27 MB.
    table[i] gives row i, exactly as with the full table.
    """
    def __init__(self, rows, block=256):
        self.rows, self.block, self.start, self.table = rows.tocsr(), block, None, None

    def __getitem__(self, i):
        start = i // self.block * self.block
        if start != self.start:
            self.start, self.table = start, (self.rows[start:start + self.block] @ self.rows.T).toarray()
        return self.table[i - start]


def similar_pairs(texts, cut, kind="letters", block=250):
    """Pairs (i, j), i < j, with cosine at least cut. Works in small blocks, so memory stays low."""
    rows = make_vectorizer(kind).fit_transform(texts).astype(np.float32)
    for start in range(0, len(texts), block):
        table = (rows[start:start + block] @ rows.T).toarray()
        for i, j in zip(*np.nonzero(table >= cut)):
            if start + i < j:
                yield start + int(i), int(j)


def group_online(cosine, times, threshold):
    """cosine: table of similarities. times: ISO dates, already in order. Returns an event number per article.

    The average vector of an event is never built. Its cosine with article i follows from the table:
    (sum of cosine[i, members]) / (length of the members' sum).
    """
    when = [datetime.fromisoformat(t) for t in times]
    events = []
    labels = []
    still_open = []  # times are in order, so an event once closed stays closed
    for i in range(len(times)):
        row = cosine[i]
        still_open = [n for n in still_open if when[i] - when[events[n]["members"][-1]] <= OPEN_FOR]
        best, best_score = None, threshold
        for number in still_open:
            event = events[number]
            score = row[event["members"]].sum() / np.sqrt(event["length_squared"])
            if score >= best_score:
                best, best_score = number, score
        if best is None:
            events.append({"members": [i], "length_squared": row[i] or 1.0})
            still_open.append(len(events) - 1)
            labels.append(len(events) - 1)
        else:
            event = events[best]
            event["length_squared"] += 2 * row[event["members"]].sum() + row[i]
            event["members"].append(i)
            labels.append(best)
    return labels


# ---- The grouping in use since 2026-12-25 (experiments EX30, EX33) ----
FADE = 48        # hours: likeness fades by exp(-hours / 48)
TOGETHER = 0.22  # two groups are joined while their mean likeness is at least this


def one(word):
    """fires -> fire, cities -> city. Short words and words in -ss, -us, -is stay as they are."""
    if len(word) < 4 or word.endswith(("ss", "us", "is")) or not word.endswith("s"):
        return word
    return word[:-3] + "y" if word.endswith("ies") and len(word) > 4 else word[:-1]


def first_two(text):
    """The first two sentences."""
    return " ".join(re.split(r"(?<=[.!?])\s+", text or "")[:2])[:600]


def three_views(titles, excerpts, openings):
    """Every article seen three times: pieces of letters, words, first sentences. Rare pieces weigh more."""
    letters = [f"{t} {e}" for t, e in zip(titles, excerpts)]
    singular = [" ".join(one(w) for w in re.findall(r"[a-z0-9]+", s.lower())) for s in letters]
    lead = [f"{t}. {first_two(o or e)}" for t, e, o in zip(titles, excerpts, openings)]
    return [vectors(titles, letters, "letters"), vectors(singular, singular, "words"), vectors(lead, lead, "words")]


def likeness(views, hours, rows, columns):
    """Mean of the three cosines, faded by the hours between the articles."""
    mean = sum((v[rows] @ v[columns].T).toarray() for v in views) / len(views)
    return mean * np.exp(-np.abs(hours[rows][:, None] - hours[columns][None]) / FADE)


def group_together(views, times, cut=TOGETHER, block=400):
    """Average linkage: start with single articles, always join the two groups with the highest mean likeness, stop below cut.

    The full table would need gigabytes. Two groups can only join if at least one pair between them reaches the cut,
    so articles are first split into parts that are connected by such pairs. Each part is then solved exactly.
    """
    hours = np.array([datetime.fromisoformat(t).timestamp() / 3600 for t in times])  # already in order of time
    reach = FADE * np.log(1 / cut)  # further apart than this, even equal articles fall below the cut
    n, left, right = len(hours), [], []
    for start in range(0, n, block):
        end = min(start + block, n)
        last = int(np.searchsorted(hours, hours[end - 1] + reach, "right"))
        i, j = np.nonzero(likeness(views, hours, np.arange(start, end), np.arange(start, last)) >= cut)
        left.append(i + start)
        right.append(j + start)
    left, right = np.concatenate(left), np.concatenate(right)
    _, part = connected_components(coo_matrix((np.ones(len(left)), (left, right)), shape=(n, n)), directed=False)
    labels, used = np.empty(n, int), 0
    order = np.argsort(part, kind="stable")
    for members in np.split(order, np.flatnonzero(np.diff(part[order])) + 1):
        if len(members) == 1:
            groups = np.array([1])
        else:
            far = np.clip(1 - likeness(views, hours, members, members), 0, 1)
            np.fill_diagonal(far, 0)
            groups = fcluster(linkage(squareform(far, checks=False), "average"), 1 - cut + 1e-9, "distance")
        labels[members] = used + groups - 1
        used += groups.max()
    # number the events by their first article
    first = {}
    return [first.setdefault(x, len(first)) for x in labels.tolist()]
