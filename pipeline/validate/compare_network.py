"""Third round: one by one, or the whole window at once? For CHOOSING, not proof. See deep-dive-miranda.md."""
import sys

import numpy as np

from compare_miranda import Lab  # also makes the process folder importable
import network
from scores import pairwise

FULL = ("headline", "title words", "text", "names")


def counts(lab, found):
    """Right, wrong and missed pairs for each story, so that whole stories can be resampled."""
    story = {s: k for k, s in enumerate(dict.fromkeys(map(str, lab.groups)))}
    out = np.zeros((len(story), 3))
    for i in range(len(found)):
        for j in range(i):
            same, joined = lab.truth[i] == lab.truth[j], found[i] == found[j]
            if same or joined:
                out[story[str(lab.groups[i])], 0 if same and joined else 1 if joined else 2] += 1
    return out


def f1(c):
    return 2 * c[..., 0] / np.maximum(2 * c[..., 0] + c[..., 1] + c[..., 2], 1)


def main():
    lab = Lab()
    rows = {}

    def sweep(name, make, cuts=np.arange(0.10, 0.70, 0.02)):
        tried = []
        for cut in cuts:
            found = make(cut)
            tried.append((*pairwise(lab.truth, found), float(cut), found))
        good = [t for t in tried if t[0] >= 0.80]
        if not good:
            print(f"{name:44} never reaches precision 0.80", flush=True)
            return
        best = max(good, key=lambda t: t[2])
        k = tried.index(best)
        near = " ".join(f"{t[0]:.2f}/{t[2]:.2f}" for t in tried[max(0, k - 1):k + 2])
        print(f"{name:44} cut {best[3]:.2f}  P {best[0]:.2f}  R {best[1]:.2f}  F1 {best[2]:.3f}   P/F1 around it: {near}", flush=True)
        rows[name] = best

    tables = [lab.tables[c] for c in FULL]
    online = lab.fixed(FULL, True, shape="gauss", width=36)
    print(f"{'one by one, gauss 36 h (best so far)':44} cut {online[3]:.2f}  P {online[0]:.2f}  R {online[1]:.2f}  F1 {online[2]:.3f}")
    for shape, width in (("gauss", None), ("gauss", 24), ("gauss", 36), ("gauss", 48), ("gauss", 72), ("exp", 24), ("exp", 48), ("exp", 72)):
        score = network.pair_scores(tables, lab.hours, shape, width)
        name = f"{shape} {width} h" if width else "no time"
        sweep(f"average link, {name}", lambda c: network.linked(score, c))
        if (shape, width) == ("gauss", 36):
            sweep("single link, gauss 36 h", lambda c: network.linked(score, c, "single"))
            sweep("complete link, gauss 36 h", lambda c: network.linked(score, c, "complete"))
            sweep("one by one, then second look, gauss 36 h", lambda c: network.rejoin(online[4], score, c))
    for out in FULL:
        score = network.pair_scores([lab.tables[c] for c in FULL if c != out], lab.hours, "gauss", 36)
        sweep(f"average link, gauss 36 h, without {out}", lambda c: network.linked(score, c))

    print("\nIs it luck? Whole stories resampled 5,000 times, against one by one")
    draw = np.random.default_rng(0)
    base = counts(lab, online[4])
    pick = draw.integers(0, len(base), (5000, len(base)))
    for name, best in sorted(rows.items(), key=lambda x: -x[1][2])[:4]:
        mine = counts(lab, best[4])
        a, b = f1(mine[pick].sum(1)), f1(base[pick].sum(1))
        low, high = np.percentile(a, [2.5, 97.5])
        print(f"{name:44} F1 95% range {low:.2f} to {high:.2f}; better than one by one in {np.mean(a > b):.0%}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
