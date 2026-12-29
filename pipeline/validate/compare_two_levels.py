"""Story first, then events inside it. Articles already seen: for CHOOSING, not proof. See deep-dive-miranda.md."""
import sys

import numpy as np

from compare_miranda import Lab
import network
from compare_network import FULL, counts, f1
from scores import pairwise


def centred(table):
    """Cosine after taking away the story's average article: what is left is what makes each article different."""
    rows = table.mean(1, keepdims=True)
    inner = table - rows - rows.T + table.mean()
    size = np.sqrt(np.clip(np.diag(inner), 1e-9, None))
    return inner / np.outer(size, size)


def split(score, stories, cut, strength, how):
    """Group inside each story. Wide stories (3 or more articles) need a stricter look."""
    out, start = np.zeros(len(score), int), 0
    stories = np.array(stories)
    for s in np.unique(stories):
        at = np.flatnonzero(stories == s)
        inside = score[np.ix_(at, at)]
        if len(at) >= 3:
            if how == "stricter":   # a story whose articles are all alike gets a higher cut-off
                average = inside[~np.eye(len(at), dtype=bool)].mean()
                inside = inside - strength * average
            else:
                inside = (1 - strength) * inside + strength * centred(inside)
        found = np.array(network.linked(inside, cut))
        out[at] = found + start
        start += found.max() + 1
    return out.tolist()


def main():
    lab = Lab()
    tables = [lab.tables[c] for c in FULL]
    score = network.pair_scores(tables, lab.hours, "exp", 48)
    plain = network.pair_scores(tables, lab.hours, width=None)
    cuts = np.arange(0.04, 0.60, 0.02)

    def best(make):
        good = [(*pairwise(lab.truth, g), float(c), g) for c in cuts for g in [make(c)]]
        good = [t for t in good if t[0] >= 0.80]
        return max(good, key=lambda t: t[2]) if good else None

    one = best(lambda c: network.linked(score, c))
    print(f"one level (012's recipe)              cut {one[3]:.2f}  P {one[0]:.2f}  R {one[1]:.2f}  F1 {one[2]:.3f}", flush=True)
    results = []
    for wide in (0.15, 0.20, 0.25, 0.30):
        stories = network.linked(plain, wide)
        p, r, f = pairwise(list(map(str, lab.groups)), stories)
        print(f"\nstories at cut {wide:.2f}: {len(set(stories))} found, against story labels P {p:.2f}  R {r:.2f}  F1 {f:.2f}")
        for how in ("stricter", "centred"):
            for strength in (0.0, 0.25, 0.5) if how == "stricter" else (0.25, 0.5):
                b = best(lambda c: split(score, stories, c, strength, how))
                if b:
                    results.append((b[2], f"{wide:.2f} {how} {strength}", b))
                    print(f"  {how} {strength:4}   cut {b[3]:.2f}  P {b[0]:.2f}  R {b[1]:.2f}  F1 {b[2]:.3f}", flush=True)
                else:
                    print(f"  {how} {strength:4}   never reaches precision 0.80", flush=True)
    top = max(results, key=lambda t: t[0])
    base, mine = counts(lab, one[4]), counts(lab, top[2][4])
    pick = np.random.default_rng(0).integers(0, len(base), (5000, len(base)))
    a, b = f1(mine[pick].sum(1)), f1(base[pick].sum(1))
    print(f"\nbest two-level ({top[1]}) beats one level in {np.mean(a > b):.0%} of 5,000 resamples, equal in {np.mean(a == b):.0%}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
