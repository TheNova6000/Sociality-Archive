"""Experiment 006, part 1: rules on 2,000 made-up events. Part 2 is in analyse.py's output check below."""
import json
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "pipeline/process"))
from support import CAP, WEIGHTS, support


def rules():
    rng = random.Random(0)
    for _ in range(2000):
        arts = [{"owner": f"o{rng.randrange(6)}", "type": rng.choice(list(WEIGHTS))} for _ in range(rng.randint(1, 8))]
        kind = {a["owner"]: a["type"] for a in arts}
        arts = [{"owner": a["owner"], "type": kind[a["owner"]]} for a in arts]
        order = list(range(len(arts)))
        rng.shuffle(order)
        cut = rng.randint(0, len(arts))
        groups = [g for g in (order[:cut], order[cut:cut + 2]) if g] + [[i] for i in order[cut + 2:]]
        base = support(arts, groups)
        n = len(arts)
        again = support(arts + [arts[0]], groups + [[n]])
        assert (again["low"], again["high"]) == (base["low"], base["high"]), "rule 1"
        copied = support(arts + [{"owner": "new", "type": arts[groups[0][0]]["type"]}], [groups[0] + [n]] + groups[1:])
        strongest = max(WEIGHTS[arts[i]["type"]] for i in groups[0])
        assert copied["low"] <= base["low"] + 1e-12 or WEIGHTS[arts[groups[0][0]]["type"]] > strongest, "rule 2"
        fresh = support(arts + [{"owner": "new", "type": "blog"}], groups + [[n]])
        assert fresh["high"] > base["high"] or base["high"] == CAP, "rule 3"
        assert 0 <= base["low"] <= base["high"] + 1e-12 <= CAP + 1e-9, "rule 4"
        turned = support([arts[i] for i in order], [[order.index(i) for i in g] for g in groups])
        assert abs(turned["low"] - base["low"]) < 1e-12 and abs(turned["high"] - base["high"]) < 1e-12, "rule 5"
    same = [{"owner": "x", "type": "newspaper"}] * 2
    assert support(same, [[0], [1]])["high"] == WEIGHTS["newspaper"], "rule 6"
    print("rules 1 to 6: all pass on 2,000 made-up events")


def stability():
    found = json.loads((ROOT / "data/events.json").read_text("utf-8"))["events"]
    real = [e["articles"] for e in found if len(e["articles"]) > 1]

    def ranks(weights):
        return pd.Series([support(a, [[i] for i in range(len(a))], weights)["high"] for a in real]).rank()

    original, rng, scores = ranks(WEIGHTS), np.random.default_rng(0), []
    for _ in range(1000):
        moved = {k: float(np.clip(w + rng.uniform(-0.15, 0.15), 0.05, 0.95)) for k, w in WEIGHTS.items()}
        scores.append(original.corr(ranks(moved)))
    scores = np.array(scores)
    print(len(real), "events | Spearman median %.3f | share above 0.80: %.1f%%" % (np.median(scores), 100 * (scores > .8).mean()))
    print("types in these events:", sorted({a["type"] for e in real for a in e}), "| different high scores:", len(set(original)))


if __name__ == "__main__":
    rules()
    stability()
