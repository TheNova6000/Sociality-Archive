"""Inside one event: what was new, and when?

Articles are read in order of time, sentence by sentence. While comparing, every word the event has already
said is ignored. What is left over decides: much left over = a new piece of information, little = already known.
Nothing is deleted: an ignored word only gets the weight 0 while comparing.

Tested in Abstractions, card C84: on seven unused events 72% right (known and new count the same, guessing gives 50%).
The answers came from two AI readers. It is careful: what it calls known is nearly always known, but it misses about half.
"""
import html
import re
from collections import Counter

import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as SMALL_WORDS

from bundles import words

KNOWN = 0.45     # a sentence is known if this share of its weight was said before
SAME_BUNDLE = 0.30  # a known sentence joins the piece whose first sentence covers this share of it
NEAR = 0.75      # two word vectors are near from this cosine on
STEP, SHARP, REACH = 0.7, 2.0, 3.0  # attention: how far a word moves, how sharply it chooses, over how many words
HOLD = 5         # the archive's rarity counts as much as 5 sentences of the event
ENOUGH = 5       # events with fewer articles get no pieces

DIGITS = dict(zip("one two three four five six seven eight nine ten eleven twelve".split(), map(str, range(1, 13))))
MONTHS = set("january february march april may june july august september october november december "
             "jan feb mar apr jun jul aug sept sep oct nov dec".split())
DAYS = set("monday tuesday wednesday thursday friday saturday sunday".split())
COUNTS = set("zero thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy "
             "eighty ninety hundred hundreds thousand thousands lakh lakhs million millions billion billions crore crores "
             "dozen dozens first second third fourth fifth half double triple".split())

MONTH = (r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|"
         r"oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b\.?")
DAY = r"\d{1,2}(?:st|nd|rd|th)?"
DAY_RANGE = rf"{DAY}(?:\s*(?:-|–|and|to|or)\s*{DAY})?\b"
DATE = re.compile(rf"\b{MONTH}\s+{DAY_RANGE}(?:,?\s*\d{{4}})?|\b{DAY_RANGE}\s+(?:of\s+)?{MONTH}(?:,?\s*\d{{4}})?|"
                  rf"\b(?:19|20)\d\d(?:-\d\d)?\b|\b\d{{1,2}}(?:[:.]\d\d)?\s*(?:am|pm|a\.m|p\.m)\b|\b\d{{1,2}}:\d\d\b|"
                  rf"\b\d{{4}}\s*(?:gmt|ist|hrs|hours)\b", re.I)


def _join(match):
    """by-election -> byelection, but 3.5 stays 3.5 and 25-27 are two numbers."""
    text, before, after = match.string, match.start() - 1, match.end()
    if text[before].isdigit() and text[after].isdigit():
        return " " if match[0] == "-" else match[0]
    return ""


def cut(text):
    """Words of a text in order. Hasina's -> hasina, three -> 3."""
    text = re.sub(r"(?<=\w)['’]s\b", "", text).replace("’", "'").lower()
    found = words(re.sub(r"(?<=\w)[-'.](?=\w)", _join, text))
    return [DIGITS.get(w, w) for w in found if len(w) > 1 or w.isdigit()]


def dates(text):
    return {w for m in DATE.finditer(text) for w in cut(m[0])}


def sentences(text):
    """Whole sentences only. Openings are cut at 300 letters, so a last piece without an end mark is dropped."""
    text = re.sub(r'(?<=[a-z0-9])([.!?]["”’]?)(?=[A-Z])', r"\1 ", text)
    short = r"\b(U\.S|U\.K|U\.N|Dr|Mr|Mrs|Ms|St|Gen|Lt|Sen|Rep|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec|[A-Z])\.(?=\s)"
    text = re.sub(short, r"\1<dot>", text)
    parts = (p.replace("<dot>", ".").strip() for p in re.split(r'(?<=[.!?])\s+|(?<=[.!?]["”’])\s+', text))
    return [p for p in parts if re.search(r"[.!?][\"”’']?$", p) and not p.endswith(("…", "..."))]


class Archive:
    """What the whole archive knows about words: how common they are, which are names, and their vectors."""

    def __init__(self, articles, vector_file):
        table = np.load(vector_file)
        self.place = {str(w): i for i, w in enumerate(table["words"])}
        self.vectors = table["vectors"].astype(np.float64)
        self.vectors /= np.linalg.norm(self.vectors, axis=1, keepdims=True)
        self.articles = sorted((a["published"], frozenset(cut(f"{a['title']} {a['excerpt'] or ''}"))) for a in articles)
        self.common = Counter(w for _, found in self.articles for w in found)
        self.capital, self.small = Counter(), Counter()
        for a in articles:
            for m in re.finditer(r"(?<=[a-z,;] )([A-Za-z][\w’'-]*)", a["excerpt"] or ""):
                for w in cut(m[1]):
                    (self.capital if m[1][0].isupper() else self.small)[w] += 1
        # the middle of all common words: attention looks at how a word differs from it
        known = [self.place[w] for w, _ in self.common.most_common(3000) if w in self.place]
        self.centre = self.vectors[known].mean(axis=0) if known else np.zeros(self.vectors.shape[1])
        self.before, self.read = Counter(), 0

    def common_before(self, moment):
        """In how many articles before this moment does each word stand? Ask in order of time."""
        while self.read < len(self.articles) and self.articles[self.read][0] < moment:
            self.before.update(self.articles[self.read][1])
            self.read += 1
        return self.before, max(self.read, 1000)

    def rarity(self, word):
        return np.log((len(self.articles) + 1) / (self.common[word] + 1))

    def is_name(self, word):
        """Written with a capital inside sentences at least twice, and more often than without."""
        return self.capital[word] >= 2 and self.capital[word] > self.small[word]

    def may_be_near(self, word):
        """Ordinary words may count as known through a near word (dense, thick). Names, days and numbers never:
        Monday and Tuesday have almost the same vector, but they are not the same day."""
        return (word in self.place and not word[0].isdigit() and self.capital[word] < self.small[word]
                and word not in SMALL_WORDS and word not in COUNTS and word not in MONTHS and word not in DAYS)

    def vector(self, word):
        return self.vectors[self.place[word]] if word in self.place else np.zeros(self.vectors.shape[1])


def attend(vectors, order, centre):
    """Every word takes a step towards the words around it that fit: 'bank' beside 'river' moves away from 'bank' beside 'loan'."""
    has = np.abs(vectors).sum(axis=1) > 0
    ok = has[:, None] & has[None] & ~np.eye(len(vectors), dtype=bool)
    gap = np.abs(order[:, None] - order[None])
    look = np.where(ok, SHARP * (vectors @ vectors.T) - gap / REACH, -np.inf)
    top = np.where(ok.any(axis=1), look.max(axis=1, initial=-np.inf), 0)[:, None]
    look = np.exp(look - top)
    total = look.sum(axis=1, keepdims=True)
    moved = (1 - STEP) * vectors + STEP * (look / np.maximum(total, 1e-30)) @ (vectors - centre)
    moved /= np.maximum(np.linalg.norm(moved, axis=1, keepdims=True), 1e-9)
    return np.where(total > 0, moved, vectors)


def split_articles(articles, openings, archive):
    """Every headline, and the sentences of the opening that say more than what stands above them in the same article."""
    out = []
    for k, a in enumerate(articles):
        text = html.unescape(max(a["excerpt"] or "", openings.get(a["url"], ""), key=len))
        above = []
        for n, sentence in enumerate([a["title"]] + sentences(text)):
            found = set(cut(sentence))
            weight = sum(map(archive.rarity, found))
            repeats = any(sum(map(archive.rarity, found & s)) >= 0.5 * max(weight, 1e-9) for s in above)
            if n and (len(found) < 5 or repeats):
                continue
            above.append(found)
            whole = cut(sentence)
            each = list(dict.fromkeys(whole))
            out.append({"article": k, "headline": n == 0, "text": sentence, "words": each, "places": [whole.index(w) for w in each]})
    return out


def read_event(rows, archive, start):
    """Give every sentence a number: how much of it was said before. Then new pieces open, known sentences join them."""
    common, size = archive.common_before(start)
    in_event, done, waiting, last = Counter(), 0, [], None
    said, near_said, pieces = set(), [], []
    for row in rows:
        if row["article"] != last:  # rarity is counted from the articles before this one, never from the future
            for w in waiting:
                in_event.update(w)
            done, waiting, last = done + len(waiting), [], row["article"]
        waiting.append(row["words"])
        found = row["words"]
        weight = np.array([-np.log((in_event[w] + HOLD * max(common[w], 1) / size) / (done + HOLD)) for w in found])
        ignore = np.array([float(w in said) for w in found])
        ordinary = np.array([archive.may_be_near(w) for w in found], dtype=bool)
        if ordinary.any():
            places = np.array(row["places"], dtype=float)
            moved = attend(np.array([archive.vector(w) for w in found]), places, archive.centre)[ordinary]
            if near_said:
                nearest = (moved @ np.concatenate(near_said).T).max(axis=1)
                ignore[ordinary] = np.maximum(ignore[ordinary], np.clip((nearest - NEAR) / (1 - NEAR), 0, 1))
            near_said.append(moved)
        row["said"] = float((weight * ignore).sum() / max(weight.sum(), 1e-9))
        weights = dict(zip(found, weight))
        row["left"] = {w: x for w, x in weights.items() if w not in said}
        row["piece"] = None
        if row["said"] < KNOWN:
            row["piece"] = len(pieces)
            pieces.append(row)
        elif pieces:
            cover = [sum(x for w, x in weights.items() if w in opener["words"]) / max(weight.sum(), 1e-9) for opener in pieces]
            best = int(np.argmax(cover))
            row["piece"] = best if cover[best] >= SAME_BUNDLE else None
        said |= set(found)
    return pieces


def find_pieces(articles, openings, archive):
    """-> pieces of information in order of time. Each: `title` (which article's headline names it), `articles`, `fresh` (its new words)."""
    if len(articles) < ENOUGH:
        return None
    rows = split_articles(articles, openings, archive)
    openers = read_event(rows, archive, articles[0]["published"])
    headline = {r["article"]: r for r in rows if r["headline"]}
    # a piece opened by a sentence of the text is shown with the piece of its own headline
    home = []
    for n, opener in enumerate(openers):
        piece = headline[opener["article"]]["piece"]
        home.append(n if opener["headline"] or piece is None or piece >= n else home[piece])
    out = {}
    for row in rows:
        if row["piece"] is not None:
            members = out.setdefault(home[row["piece"]], [])
            if row["article"] not in members:
                members.append(row["article"])
    result = []
    for n in sorted(out):
        opener = openers[n]
        # the name: of the headlines in this piece, the one that says most of what was new
        choice = [headline[k] for k in out[n] if headline[k]["piece"] is not None and home[headline[k]["piece"]] == n]
        named = opener if opener["headline"] else max(
            choice, key=lambda r: sum(opener["left"].get(w, 0) for w in r["words"]), default=headline[opener["article"]])
        fresh = [m for m in re.findall(r"[\w’'.-]+", named["text"])
                 if set(cut(m)) & set(named["left"]) and m.lower() not in SMALL_WORDS]
        result.append({"title": named["article"], "since": articles[opener["article"]]["published"],
                       "articles": sorted(out[n]), "fresh": list(dict.fromkeys(fresh))})
    return result


def shared_words(titles, archive):
    """What the event is about: up to four rare words that at least 3 in 10 headlines share, names first. Empty: the articles share almost nothing."""
    each = [set(w for w in words(t) if len(w) > 2 or w.isdigit()) for t in titles]
    count = Counter(w for found in each for w in found)
    weak = SMALL_WORDS | COUNTS | set(DIGITS)
    worth = {w: n / len(titles) * archive.rarity(w) * (2 if archive.is_name(w) else 1) for w, n in count.items()
             if n >= 0.3 * len(titles) and archive.rarity(w) > 3 and w not in weak and not w.isdigit()}
    best = sorted(worth, key=lambda w: (-worth[w], w))[:4]
    if len(best) < 2:
        return []
    place = {w: np.mean([words(t).index(w) for t, found in zip(titles, each) if w in found]) for w in best}
    written = {w: Counter(m for t in titles for m in re.findall(rf"\b{re.escape(w)}\b", t, re.I)) for w in best}
    return [written[w].most_common(1)[0][0] if written[w] else w for w in sorted(best, key=place.get)]
