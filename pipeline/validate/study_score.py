"""What does our event score measure? Seen articles only. See does-the-score-mean-anything.md."""
import re
import sqlite3
import sys
from collections import Counter

import numpy as np
from sklearn.cluster import DBSCAN, HDBSCAN, AffinityPropagation, KMeans
from sklearn.decomposition import NMF, LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import normalize

from compare_miranda import ROOT, Lab
import clean
import events
import network
from compare_network import FULL

rng = np.random.default_rng(0)
lab = Lab()
n = len(lab.rows)
truth = np.unique(lab.truth, return_inverse=True)[1]
story = np.unique([str(g) for g in lab.groups], return_inverse=True)[1]
I, J = np.triu_indices(n, 1)
SAME = truth[I] == truth[J]
GAP = np.abs(lab.hours[I] - lab.hours[J])
CUTS = np.arange(0.10, 0.70, 0.02)


def count(found, keep=None):
    """Right, wrong and missed pairs per story."""
    found = np.asarray(found)
    joined = found[I] == found[J]
    ok = np.ones(len(I), bool) if keep is None else keep
    k = story.max() + 1
    return np.stack([np.bincount(story[I[m & ok]], minlength=k) for m in (SAME & joined, ~SAME & joined, SAME & ~joined)], 1)


def prf(c):
    c = np.asarray(c, float)
    right, wrong, missed = c[..., 0], c[..., 1], c[..., 2]
    return right / np.maximum(right + wrong, 1), right / np.maximum(right + missed, 1), 2 * right / np.maximum(2 * right + wrong + missed, 1)


def line(name, found):
    p, r, f = prf(count(found).sum(0))
    print(f"  {name:46} P {p:.2f}  R {r:.2f}  F1 {f:.3f}", flush=True)


def tune(make, settings):
    """Best F1 with precision of at least 0.80, on all articles. Returns all tries too."""
    tries = [(s, count(make(s))) for s in settings]
    good = [(prf(c.sum(0)), s) for s, c in tries if prf(c.sum(0))[0] >= 0.80]
    return (max(good, key=lambda g: g[0][2]) if good else None), tries


score = network.pair_scores([lab.tables[c] for c in FULL], lab.hours, "exp", 48)
plain = network.pair_scores([lab.tables[c] for c in FULL], lab.hours, width=None)
ours = np.array(network.linked(score, 0.30))

print(f"{n} articles, {truth.max() + 1} events, {SAME.sum()} true pairs among {len(I)}")
print("\n1. Is it luck?")
line("ours", ours)
fs = [prf(count(rng.permutation(ours)).sum(0))[2] for _ in range(500)]
print(f"  our groups, articles shuffled (500 times)      F1 {np.mean(fs):.3f}, highest {max(fs):.3f}")
for h in (0.25, 1, 3):
    line(f"same event if published within {h} h", np.unique(np.floor(lab.hours / h), return_inverse=True)[1])
line("everything in one event", np.zeros(n))

print("\n3. Events or only topics? Chance that a true pair scores above a false pair (0.5 = coin toss)")
in_story = ~SAME & (story[I] == story[J])
near = ~SAME & (GAP <= 72)
best_false = np.full(n, -1.0)
clues = {**{c: lab.tables[c] for c in FULL}, "svd": lab.tables["svd"], "average of four": plain, "average x time": score,
         "time alone": -np.abs(lab.hours[:, None] - lab.hours[None, :])}
print(f"  {'':18}{'unrelated':>12}{'same story':>12}   ({in_story.sum()} same-story false pairs)")
for name, table in clues.items():
    v = np.nan_to_num(table[I, J], nan=np.nanmin(table))
    known = ~np.isnan(table[I, J])
    a = roc_auc_score(SAME[(SAME | (near & ~in_story)) & known], v[(SAME | (near & ~in_story)) & known])
    b = roc_auc_score(SAME[(SAME | in_story) & known], v[(SAME | in_story) & known])
    print(f"  {name:18}{a:12.3f}{b:12.3f}")

print("\n4. The two steps alone")
partner = np.array([(truth == truth[i]).sum() > 1 for i in range(n)])
for name in ("headline", "text", "average of four", "average x time"):
    t = np.nan_to_num(clues[name].copy(), nan=0.0)
    np.fill_diagonal(t, -1)
    nearest, top = t.argmax(1), t.max(1)
    right = truth[nearest[partner]] == truth[partner]
    print(f"  {name:18} picks a true partner first: {right.mean():.0%} of {partner.sum()};  "
          f"knows whether a partner exists: AUC {roc_auc_score(partner, top):.3f}")
t = score.copy()
np.fill_diagonal(t, -1)
tops = t.max(1)
for c in (0.2, 0.3, 0.4):
    print(f"    cut {c}: {np.mean(tops[partner] >= c):.0%} with a partner pass, {np.mean(tops[~partner] >= c):.0%} of single articles pass wrongly")

print("\n4b. Upper limit: each story gets its own perfect cut-off")
perfect, start = np.zeros(n, int), 0
for s in np.unique(story):
    at = np.flatnonzero(story == s)
    inside = score[np.ix_(at, at)]
    options = [np.array(network.linked(inside, c)) for c in np.arange(0.02, 1.0, 0.02)]

    def gain(g):
        a, b = np.triu_indices(len(at), 1)
        s_, j_ = truth[at][a] == truth[at][b], g[a] == g[b]
        return 2 * (s_ & j_).sum() - (j_ & ~s_).sum() - (s_ & ~j_).sum()
    g = max(options, key=gain)
    perfect[at] = g + start
    start += g.max() + 1
line("perfect cut-off per story (cheating)", perfect)

print("\n5. Does it read meaning? Headline edited so that it is a different event")
db = sqlite3.connect(f"file:{(ROOT / 'data/archive.db').as_posix()}?mode=ro", uri=True)
db.row_factory = sqlite3.Row
background = [r["title"] for r in clean.clean([dict(r) for r in db.execute("SELECT * FROM articles")]) if not r["reason"]]
db.close()
titles = [r["title"] for r in lab.rows]
PLACES = ("Hyderabad", "Warangal", "Karimnagar", "Nizamabad", "Khammam", "Cyberabad", "Mulugu", "Kothagudem")
OPPOSITE = {"arrested": "released", "wins": "loses", "win": "lose", "beat": "lose to", "dies": "survives", "killed": "rescued",
            "seized": "returned", "inaugurated": "demolished", "held": "freed", "launches": "scraps", "demands": "rejects",
            "condemns": "praises", "injured": "unhurt", "approves": "rejects", "begins": "ends", "begin": "end"}


def place(t):
    for p in PLACES:
        if p in t:
            return t.replace(p, PLACES[(PLACES.index(p) + 1) % len(PLACES)])
    return t


def number(t):
    return re.sub(r"\d+", lambda m: str(int(m.group()) + 7), t, count=1)


def outcome(t):
    return re.sub(r"\b(" + "|".join(OPPOSITE) + r")\b", lambda m: OPPOSITE[m.group()], t, count=1)


def title_score(a, b):
    both = a + b
    got = np.mean([events.similarities(background, both, kind) for kind in ("letters", "words")], 0)
    return got[np.arange(len(a)), np.arange(len(a)) + len(a)]


real = title_score([titles[i] for i in I[SAME]], [titles[j] for j in J[SAME]])
print(f"  real pairs, same event: middle title similarity {np.median(real):.2f}, top quarter above {np.percentile(real, 75):.2f}")
for name, edit in (("another place", place), ("another number", number), ("opposite outcome", outcome)):
    pairs = [(t, edit(t)) for t in titles if edit(t) != t]
    v = title_score([a for a, _ in pairs], [b for _, b in pairs])
    print(f"  {name:17} {len(pairs):3} headlines, similarity {np.median(v):.2f}; above the middle real pair: {np.mean(v > np.median(real)):.0%}   e.g. {pairs[0][1][:70]}")

print("\n6. Our data made easier, like the papers' data. Same method, same settings")
sizes = np.bincount(truth)[truth]


def subset(name, at):
    at = np.flatnonzero(at)
    g, s = np.array(network.linked(score[np.ix_(at, at)], 0.30)), truth[at]
    a, b = np.triu_indices(len(at), 1)
    same, joined = s[a] == s[b], g[a] == g[b]
    right, wrong, missed = (same & joined).sum(), (~same & joined).sum(), (same & ~joined).sum()
    print(f"  {name:46} {len(at):3} articles  P {right / max(right + wrong, 1):.2f}  R {right / (right + missed):.2f}  F1 {2 * right / (2 * right + wrong + missed):.3f}")


subset("all", np.ones(n, bool))
subset("no single articles", sizes > 1)
biggest = {s: Counter(truth[story == s]).most_common(1)[0][0] for s in np.unique(story)}
one = np.array([truth[i] == biggest[story[i]] for i in range(n)])
subset("one event per story", one)
subset("both", one & (sizes > 1))
subset("only articles with text", ~np.isnan(np.diag(lab.tables["text"])))
missed = SAME & (ours[I] != ours[J])
no_text = np.isnan(lab.tables["text"][I, J])
for name, where in (("within 12 h", GAP <= 12), ("12 to 24 h", (GAP > 12) & (GAP <= 24)), ("over 24 h", GAP > 24),
                    ("both have text", ~no_text), ("text missing", no_text)):
    print(f"    true pairs {name:15} {(SAME & where).sum():3}, missed {(missed & where).sum() / max((SAME & where).sum(), 1):.0%}")

print("\n7. Other methods, each at its best setting")
every = {}


def trial(name, make, settings):
    best, tries = tune(make, settings)
    every[name] = tries
    if best:
        (p, r, f), s = best
        print(f"  {name:46} P {p:.2f}  R {r:.2f}  F1 {f:.3f}   at {np.round(s, 2)}", flush=True)
    else:
        top = max(tries, key=lambda t: prf(t[1].sum(0))[2])
        p, r, f = prf(top[1].sum(0))
        print(f"  {name:46} never reaches precision 0.80; best F1 {f:.3f} (P {p:.2f})", flush=True)


def singles(labels):
    """Articles the method calls 'noise' become events of their own."""
    labels = np.array(labels)
    labels[labels < 0] = np.arange((labels < 0).sum()) + labels.max() + 1
    return labels


far = np.clip(1 - score, 0, 1)
np.fill_diagonal(far, 0)
for how in ("average", "single", "complete"):
    trial(f"{how} link, x time", lambda c: network.linked(score, c, how), CUTS)
trial("average link, no time", lambda c: network.linked(plain, c), CUTS)
for name in FULL:
    alone = network.pair_scores([lab.tables[name]], lab.hours, "exp", 48)
    trial(f"average link, {name} x time", lambda c: network.linked(alone, c), CUTS)
trial("DBSCAN", lambda s: singles(DBSCAN(eps=1 - s[0], min_samples=s[1], metric="precomputed").fit_predict(far)),
      [(c, m) for c in CUTS for m in (2, 3)])
trial("HDBSCAN", lambda m: singles(HDBSCAN(min_cluster_size=2, min_samples=m, metric="precomputed", copy=True).fit_predict(far)), (1, 2, 3))
trial("affinity propagation", lambda p: AffinityPropagation(affinity="precomputed", preference=p, random_state=0, max_iter=400).fit_predict(score),
      np.arange(0.1, 0.9, 0.1))


def mutual(s):
    """Link two articles only if each is among the other's k closest."""
    c, k = s
    t = score.copy()
    np.fill_diagonal(t, -1)
    rank = (-t).argsort(1).argsort(1)
    keep = np.where((rank < k) & (rank.T < k), score, 0)
    np.fill_diagonal(keep, 1)
    return network.linked(keep, c, "single")


trial("mutual nearest neighbours", mutual, [(c, int(k)) for c in CUTS for k in (1, 2, 3)])
texts = [f"{r['title']} {r['excerpt']}" for r in lab.rows]
counts = CountVectorizer(stop_words="english").fit(background + texts)
M = counts.transform(texts).toarray().astype(float)
seen = np.asarray((counts.transform(background) > 0).sum(0)).ravel()
idf = np.log(1 + (len(background) - seen + 0.5) / (seen + 0.5))
size = M.sum(1, keepdims=True)
weight = M * 2.2 / (M + 1.2 * (0.25 + 0.75 * size / size.mean()))
bm = (weight * idf) @ (M > 0).T
bm = bm / np.sqrt(np.outer(np.diag(bm), np.diag(bm)))
gap = np.abs(lab.hours[:, None] - lab.hours[None, :])
trial("BM25 on headline+excerpt, x time", lambda c: network.linked((bm + bm.T) / 2 * np.exp(-gap / 48), c), CUTS)
B = counts.transform(background + texts)
for name, model in (("LDA, 50 topics, x time", LatentDirichletAllocation(50, random_state=0, max_iter=15)),
                    ("NMF, 50 topics, x time", NMF(50, random_state=0, max_iter=300))):
    topics = normalize(model.fit(B).transform(counts.transform(texts)))
    t = topics @ topics.T * np.exp(-gap / 48)
    trial(name, lambda c: network.linked(t, c), np.arange(0.1, 1.0, 0.03))
W = normalize(M * idf)
k = truth.max() + 1
line("k-means TOLD the right number of events", KMeans(k, n_init=3, random_state=0).fit_predict(W))

print("\n2. Best of many tries? Choose on half the stories, score on the other half, 500 times")
flat = [(name, s, c) for name, tries in every.items() for s, c in tries]
C = np.stack([c for *_, c in flat])
look, real_, picked = [], [], Counter()
fixed = next(i for i, (name, s, _) in enumerate(flat) if name == "average link, x time" and abs(s - 0.30) < 1e-6)
locked = []
for _ in range(500):
    half = rng.random(C.shape[1]) < 0.5
    p, _, f = prf(C[:, half].sum(1))
    f = np.where(p >= 0.80, f, -1)
    b = int(f.argmax())
    look.append(f[b])
    real_.append(prf(C[b][~half].sum(0)))
    locked.append(prf(C[fixed][~half].sum(0)))
    picked[flat[b][0]] += 1
real_, locked = np.array(real_), np.array(locked)
print(f"  {len(flat)} versions. Looked like F1 {np.mean(look):.3f}; on unseen stories F1 {real_[:, 2].mean():.3f}, precision {real_[:, 0].mean():.2f}")
print(f"  our locked version on the same halves: F1 {locked[:, 2].mean():.3f}; middle 95% {np.percentile(locked[:, 2], 2.5):.2f} to {np.percentile(locked[:, 2], 97.5):.2f}")
print("  winners:", ", ".join(f"{a} {b / 5:.0f}%" for a, b in picked.most_common(6)))
