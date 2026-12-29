"""Experiment 007. See prereg-007-drift.md."""
import sqlite3
import sys
from itertools import permutations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "pipeline/process"))
import clean
from change import drift_test
from events import make_vectorizer

TOPICS = ("school", "police", "court", "fire", "hospital", "water")

if __name__ == "__main__":
    db = sqlite3.connect(f"file:{(ROOT / 'data/archive.db').as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    rows = [r for r in clean.clean([dict(r) for r in db.execute("SELECT * FROM articles")]) if not r["reason"]]
    titles = [r["title"] for r in rows]
    vectors = make_vectorizer("words").fit_transform(titles)
    paper = {}
    for i, r in enumerate(rows):
        paper.setdefault(r["source"], []).append(i)
    papers = [v for v in paper.values() if len(v) >= 100]
    topic = {t: [i for i, x in enumerate(titles) if t in x.lower().split()] for t in TOPICS}
    print({t: len(v) for t, v in topic.items()})
    assert min(map(len, topic.values())) >= 20, "a topic has too few headlines"
    rng = np.random.default_rng(7)
    pairs = list(permutations(TOPICS, 2))
    for half in (6, 4, 3):
        alarms = noticed = 0
        for k in range(300):
            quiet = rng.choice(papers[k % len(papers)], 2 * half, replace=False)
            a, b = pairs[rng.integers(len(pairs))]
            first = rng.choice(topic[a], half, replace=False)
            second = rng.choice([i for i in topic[b] if i not in first], half, replace=False)
            alarms += drift_test(vectors[quiet].toarray(), seed=k)[1] <= 0.05
            noticed += drift_test(vectors[np.concatenate([first, second])].toarray(), seed=k)[1] <= 0.05
        print(f"{half}+{half} articles: false alarms {alarms / 3:.1f}% | changes noticed {noticed / 3:.1f}%", flush=True)
