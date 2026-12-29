"""Compare articles using the features saved by capture.py. Articles without features give None."""
import json
import re
import sqlite3
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.feature_extraction import DictVectorizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfTransformer

ROOT = Path(__file__).parents[2]
COMMON_RUN = 5  # a run of words in this many articles of one paper is page furniture, not news


def load(urls, path=ROOT / "data/features.db"):
    """{url: features} for the given articles only, with page furniture removed."""
    db = sqlite3.connect(f"file:{Path(path).as_posix()}?mode=ro", uri=True)
    wanted = set(urls)
    seen = {}
    for source, runs in db.execute("SELECT source, runs FROM pages WHERE runs IS NOT NULL"):
        seen.setdefault(source, Counter()).update(json.loads(runs))
    out = {}
    for url, source, length, lead, words, names, runs, agency, quoted in db.execute(
            "SELECT url, source, length, lead, words, names, runs, agency, quoted FROM pages WHERE runs IS NOT NULL"):
        if url in wanted:
            out[url] = {"length": length, "lead": lead, "words": json.loads(words), "names": json.loads(names),
                        "runs": {r for r in json.loads(runs) if seen[source][r] < COMMON_RUN},
                        "agency": json.loads(agency),
                        "quoted": None if quoted is None else set(json.loads(quoted))}
    db.close()
    return out


def containment(a, b):
    """Shared runs, as a share of the shorter article."""
    return len(a & b) / min(len(a), len(b)) if a and b else 0.0


def jaccard(a, b):
    return len(a & b) / len(a | b) if a or b else 0.0


def facts(feature):
    """Names and numbers: what a report claims happened, to whom, and how many."""
    return set(feature["names"]) | {w for w in feature["words"] if re.match(r"\d", w)}


def cosine_table(features, part):
    """Cosine for 'words' or 'names' between every pair. Not a number where an article has no features."""
    have = [i for i, f in enumerate(features) if f and f[part]]
    table = np.full((len(features), len(features)), np.nan, dtype=np.float32)
    if not have:
        return table
    counts = DictVectorizer(dtype=np.float32).fit_transform(
        {w: n for w, n in features[i][part].items() if w not in ENGLISH_STOP_WORDS} for i in have)
    rows = TfidfTransformer(sublinear_tf=True).fit_transform(counts)
    table[np.ix_(have, have)] = (rows @ rows.T).toarray()
    return table


def blend(tables, weights):
    """Weighted average of cosines. A missing table is skipped for that pair, so papers without text still work."""
    total = np.zeros_like(tables[0], dtype=np.float32)
    weight = np.zeros_like(total)
    for table, w in zip(tables, weights):
        known = ~np.isnan(table)
        total[known] += w * table[known]
        weight[known] += w
    return np.divide(total, weight, out=np.zeros_like(total), where=weight > 0)
