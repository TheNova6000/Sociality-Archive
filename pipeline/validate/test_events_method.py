"""Experiment 003. Choose settings on dev, then score once on test. See prereg-003-events.md."""
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
from sklearn.cluster import AgglomerativeClustering
from sklearn.feature_extraction.text import CountVectorizer

ROOT = Path(__file__).parents[2]
sys.path[:0] = [str(ROOT / "pipeline/process"), str(Path(__file__).parent)]
import clean
import events
from scores import bcubed, pairwise

THRESHOLDS = np.arange(0.10, 0.701, 0.02)


def jaccard(texts):
    has = CountVectorizer(stop_words="english", binary=True).fit_transform(texts).astype(float)
    shared = (has @ has.T).toarray()
    size = shared.diagonal()
    table = shared / np.maximum(size[:, None] + size[None, :] - shared, 1)
    np.fill_diagonal(table, 1)
    return table


def group_jaccard(table, threshold):
    """Same one-pass idea, comparing with the average Jaccard to an event's members."""
    groups, labels = [], []
    for i in range(len(table)):
        scores = [table[i, g].mean() for g in groups]
        if scores and max(scores) >= threshold:
            labels.append(int(np.argmax(scores)))
            groups[labels[-1]].append(i)
        else:
            groups.append([i])
            labels.append(len(groups) - 1)
    return labels


def group_hierarchical(table, threshold):
    model = AgglomerativeClustering(n_clusters=None, metric="precomputed", linkage="average",
                                    distance_threshold=1 - threshold)
    return model.fit_predict(np.clip(1 - table, 0, None)).tolist()


def main():
    labels = {r["url"]: r for r in json.loads((ROOT / "pipeline/labels/events-2026-12-20.json").read_text("utf-8"))}
    db = sqlite3.connect(f"file:{(ROOT / 'data/archive.db').as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    rows = [r for r in clean.clean([dict(r) for r in db.execute("SELECT * FROM articles")]) if not r["reason"]]
    background = [r["title"] for r in rows]
    rows = [r for r in rows if r["url"] in labels]
    print(len(labels), "labelled,", len(rows), "found")

    def table(split, method, text):
        part = [r for r in rows if labels[r["url"]]["split"] == split]
        texts = [r["title"] + (" " + r["excerpt"] if text == "title+excerpt" else "") for r in part]
        truth = [labels[r["url"]]["event"] for r in part]
        if method == "jaccard":
            similar = jaccard(texts)
        elif method in ("both", "hierarchical"):
            similar = (events.similarities(background, texts, "words") +
                       events.similarities(background, texts, "letters")) / 2
        else:
            similar = events.similarities(background, texts, method)
        return similar, [r["published"] for r in part], truth, part

    def group(method, similar, times, threshold):
        if method == "jaccard":
            return group_jaccard(similar, threshold)
        if method == "hierarchical":
            return group_hierarchical(similar, threshold)
        return events.group_online(similar, times, threshold)

    for split in ("dev", "test"):
        truth = table(split, "jaccard", "title")[2]
        print(split, len(truth), "baseline B-Cubed F1 %.3f" % bcubed(truth, list(range(len(truth))))[2])
    print(f"{'method':13}{'text':15}{'cut':>5} | dev P    R    F1 | test P    R    F1   B3")
    best = {}
    for method in ("jaccard", "words", "letters", "both", "hierarchical"):
        for text in ("title", "title+excerpt"):
            similar, times, truth, _ = table("dev", method, text)
            tried = [(pairwise(truth, group(method, similar, times, t)), t) for t in THRESHOLDS]
            allowed = [x for x in tried if x[0][0] >= 0.80]
            dev, cut = max(allowed, key=lambda x: x[0][2])
            similar, times, truth, part = table("test", method, text)
            found = group(method, similar, times, cut)
            test = pairwise(truth, found)
            best[method, text] = (dev[2], cut, truth, found, part)
            print(f"{method:13}{text:15}{cut:5.2f} | " + " ".join(f"{v:.2f}" for v in dev) + " | " +
                  " ".join(f"{v:.2f}" for v in test) + f" {bcubed(truth, found)[2]:.3f}")
    chosen = max((k for k in best if k[0] != "hierarchical"), key=lambda k: best[k][0])
    print("\nCHOSEN ON DEV:", chosen, "cut %.2f" % best[chosen][1])
    _, _, truth, found, part = best[chosen]
    for name, wrong in (("WRONGLY JOINED", lambda i, j: found[i] == found[j] and truth[i] != truth[j]),
                        ("MISSED", lambda i, j: found[i] != found[j] and truth[i] == truth[j])):
        pairs = [(i, j) for i in range(len(truth)) for j in range(i + 1, len(truth)) if wrong(i, j)]
        print(f"\n{name}: {len(pairs)}")
        for i, j in pairs[:25]:
            print("  ", part[i]["title"][:75], " <> ", part[j]["title"][:75])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
