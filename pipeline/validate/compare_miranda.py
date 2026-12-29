"""Take the Miranda method apart on articles already seen: for CHOOSING, not proof. See deep-dive-miranda.md."""
import json
import re
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler, normalize

ROOT = Path(__file__).parents[2]
sys.path[:0] = [str(ROOT / "pipeline/process"), str(ROOT / "pipeline/collect"), str(Path(__file__).parent)]
import bundles
import clean
import discover
import events
import stream
import textdata
from scores import bcubed, pairwise

FOLDS = 5
NAMES = ("headline", "title words", "text", "names", "svd")
FLAGS = ("number conflict", "place conflict", "same paper")


def prepare(labels):
    """Labelled articles in time order, and a table per clue. Word rarity comes from every article we have."""
    db = sqlite3.connect(f"file:{(ROOT / 'data/archive.db').as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    everything = [r for r in clean.clean([dict(r) for r in db.execute("SELECT * FROM articles")]) if not r["reason"]]
    db.close()
    rows = [r for r in everything if r["url"] in labels]
    titles = [r["title"] for r in rows]
    background = [r["title"] for r in everything]
    features = textdata.load(r["url"] for r in everything)
    urls = list(features)
    at = {u: i for i, u in enumerate(urls)}
    where = np.array([at.get(r["url"], -1) for r in rows])

    def from_text(part):
        big = textdata.cosine_table([features[u] for u in urls], part)
        table = big[np.ix_(where, where)]
        table[where < 0, :] = np.nan
        table[:, where < 0] = np.nan
        return table

    words = events.make_vectorizer("words").fit(background)
    reduced = TruncatedSVD(100, random_state=0).fit(words.transform(background)).transform(words.transform(titles))
    reduced = normalize(reduced)
    tables = {"headline": events.similarities(background, [f"{r['title']} {r['excerpt']}" for r in rows], "letters"),
              "title words": events.similarities(background, titles, "words"),
              "text": from_text("words"), "names": from_text("names"), "svd": reduced @ reduced.T}
    places = [{p.lower() for p in discover.PLACES.findall(t)} - {"telangana"} for t in titles]
    n = len(rows)
    flags = {"number conflict": [[bundles.numbers_conflict(a, b) for b in titles] for a in titles],
             "place conflict": [[bool(places[i] - places[j]) and bool(places[j] - places[i]) for j in range(n)] for i in range(n)],
             "same paper": [[a["source"] == b["source"] for b in rows] for a in rows]}
    flags = {k: np.array(v, dtype=float) for k, v in flags.items()}
    hours = np.array([datetime.fromisoformat(r["published"]).timestamp() / 3600 for r in rows])
    return rows, {k: v.astype(np.float64) for k, v in tables.items()}, flags, hours


def stories(cosine, times, truth):
    """Loose groups, so that related events fall in the same part of the 5-way split."""
    loose = events.group_online(cosine, times, 0.25)
    parent = {}

    def root(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x

    for a, b in zip(loose, truth):
        parent[root(("loose", a))] = root(("event", b))
    return [root(("event", b)) for b in truth]


def split(groups, seed):
    """Give each story to one of 5 parts, biggest first, always to the emptiest part."""
    names, sizes = np.unique([str(g) for g in groups], return_counts=True)
    order = np.lexsort((np.random.default_rng(seed).random(len(names)), -sizes))
    load, part = np.zeros(FOLDS), {}
    for k in order:
        part[names[k]] = int(load.argmin())
        load[part[names[k]]] += sizes[k]
    return np.array([part[str(g)] for g in groups])


def new_model(strength=1.0):
    """A small strength keeps the weights small, which is safer with few examples."""
    return make_pipeline(StandardScaler(), LogisticRegression(C=strength, max_iter=2000))


class Lab:
    def __init__(self):
        key = json.loads((ROOT / "pipeline/labels/events-2026-12-20.json").read_text("utf-8"))
        labels = {r["url"]: r["event"] for r in key}
        self.rows, self.tables, self.flags, self.hours = prepare(labels)
        self.truth = [labels[r["url"]] for r in self.rows]
        self.groups = stories(self.tables["headline"], [r["published"] for r in self.rows], self.truth)

    def events(self, clues, flags=(), **options):
        return stream.Events([self.tables[c] for c in clues], self.hours, [self.flags[f] for f in flags], **options)

    def best(self, make, score, cuts):
        """The cut-off with the best F1 among those with precision of at least 0.80."""
        best = None
        for cut in cuts:
            found = stream.group(make(), score, cut)
            p, r, f = pairwise(self.truth, found)
            if p >= 0.80 and (best is None or f > best[2]):
                best = p, r, f, float(cut), found
        return best

    def learned(self, clues, flags=(), times=(0, 1, 2), second=False, seed=0, multiply=False, strength=1.0, **options):
        """Cross-fitted: the model that judges an article never saw its story.
        multiply: use cosine x closeness as the clue, so that time can cancel a match instead of only adding to it."""
        k = len(clues)
        keep = [*range(k), *(k + c for c, name in enumerate(clues) if np.isnan(self.tables[name]).any()),
                *(2 * k + t for t in times), *(2 * k + 3 + f for f in range(len(flags)))]

        def pick(c):
            return np.column_stack([c[:, :k] * c[:, [2 * k]], c[:, keep]]) if multiply else c[:, keep]

        pairs, starts = stream.lessons(self.events(clues, flags, **options), self.truth)
        part = split(self.groups, seed)
        fit = []
        for fold in range(FOLDS):
            use = [(pick(c[None])[0], y) for i, c, y in pairs if part[i] != fold]
            rank = new_model(strength).fit(np.array([c for c, _ in use]), [y for _, y in use])
            merge = None
            if second:
                use = [(pick(c[None])[0], y) for i, c, y in starts if part[i] != fold]
                merge = new_model(strength).fit(np.array([c for c, _ in use]), [y for _, y in use])
            fit.append((rank, merge))

        def score(i, c):
            rank, merge = fit[part[i]]
            c = pick(c)
            value = rank.predict_proba(c)[:, 1]
            if second:  # the closest event by the first model; whether to join at all by the second
                chance = merge.predict_proba(c.max(0, keepdims=True))[0, 1]
                value = np.where(value == value.max(), chance, -np.inf)
            return value

        self.fit = fit
        return self.best(lambda: self.events(clues, flags, **options), score, np.arange(0.05, 0.96, 0.05))

    def fixed(self, clues, use_time, flags=(), **options):
        """Equal weights. Each flag lowers the score by the share of the event's articles it conflicts with."""
        k = len(clues)
        plain = stream.equal_weights(k, use_time)

        def score(i, c):
            return plain(i, c) * np.prod(1 - c[:, 2 * k + 3:], axis=1)

        return self.best(lambda: self.events(clues, flags, **options), score, np.arange(0.10, 0.80, 0.02))

    def show(self, name, result):
        if not result:
            print(f"{name:46} never reaches precision 0.80", flush=True)
            return
        p, r, f, cut, found = result
        print(f"{name:46} cut {cut:.2f}  P {p:.2f}  R {r:.2f}  F1 {f:.3f}  B3 {bcubed(self.truth, found)[2]:.3f}", flush=True)

    def show_seeds(self, name, seeds=5, **setup):
        """The 5-way split is random, so repeat it. The spread shows how far luck alone moves F1."""
        results = [self.learned(seed=s, **setup) for s in range(seeds)]
        good = [r for r in results if r]
        if not good:
            print(f"{name:46} never reaches precision 0.80", flush=True)
            return 0.0
        p, r, f = (np.array([g[k] for g in good]) for k in range(3))
        print(f"{name:46} P {p.mean():.2f}  R {r.mean():.2f}  F1 {f.mean():.3f}  ({f.min():.3f} to {f.max():.3f})"
              + (f"  {seeds - len(good)} of {seeds} failed" if len(good) < seeds else ""), flush=True)
        return f.mean()


def main():
    lab = Lab()
    print(len(lab.rows), "articles,", len(set(lab.truth)), "events,", len({str(g) for g in lab.groups}), "stories")
    ht = ("headline", "text")
    full = ("headline", "title words", "text", "names")
    print("\nA and B, equal weights")
    for clues in (("headline",), ("title words",), ("text",), ht, full):
        for use_time in (False, True):
            lab.show(f"{'+'.join(clues)}{' x time' if use_time else ''}", lab.fixed(clues, use_time))
    print("\nB. shape and width of time, headline+text, equal weights")
    for shape in ("gauss", "exp"):
        for width in (12, 24, 36, 48, 72, 96):
            lab.show(f"{shape} {width} h", lab.fixed(ht, True, shape=shape, width=width))
    print("\nC. learned weights (average of 5 random splits)")
    lab.show_seeds("headline+text, no time", clues=ht, times=())
    lab.show_seeds("headline+text, time", clues=ht)
    lab.show_seeds("all words, no time", clues=full, times=())
    lab.show_seeds("all words, time", clues=full)
    print("\nC. all words with time, leaving one out")
    for out in full:
        lab.show_seeds(f"without {out}", clues=tuple(c for c in full if c != out))
    for times, name in (((0,), "newest only"), ((1,), "middle only"), ((2,), "oldest only")):
        lab.show_seeds(f"time: {name}", clues=full, times=times)
    for width in (12, 48, 72):
        lab.show_seeds(f"time: gauss {width} h", clues=full, width=width)
    print("\nD. second model decides 'new event?'")
    lab.show_seeds("headline+text, time, second model", clues=ht, second=True)
    lab.show_seeds("all words, time, second model", clues=full, second=True)
    print("\nE. what an event is")
    for link in ("closest", "newest"):
        lab.show_seeds(f"all words, time, {link} article", clues=full, link=link)
    print("\nF. our additions")
    for flag in FLAGS:
        lab.show_seeds(f"+ {flag}", clues=full, flags=(flag,))
    lab.show_seeds("+ all three", clues=full, flags=FLAGS)
    lab.show_seeds("+ svd", clues=full + ("svd",))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
