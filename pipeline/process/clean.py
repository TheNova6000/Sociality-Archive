"""Prepare collected articles for analysis. Nothing is deleted: each article gets a reason if it is set aside.

Light cleaning on purpose. A headline has about ten words, so every word may be a clue.
"""
import re
import unicodedata
from datetime import datetime, timedelta

REPEAT_WINDOW = timedelta(hours=48)
QUOTES = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-", "\u00a0": " "})
LABEL_START = re.compile(r"^(watch|video|in pics|photos|explained|live)\s*[:|]\s*", re.I)
LABEL_END = re.compile(r"\s*[|-]\s*(watch|video|explained|details|in pics|photos)\s*$", re.I)
FEED_FOOTER = re.compile(r"\s*The post .*$", re.S)
ROUTINE = re.compile(
    r"\b(horoscope|rashifal|panchang)\b"
    r"|\bweather today\b"
    r"|\b(gold|silver|petrol|diesel|fuel)\b.*\b(rates?|prices?)\b.*\btoday\b"
    r"|\btoday'?s?\b.*\b(gold|silver|petrol|diesel|fuel)\b.*\b(rates?|prices?)\b", re.I)


def clean_text(text):
    """Make look-alike characters the same, and spaces single."""
    return " ".join(unicodedata.normalize("NFKC", text or "").translate(QUOTES).split())


def clean_title(title):
    return LABEL_END.sub("", LABEL_START.sub("", clean_text(title)))


def is_english(text):
    """Checks the script, not the language: share of letters that are Latin."""
    letters = [c for c in text if unicodedata.category(c)[0] in "LM"]
    latin = sum("LATIN" in unicodedata.name(c, "") for c in letters)
    return bool(letters) and latin / len(letters) >= 0.7


def clean(articles):
    """Add clean title, clean excerpt and a reason to each article. reason None means: use it."""
    last_kept = {}
    result = []
    for row in sorted(articles, key=lambda a: (a["published"] or a["first_seen"], a["url"])):
        title = clean_title(row["title"])
        excerpt = FEED_FOOTER.sub("", clean_text(row["excerpt"]))
        when = datetime.fromisoformat(row["published"] or row["first_seen"])
        key = (row["source"], title.lower())
        if not title:
            reason = "no title"
        elif not is_english(title):
            reason = "not English"
        elif ROUTINE.search(title):
            reason = "routine"
        elif key in last_kept and when - last_kept[key] <= REPEAT_WINDOW:
            reason = "repeat"
        else:
            reason = None
            last_kept[key] = when
        result.append({**row, "title": title, "excerpt": excerpt if is_english(excerpt) else "", "reason": reason})
    return result
