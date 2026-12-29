"""Study 013: facts first, then group. Seen articles only. See prereg-013-facts-first.md."""
import sys
from collections import Counter

import numpy as np
from sklearn.metrics import roc_auc_score

from compare_miranda import Lab
import facts
import network
import textdata

rng = np.random.default_rng(3)
lab = Lab()
n = len(lab.rows)
truth = np.unique(lab.truth, return_inverse=True)[1]
story = np.unique([str(g) for g in lab.groups], return_inverse=True)[1]
I, J = np.triu_indices(n, 1)
SAME = truth[I] == truth[J]
GAP = np.abs(lab.hours[I] - lab.hours[J])
saved = textdata.load(r["url"] for r in lab.rows)
F = [facts.extract(r, saved.get(r["url"], {}).get("names")) for r in lab.rows]

print("1. How often each fact is found")
for k in ("where", "what", "who", "numbers"):
    print(f"  {k:8} {np.mean([bool(f[k]) for f in F]):.0%}")
print(f"  when     {np.mean([f['when'] != np.datetime64(r['published'][:10]).astype(object) for f, r in zip(F, lab.rows)]):.0%} say a day other than publication")
print("  common types:", Counter(t for f in F for t in f["what"]).most_common(8))
print("  samples:")
for i in rng.choice(n, 8, replace=False):
    f = F[i]
    print(f"    {lab.rows[i]['title'][:70]:70} | where {sorted(f['where'])[:3]} what {sorted(f['what'])[:3]} who {sorted(f['who'])[:4]}")

seen = Counter(w for f in F for w in f["who"])
rare = {w: np.log(n / seen[w]) for w in seen}


def table(part, how):
    t = np.full((n, n), np.nan)
    for i in range(n):
        for j in range(i + 1, n):
            a, b = F[i][part], F[j][part]
            if a and b:
                if how == "rare":
                    shared, total = sum(rare[w] for w in a & b), sum(rare[w] for w in a | b)
                    t[i, j] = shared / total
                else:
                    t[i, j] = len(a & b) / len(a | b)
            t[j, i] = t[i, j]
    np.fill_diagonal(t, 1)
    return t


WHO, WHERE, WHAT = table("who", "rare"), table("where", "set"), table("what", "set")
days = np.array([f["when"].toordinal() for f in F], float)
DAYGAP = np.abs(days[:, None] - days[None, :])
FULL = ("headline", "title words", "text", "names")
words = network.pair_scores([lab.tables[c] for c in FULL], lab.hours, "exp", 48)
plain = network.pair_scores([lab.tables[c] for c in FULL], lab.hours, width=None)
gap = np.abs(lab.hours[:, None] - lab.hours[None, :])


def known(t):
    return np.nan_to_num(t, nan=0.0)


print("\n2. Narrowing: compare only articles that share something")
share_where, share_who, share_what = known(WHERE)[I, J] > 0, known(WHO)[I, J] > 0, known(WHAT)[I, J] > 0
for name, keep in (("share a place", share_where), ("share a name", share_who), ("share a type", share_what),
                   ("share a place or a name", share_where | share_who),
                   ("share place, name or type", share_where | share_who | share_what),
                   ("words above 0.15 (no facts)", plain[I, J] > 0.15)):
    print(f"  {name:30} true pairs kept {keep[SAME].mean():.0%} ({keep[SAME].sum()} of {SAME.sum()}), false pairs kept {keep[~SAME].mean():.1%}")

CUTS = np.arange(0.06, 0.80, 0.02)
halves = np.array([rng.random(story.max() + 1) < 0.5 for _ in range(300)])


def count(found):
    found = np.asarray(found)
    joined = found[I] == found[J]
    k = story.max() + 1
    return np.stack([np.bincount(story[I[m]], minlength=k) for m in (SAME & joined, ~SAME & joined, SAME & ~joined)], 1)


def prf(c):
    c = np.asarray(c, float)
    r, w, m = c[..., 0], c[..., 1], c[..., 2]
    return r / np.maximum(r + w, 1), r / np.maximum(r + m, 1), 2 * r / np.maximum(2 * r + w + m, 1)


results = {}


def trial(name, score):
    C = np.stack([count(network.linked(np.clip(score, 0, 1), c)) for c in CUTS])
    p, r, f = prf(C.sum(1))
    b = int(f.argmax())
    ok = f[p >= 0.80]
    unseen = np.array([prf(C[int(prf(C[:, h].sum(1))[2].argmax())][~h].sum(0))[2] for h in halves])
    results[name] = (C, unseen)
    print(f"  {name:46} best F1 {f[b]:.3f} (P {p[b]:.2f} R {r[b]:.2f})  with P>=0.80 {ok.max() if len(ok) else 0:.3f}  unseen {unseen.mean():.3f}", flush=True)


print("\n3 and 4. Grouping (average link). 'unseen' = cut-off chosen on half the stories, scored on the rest")
trial("words only (012's clues)", words)
for w in (0.25, 0.5):
    trial(f"words + {w} x shared names", words + w * known(WHO) * np.exp(-gap / 48))
    trial(f"words + {w} x (names, place, type)", words + w * (known(WHO) + known(WHERE) + known(WHAT)) / 3 * np.exp(-gap / 48))
facts_only = np.nanmean(np.stack([WHO, WHERE, WHAT]), 0)
trial("facts only (names, place, type) x time", known(facts_only) * np.exp(-gap / 48))
trial("narrowed: words, only if place or name shared", np.where(known(WHERE) + known(WHO) > 0, words, 0))
diff_place = (~np.isnan(WHERE)) & (known(WHERE) == 0)
diff_type = (~np.isnan(WHAT)) & (known(WHAT) == 0)
diff_day = DAYGAP >= 2
trial("veto: different places", np.where(diff_place, 0, words))
trial("veto: different types", np.where(diff_type, 0, words))
trial("veto: event days 2+ apart", np.where(diff_day, 0, words))
trial("veto: different places and different types", np.where(diff_place & diff_type, 0, words))
trial("time from event day, not publication", network.pair_scores([lab.tables[c] for c in FULL], days * 24, "exp", 48))

base = results["words only (012's clues)"][1]
print("\n  against words only, on the same unseen halves:")
for name, (_, u) in results.items():
    if name != "words only (012's clues)":
        print(f"    {name:46} {u.mean() - base.mean():+.3f}, better in {np.mean(u > base):.0%}")

print("\n5. Timelines: pairs more than 24 h apart (same event vs other events 24 to 96 h apart)")
late = GAP > 24
pool = late & (GAP <= 96)
print(f"  {SAME[late].sum()} late true pairs from {len(set(truth[I[SAME & late]]))} events; {(~SAME & pool).sum()} late false pairs")
for name, t in (("words, no time", plain), ("shared names (rare count more)", known(WHO)), ("shared place", known(WHERE)),
                ("shared type", known(WHAT)), ("facts together", known(facts_only)), ("words + facts", plain + known(facts_only))):
    v = t[I, J]
    m = pool | (SAME & late)
    print(f"  {name:32} AUC {roc_auc_score(SAME[m], v[m]):.3f}   true pairs with any overlap {np.mean(v[SAME & late] > 0):.0%}, false {np.mean(v[~SAME & pool] > 0):.0%}")
for x in np.flatnonzero(SAME & late)[:6]:
    i, j = I[x], J[x]
    print(f"    {lab.rows[i]['title'][:44]:44} | {lab.rows[j]['title'][:44]:44} shared names {sorted(F[i]['who'] & F[j]['who'])[:4]} places {sorted(F[i]['where'] & F[j]['where'])}")
