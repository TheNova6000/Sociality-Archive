"""Is the whole window really better than one by one, or only in the version we picked? Seen articles only."""
import contextlib
import io

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):
    import study_score as s
import network
import stream

CUTS = np.arange(0.06, 0.72, 0.03)
SETS = [(c,) for c in s.FULL] + [("headline", "text"), ("headline", "title words"), ("headline", "names"),
                                 ("headline", "title words", "names"), s.FULL]
rng = np.random.default_rng(2)
half = np.array([rng.random(s.story.max() + 1) < 0.5 for _ in range(200)])


def curve(make):
    """Best F1 with no precision rule, best with precision 0.80, and F1 on unseen stories."""
    C = np.stack([s.count(make(c)) for c in CUTS])
    p, _, f = s.prf(C.sum(1))
    ok = f[p >= 0.80]
    unseen = [s.prf(C[int(s.prf(C[:, h].sum(1))[2].argmax())][~h].sum(0))[2] for h in half]
    return f.max(), ok.max() if len(ok) else 0.0, np.array(unseen)


print(f"{'clues':32}{'time':>7} | best F1: one, window | with P>=0.80: one, window | unseen: one, window, window wins")
wins = [0, 0, 0]
total = 0
for clues in SETS:
    for width in (24, 48, 96):
        score = network.pair_scores([s.lab.tables[c] for c in clues], s.lab.hours, "exp", width)
        rule = stream.equal_weights(len(clues), True)
        a = curve(lambda c: stream.group(s.lab.events(clues, shape="exp", width=width), lambda i, x: rule(i, x), c))
        b = curve(lambda c: network.linked(score, c))
        total += 1
        wins = [w + (y > x) for w, x, y in zip(wins, (a[0], a[1], a[2].mean()), (b[0], b[1], b[2].mean()))]
        print(f"{'+'.join(c.replace('title words', 'title') for c in clues):32}{width:5} h | {a[0]:.3f} {b[0]:.3f} | {a[1]:.3f} {b[1]:.3f} | "
              f"{a[2].mean():.3f} {b[2].mean():.3f}  {np.mean(b[2] > a[2]):.0%}", flush=True)
print(f"window better in {wins[0]}, {wins[1]} and {wins[2]} of {total} settings")
