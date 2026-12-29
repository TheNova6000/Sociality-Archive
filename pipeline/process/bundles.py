"""Inside an event, bundle articles with the same wording. Keep what each article changed.

Same wording does not prove copying: a headline is short. Every original stays linked.
"""
import re

WORD = re.compile(r"[^\W_]+(?:[.,]\d+)*")


INSIDE_WORD = re.compile(r"(?<=\w)[-'.](?=\w)")


def squash(text):
    """by-election -> byelection, U.S. -> us. Joined spellings then match."""
    return INSIDE_WORD.sub("", text.lower())


def numbers_conflict(a, b):
    """True if each headline has a number the other lacks: '304 booked' and '424 booked'."""
    a, b = (set(re.findall(r"\d+", squash(t))) for t in (a, b))
    return bool(a - b) and bool(b - a)


def words(text):
    return WORD.findall(text.lower())


def runs(text):
    """Pairs of neighbouring words: 'high court nod' -> {(high, court), (court, nod)}."""
    w = words(text)
    return set(zip(w, w[1:]))


def jaccard(a, b):
    a, b = runs(a), runs(b)
    return len(a & b) / len(a | b) if a | b else 0.0


def containment(a, b):
    a, b = runs(a), runs(b)
    return len(a & b) / min(len(a), len(b)) if a and b else 0.0


def group(similar, cut):
    """similar: table of scores. An article joins a bundle only if it matches every member."""
    bundles = []
    for i in range(len(similar)):
        for bundle in bundles:
            if all(similar[i][j] >= cut for j in bundle):
                bundle.append(i)
                break
        else:
            bundles.append([i])
    return bundles


def describe(titles):
    """The shared core, and what each article adds to it."""
    sets = [set(words(t)) for t in titles]
    core = set.intersection(*sets)
    in_order = list(dict.fromkeys(w for w in words(titles[0]) if w in core))
    return {"core": in_order,
            "added": [[w for w in dict.fromkeys(words(t)) if w not in core] for t in titles],
            "numbers_differ": len({frozenset(w for w in s if w[0].isdigit()) for s in sets}) > 1}
