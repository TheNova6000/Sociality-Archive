"""How does coverage of a story change over time?"""
from collections import Counter
from datetime import datetime

import numpy as np


def timeline(articles, hours=6):
    """Articles and owners in each block of hours, counted from the first article."""
    when = [datetime.fromisoformat(a["published"]) for a in articles]
    start = min(when)
    blocks = [int((t - start).total_seconds() // (hours * 3600)) for t in when]
    counts = Counter(blocks)
    return [{"from_hour": b * hours, "articles": counts[b],
             "owners": len({a["owner"] for a, x in zip(articles, blocks) if x == b})} for b in range(max(blocks) + 1)]


def drift(vectors):
    """1 - cosine between the average of the first half and of the second half."""
    half = len(vectors) // 2
    early, late = vectors[:half].mean(axis=0), vectors[half:].mean(axis=0)
    size = np.linalg.norm(early) * np.linalg.norm(late)
    return 1 - early @ late / size if size else 0.0


def drift_test(vectors, shuffles=500, seed=0):
    """p: how often shuffled order gives at least as much drift. Small p means time order matters."""
    random = np.random.default_rng(seed)
    real = drift(vectors)
    as_big = sum(drift(vectors[random.permutation(len(vectors))]) >= real - 1e-12 for _ in range(shuffles))
    return real, (as_big + 1) / (shuffles + 1)


def rising_words(vectors, names, top=5):
    """Words that grew most from the first half to the second."""
    half = len(vectors) // 2
    growth = vectors[half:].mean(axis=0) - vectors[:half].mean(axis=0)
    return [str(names[i]) for i in np.argsort(-growth)[:top] if growth[i] > 0]
