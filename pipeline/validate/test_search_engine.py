"""Experiment 008, correctness: the C++ engine against a brute-force version that reads every article."""
import json
import math
import random
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parents[2]
WORD = re.compile(rb"[a-z0-9\x80-\xff]+")
OPERATORS = (b"and", b"or", b"not")


def words(text):
    return WORD.findall(text.encode().lower())


def make_query(rng, pool, depth=0):
    """A random query: its text, and a function that says whether an article's word set matches."""
    kind = rng.random()
    if depth == 2 or kind < 0.35:
        word = rng.choice(pool)
        return word, lambda s: word.encode() in s
    a, has_a = make_query(rng, pool, depth + 1)
    if kind < 0.5:
        return f"NOT ({a})", lambda s: not has_a(s)
    b, has_b = make_query(rng, pool, depth + 1)
    if kind < 0.65:
        return f"({a}) OR ({b})", lambda s: has_a(s) or has_b(s)
    return f"({a}){rng.choice([' AND ', ' '])}({b})", lambda s: has_a(s) and has_b(s)


def main():
    docs = [line.split("\t") for line in (ROOT / "data/search.tsv").read_text("utf-8").split("\n")[:-1]]
    counts = []
    for _, title, excerpt in docs:
        count = Counter(words(excerpt))
        for w in words(title):
            count[w] += 2
        counts.append(count)
    sets = [set(c) for c in counts]
    lengths = [sum(c.values()) for c in counts]
    n, average = len(docs), sum(lengths) / len(docs)
    df = Counter(w for s in sets for w in s)

    # Half the queries use common words and half use any word, so that not all of them come back empty.
    rng = random.Random(8)
    plain = sorted(w.decode() for w in df if re.fullmatch(rb"[a-z0-9]+", w) and w not in OPERATORS)
    common = [w for w in plain if df[w.encode()] >= 20]
    stamps = sorted(d[0] for d in docs if d[0])
    tests = []
    for i in range(2000):
        text, matches = make_query(rng, common if i % 2 else plain)
        low, high = sorted(rng.sample(stamps, 2)) if i % 4 < 2 else ("", "")
        tests.append((text, matches, low, high))
    (ROOT / "data/queries.txt").write_text("\n".join(t[0] for t in tests) + "\n", encoding="utf-8", newline="\n")

    asked = "".join(f"10\t{low}\t{high}\t{text}\n" for text, _, low, high in tests).encode()
    program = subprocess.run([str(ROOT / "search/bin/search.exe"), str(ROOT / "data/search.tsv")],
                             input=asked, capture_output=True, check=True)
    answers = [json.loads(x) for x in program.stdout.splitlines()]
    assert len(answers) == len(tests), (len(answers), len(tests))

    wrong = empty = 0
    for (text, matches, low, high), answer in zip(tests, answers):
        ids = [i for i in range(n) if matches(sets[i]) and (not low or (docs[i][0] and low <= docs[i][0] <= high))]
        empty += not ids
        wanted = sorted({w for w in words(text) if w not in OPERATORS})
        rare = {w: math.log((n - df[w] + 0.5) / (df[w] + 0.5) + 1) for w in wanted}
        scored = []
        for i in ids:
            score = 0.0
            for w in wanted:
                f = counts[i][w]
                score += rare[w] * f * 2.2 / (f + 1.2 * (0.25 + 0.75 * lengths[i] / average)) if f else 0
            scored.append((-score, i))
        best = sorted(scored)[:10]
        hits = answer.get("hits", [])
        right = (answer.get("total") == len(ids) and [h[0] for h in hits] == [i for _, i in best]
                 and all(abs(h[1] + s) < 1e-6 for h, (s, _) in zip(hits, best)))
        if not right:
            wrong += 1
            if wrong <= 5:
                print("DIFFERENT:", text, low, high, "| ours", answer.get("total"), hits[:3], "| brute", len(ids), best[:3])
    print(f"{n} articles, {len(tests)} queries, {empty} with no match, {wrong} different answers")


if __name__ == "__main__":
    main()
