"""Inside one event: which articles say the same thing, and when was it first said?

The same idea as in events.py, used once more inside the finished event: measure how alike all sentences are,
then always join the two most alike groups, until none is alike enough. Each group is one piece of information.
Words that everybody in the event uses count little. Words may meet a near word (dense, thick) or another form
(extend, extension). Names, days and numbers must be the same.

Chosen in Abstractions, card C85, on 11 events where AI readers had said which sentence repeats which:
F1 .49 for the details (headlines); the first version, which decided headline by headline, had .38; two readers agree to .80.
"""
import html
import re
from collections import Counter

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as SMALL_WORDS

from bundles import words

# Groups are joined while their mean likeness is at least:
BUNDLE = 0.10    # one message with its reactions. The owner's rule: the US-China truce extension is one bundle
SAME = 0.30      # one detail inside it: nearly the same statement (card C85)
OTHER_KIND = 0.4 # headlines about different kinds of happening are less alike: times this (card C88)
NEAR = 0.6       # two word vectors are near from this cosine on
HOLD = 5         # the archive's rarity counts as much as 5 sentences of the event
ENOUGH = 5       # events with fewer articles get no pieces

DIGITS = dict(zip("one two three four five six seven eight nine ten eleven twelve".split(), map(str, range(1, 13))))
MONTHS = set("january february march april may june july august september october november december "
             "jan feb mar apr jun jul aug sept sep oct nov dec".split())
DAYS = set("monday tuesday wednesday thursday friday saturday sunday".split())
COUNTS = set("zero thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy "
             "eighty ninety hundred hundreds thousand thousands lakh lakhs million millions billion billions crore crores "
             "dozen dozens first second third fourth fifth half double triple".split())

# Words that say nothing about the matter
GENERAL = SMALL_WORDS | set("says say said after amid over ahead day days".split())
# Longest ending first: extension and extend become extend, cancellation and cancelled become cancel
ENDINGS = [("ellations", "el"), ("ellation", "el"), ("ensions", "end"), ("ension", "end"), ("ations", ""), ("ation", ""),
           ("elled", "el"), ("elling", "el"), ("ies", "y"), ("ied", "y"), ("ions", ""), ("ion", ""), ("ings", ""), ("ing", ""),
           ("ments", ""), ("ment", ""), ("ers", ""), ("ed", ""), ("es", ""), ("s", ""), ("e", "")]

# What kind of thing happened? Only used as a hint: it pushes headlines apart a little, it never decides alone.
KINDS = {name: re.compile(rf"\b(?:{pattern})\b", re.I) for name, pattern in {
    "harm": r"dead|dies?|died|deaths?|kill(?:s|ed|ing)?|toll|bodies|body|murder(?:ed)?|collaps(?:e|es|ed)|crash(?:es|ed)?|fire|blaze|earthquake|quake|floods?|flooded|landslide|explosion|blast|derail(?:s|ed)?|accident|mishap|stampede|sinks?|falls into|plunges",
    "arrest": r"arrest(?:s|ed)?|nab(?:s|bed)|held|detain(?:s|ed)|custody|remand(?:ed)?",
    "verdict": r"convict(?:s|ed)?|sentenc(?:e|es|ed)|acquit(?:s|ted)?|verdict|life term|jailed|years? (?:in )?jail",
    "bail": r"(?:gets?|grants?|granted|denied|rejects?) (?:\w+ ){0,3}bail|bail plea|bail",
    "win": r"w[io]ns?|beats?|defeats?|clinch(?:es|ed)?|sweeps?|retains?|crown|champions?|title",
    "squad": r"squad|line-?up|playing xi|captain named",
    "resign": r"retire(?:s|d|ment)?|resign(?:s|ed|ation)?|steps? down|quits?",
    "protest": r"protest(?:s|ers)?|(?:on|go on|truckers.?|nationwide|general) strike|violence|march(?:es)?|clash(?:es)?|bandh|agitation|rally",
    "probe": r"takes? over|probe|inquiry|audit|inspection|registers? fir|cbi registers?|summon(?:s|ed)?|questioned",
    "recall": r"recall(?:s|ed)?",
    "withdraw": r"roll(?:s|ed)? back|rollback|withdraw(?:s|n)?|withdrawn|scraps?",
    "trailer": r"trailer|teaser|first look",
    "box office": r"box office|collects?|crore club|earns?",
    "stream": r"ott|streaming|stream|netflix|prime video|jiohotstar",
    "poll": r"turnout|votes? (?:in|for)|voting|polling",
    "oath": r"sworn|oath",
    "aid": r"rescue team|relief material|humanitarian aid",
    "refuse": r"refus(?:e|es|ed|al)|snub(?:s|bed)?|boycott(?:s|ed)?",
    "ban": r"\bban(?:s|ned)?\b",
    "launch": r"launch(?:es|ed)?|unveil(?:s|ed)?|lifts? off|inaugurat(?:e|es|ed)",
    "approve": r"approv(?:e|es|ed|al)|nod|clears?|okays?|sanctions?",
    "injury": r"injur(?:y|ies|ed)|spasms?|ruled out|fitness",
    "visit": r"visits?|arrives?|tour\b",
}.items()}


def _join(match):
    """by-election -> byelection, but 3.5 stays 3.5 and 25-27 are two numbers."""
    text, before, after = match.string, match.start() - 1, match.end()
    if text[before].isdigit() and text[after].isdigit():
        return " " if match[0] == "-" else match[0]
    return ""


def cut(text):
    """Words of a text in order. Hasina's -> hasina, three -> 3, Russia-Ukraine -> russia, ukraine."""
    text = re.sub(r"(?<=\w)['’]s\b", "", text).replace("’", "'")
    text = re.sub(r"\b([A-Z]\w+)-(?=[A-Z])", r"\1 ", text).lower()  # Russia-Ukraine: two names, two words
    found = words(re.sub(r"(?<=\w)[-'.](?=\w)", _join, text))
    return [DIGITS.get(w, w) for w in found if len(w) > 1 or w.isdigit()]


def stem(word):
    """The part of a word that its forms share."""
    if word[0].isdigit() or len(word) < 5:
        return word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word
    for ending, instead in ENDINGS:
        if word.endswith(ending) and len(word) - len(ending) >= 3:
            return word[:-len(ending)] + instead
    return word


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
        self.stems = Counter(x for _, found in self.articles for x in {stem(w) for w in found})
        self.capital, self.small = Counter(), Counter()
        for a in articles:
            for m in re.finditer(r"(?<=[a-z,;] )([A-Za-z][\w’'-]*)", a["excerpt"] or ""):
                for w in cut(m[1]):
                    (self.capital if m[1][0].isupper() else self.small)[w] += 1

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
            words_ = list(dict.fromkeys(cut(sentence)))
            out.append({"article": k, "headline": n == 0, "text": sentence,
                        "words": [w for w in words_ if w not in GENERAL] or words_})
    return out


def likeness(rows, archive):
    """For every two sentences: how much of the one is found in the other, and the other way round; the mean of both."""
    n = len(rows)
    stems = [np.array([stem(w) for w in r["words"]]) for r in rows]
    in_event = Counter(x for s in stems for x in set(s))
    size = len(archive.articles)
    weights = []
    for s in stems:  # rare in this event and in the archive = heavy
        share = np.array([(in_event[x] + HOLD * (archive.stems[x] + 1) / size) / (n + HOLD) for x in s])
        weights.append(np.maximum(-np.log(share), 0.01))
    vectors = [np.array([archive.vector(w) if archive.may_be_near(w) else np.zeros(archive.vectors.shape[1]) for w in r["words"]]) for r in rows]
    table = np.eye(n)
    for i in range(n):
        for j in range(i):
            if not len(stems[i]) or not len(stems[j]):
                continue  # a headline without a word we can read is like no other
            meet = np.clip((vectors[i] @ vectors[j].T - NEAR) / (1 - NEAR), 0, 1)
            meet[stems[i][:, None] == stems[j][None]] = 1
            there = (weights[i] * meet.max(axis=1)).sum() / weights[i].sum()
            back = (weights[j] * meet.max(axis=0)).sum() / weights[j].sum()
            table[i, j] = table[j, i] = (there + back) / 2
    return table


def newest_kinds(headlines):
    """For every headline the kind that came into the story last: a probe into a death is a probe. Empty if none is known."""
    first, out = {}, []
    for n, text in enumerate(headlines):
        found = {k for k, pattern in KINDS.items() if pattern.search(text)}
        for k in found:
            first.setdefault(k, n)
        latest = max((first[k] for k in found), default=None)
        out.append({k for k in found if first[k] == latest})
    return out


def group(table, line):
    """Average linkage: always join the two most alike groups, until their mean likeness is under the line."""
    if len(table) == 1:
        return np.array([1])
    far = np.clip(1 - table, 0, 1)
    np.fill_diagonal(far, 0)
    return fcluster(linkage(squareform(far, checks=False), "average"), 1 - line + 1e-9, "distance")


def group_bundles(headlines, archive):
    """Headlines in order of time -> the number of the bundle for each."""
    rows = [{"words": [w for w in found if w not in GENERAL] or found} for found in (list(dict.fromkeys(cut(t))) for t in headlines)]
    kinds = newest_kinds(headlines)
    hint = np.array([[OTHER_KIND if a and b and not a & b else 1.0 for b in kinds] for a in kinds])
    return group(likeness(rows, archive) * hint, BUNDLE)


def find_pieces(articles, openings, archive):
    """-> bundles in order of time. Each: `title` (which article's headline names it), `since`, `articles`, `fresh` (its new words)
    and `parts`: the details inside it, the largest first, each with `title` and `articles`."""
    if len(articles) < ENOUGH:
        return None
    rows = split_articles(articles, openings, archive)  # the openings help to find the details
    table = likeness(rows, archive)
    part = group(table, SAME)
    bundle_of = group_bundles([a["title"] for a in articles], archive)
    bundle = [bundle_of[r["article"]] if r["headline"] else None for r in rows]

    def name(members):  # the headline most like the others in its group
        return max(members, key=lambda i: (round(table[i, members].sum(), 9), -i))

    pieces = []
    for g in dict.fromkeys(bundle_of):  # an article stands where its headline stands
        members = [i for i in range(len(rows)) if bundle[i] == g]
        inside = {}
        for i in members:
            inside.setdefault(part[i], []).append(i)
        inside = sorted(inside.values(), key=lambda m: (-len(m), m[0]))
        top = name(inside[0])  # the largest detail names the bundle
        before = {stem(w) for r in rows[:members[0]] for w in cut(r["text"])}
        fresh = [m for m in re.findall(r"[\w’'.-]+", rows[top]["text"])
                 if before and any(stem(w) not in before for w in cut(m)) and m.lower() not in SMALL_WORDS]
        pieces.append({"title": rows[top]["article"], "since": articles[rows[members[0]]["article"]]["published"],
                       "articles": [rows[i]["article"] for i in members], "fresh": list(dict.fromkeys(fresh)),
                       "parts": [{"title": rows[name(m)]["article"], "articles": [rows[i]["article"] for i in m]} for m in inside]})
    return sorted(pieces, key=lambda p: p["since"])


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
