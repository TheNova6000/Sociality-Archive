"""Follow-up: is one cut-off the problem, and why are later reports lost? Seen articles only."""
import contextlib
import io
import sys

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):
    import study_score as s
import network

rng = np.random.default_rng(1)
n, I, J, SAME, GAP = s.n, s.I, s.J, s.SAME, s.GAP
every, WIDE = {}, np.arange(0.02, 0.98, 0.02)


def trial(name, make, settings):
    best, tries = s.tune(make, settings)
    every[name] = tries
    if not best:
        return print(f"  {name:50} never reaches precision 0.80", flush=True)
    (p, r, f), at = best
    g = np.asarray(make(at))
    late = SAME & (GAP > 24)
    print(f"  {name:50} P {p:.2f}  R {r:.2f}  F1 {f:.3f}  late pairs found {(late & (g[I] == g[J])).sum():2} of {late.sum()}   at {np.round(at, 2)}", flush=True)


def oracle(score):
    out, start = np.zeros(n, int), 0
    for k in np.unique(s.story):
        at = np.flatnonzero(s.story == k)
        a, b = np.triu_indices(len(at), 1)
        same = s.truth[at][a] == s.truth[at][b]
        options = [np.array(network.linked(score[np.ix_(at, at)], c)) for c in np.arange(0.02, 1.0, 0.02)]
        g = max(options, key=lambda g: 2 * (same & (g[a] == g[b])).sum() - (g[a] == g[b]).sum() - (same & (g[a] != g[b])).sum())
        out[at] = g + start
        start += g.max() + 1
    return s.prf(s.count(out).sum(0))


def mixed(score):
    """The same scores, dealt out at random inside each story."""
    out = score.copy()
    for k in np.unique(s.story):
        at = np.flatnonzero(s.story == k)
        a, b = np.triu_indices(len(at), 1)
        if len(a):
            v = rng.permutation(score[at[a], at[b]])
            out[at[a], at[b]] = out[at[b], at[a]] = v
    return out


print("a. Perfect cut-off per story: how much is the cheating itself?")
print("  our scores      P %.2f R %.2f F1 %.3f" % oracle(s.score))
print("  random scores   P %.2f R %.2f F1 %.3f (average of 10)" % tuple(np.mean([oracle(mixed(s.score)) for _ in range(10)], 0)))
mid = [k for k in np.unique(s.story) if (s.story == k).sum() > 2 and len(set(s.truth[s.story == k])) > 1]
print(f"  stories with 3+ articles and 2+ events: {len(mid)}; largest stories {sorted(np.bincount(s.story))[-6:]}")

print("\nb. Easier data, with the cut-off chosen again for it")
sizes = np.bincount(s.truth)[s.truth]
big = {k: np.bincount(s.truth[s.story == k]).argmax() for k in np.unique(s.story)}
one = np.array([s.truth[i] == big[s.story[i]] for i in range(n)])
for name, keep in (("all", np.ones(n, bool)), ("no single articles", sizes > 1), ("one event per story", one), ("both", one & (sizes > 1))):
    at = np.flatnonzero(keep)
    a, b = np.triu_indices(len(at), 1)
    same, top = s.truth[at][a] == s.truth[at][b], (0,)
    for c in WIDE:
        g = np.array(network.linked(s.score[np.ix_(at, at)], c))
        joined = g[a] == g[b]
        right, p = (same & joined).sum(), (same & joined).sum() / max(joined.sum(), 1)
        f = 2 * right / (joined.sum() + same.sum())
        top = max(top, (f, p, right / same.sum(), c))
    print("  %-22s F1 %.3f  P %.2f  R %.2f  at %.2f" % (name, *top))

print("\nc. How time is used, four clues")
gap = np.abs(s.lab.hours[:, None] - s.lab.hours[None, :])
trial("no time", lambda c: network.linked(s.plain, c), WIDE)
for w in (24, 48, 96, 168):
    trial(f"fading e^(-h/{w})", lambda c: network.linked(s.plain * np.exp(-gap / w), c), WIDE)
for floor in (0.5, 0.7, 0.85):
    trial(f"fading e^(-h/48), never below {floor}", lambda c: network.linked(s.plain * np.maximum(np.exp(-gap / 48), floor), c), WIDE)

print("\nd. A cut-off that adapts to the neighbourhood")


def closest(table, k):
    t = table.copy()
    np.fill_diagonal(t, -1)
    return np.sort(t, 1)[:, -k:].mean(1)


def settle(t):
    np.fill_diagonal(t, 1)
    return t


for k in (3, 5, 10):
    r = closest(s.score, k)
    trial(f"CSLS, {k} neighbours", lambda c: network.linked(settle(np.clip(s.score - (r[:, None] + r[None, :]) / 2 + 0.3, 0, 1)), c), WIDE)
    far = 1 - s.score
    scale = np.sort(far + np.eye(n) * 9, 1)[:, k - 1]
    trial(f"local scaling, neighbour {k}", lambda c: network.linked(settle(np.exp(-far ** 2 / np.outer(scale, scale))), c), WIDE)
    rest = np.array([[0.0]])
for part in (0.25, 0.5, 0.75, 1.0):
    r = closest(s.score, 5)
    trial(f"CSLS at {part:.0%} strength, 5 neighbours", lambda c: network.linked(settle(np.clip(s.score - part * (r[:, None] + r[None, :]) / 2 + 0.3, 0, 1)), c), WIDE)

print("\ne. One clue at a time: one by one against the whole window, same fading (48 h)")
for name in s.FULL:
    b = s.lab.fixed((name,), True, shape="exp", width=48)
    print(f"  {name:12} one by one F1 {b[2]:.3f}" if b else f"  {name:12} one by one never reaches 0.80")
    alone = network.pair_scores([s.lab.tables[name]], s.lab.hours, "exp", 48)
    trial(f"{name}, whole window", lambda c: network.linked(alone, c), WIDE)

print("\nf. Chosen on half the stories, scored on the other half, 500 times (versions here only)")
flat = [(a, c) for a, tries in every.items() if "whole window" not in a for _, c in tries]
C = np.stack([c for _, c in flat])
base = [i for i, (a, _) in enumerate(flat) if a == "fading e^(-h/48)"]
groups = {a: [i for i, (b, _) in enumerate(flat) if a == b] for a in dict.fromkeys(a for a, _ in flat)}
out = {a: [] for a in groups}
for _ in range(500):
    half = rng.random(C.shape[1]) < 0.5
    p, _, f = s.prf(C[:, half].sum(1))
    f = np.where(p >= 0.80, f, -1)
    test = s.prf(C[:, ~half].sum(1))
    for a, at in groups.items():
        b = at[int(f[at].argmax())]
        out[a].append((test[2][b], test[0][b]))
ref = np.array(out["fading e^(-h/48)"])[:, 0]
for a, v in sorted(out.items(), key=lambda x: -np.mean([f for f, _ in x[1]])):
    v = np.array(v)
    print(f"  {a:42} F1 {v[:, 0].mean():.3f}  precision {v[:, 1].mean():.2f}  beats e^(-h/48) in {np.mean(v[:, 0] > ref):.0%}")

print("\ng. The 15 late pairs")
late = np.flatnonzero(SAME & (GAP > 24))
for x in late[:15]:
    print(f"  {GAP[x]:4.0f} h  before fading {s.plain[I[x], J[x]]:.2f}  after {s.score[I[x], J[x]]:.2f}  {s.titles[I[x]][:62]} | {s.titles[J[x]][:62]}")
