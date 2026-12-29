# C18. Lumbermark's tree as a proposer, with the number of groups chosen without labels (research card, 2026-12-22 22:18)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Tag: [experiment]. Components: **proposer** (C2) and **number of groups**. Follows the draft [C16](C16-tree-builder-for-shapes.md) and error E40 (13 sets that no proposer solves).

## Sources and how each was read
| Source | How read |
|---|---|
| Gagolewski 2026, "Lumbermark", arXiv 2604.07143v2 | [passages: §2 on trees, §3.1 Algorithm 1, §3.2, §3.3, §3.5, §4.2 with Table 2, conclusion] |
| genieclust source, `c_genie.h` and `c_gini_disjoint_sets.h` (AGPL-3) | [passages, through page summaries]. For the idea only; no code copied |
| Card [C17](C17-many-methods-one-judge.md), for DBCV, near-neighbour Dunn, silhouette | [read earlier, see there] |
| genieclust and lumbermark package pages | [search summary]: k is a required input in both |

Web searches (2, 22:18) for a rule that picks k for these trees: **not found**. That is "not found in two searches", not "does not exist".

## 1. Same component elsewhere: how Lumbermark works
1. Join the points by the shortest possible tree. Distances are first stretched in thin regions (each distance is at least the distance to the point's M-th neighbour).
2. Ignore the tree's leaves for now, because they are often stray points.
3. Cut the longest edge that leaves at least s points on both sides, where s = f × n / (groups after this cut). Repeat until k groups.

Its author recommends M = 5 and f = .25. **Each cut only splits an existing group, so the answers are nested: they are levels.** That serves our core question as well as the score.

## 2. Different components for the same job
| Way | Known result, told k, 61 sets (Table 2) | For us |
|---|---|---|
| **Lumbermark f .25, M 5** | 41 solved, mean .89 | Best in the table, short to write |
| Genie G .3, M 5 | 38, mean .88 | Close to Lumbermark by its author's own argument; later, if they fail on different sets |
| Ways to choose k | none published for this tree that we found | (gap) the cut that sticks out most; or an index over the cuts: DBCV, near-neighbour Dunn, silhouette |

## 3. Proven implementations
On our 32 development sets the published Lumbermark answers, told k, solve 22 (A12). So the tree holds more than H, G and K together (19). **Nobody we found has shown that k can be chosen for it.**

## 4. The check question: is this the right piece?
Yes for the 13 sets nobody solves, *if* the number of groups can be chosen. That "if" is what EX2 tests.

**What we expect to go wrong**
- The gap rule finds the most obvious level, not the one the labels use. On sets with groups inside groups it may stop too early.
- An index over cuts repeats the judge's known fault: too few groups (E41).
- It always finds some cut, so it will find groups in empty data too.

**A warning for the final test:** the author chose f = .25 and M = 5 using the whole battery, our 29 held-out sets included. So a held-out result with these settings will be a little optimistic. This must be said next to it.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| A12 | Published Lumbermark answers, told k, 32 sets | 22 solved with f .25, M 5 | The tree is worth having |
| EX2 | Our Lumbermark, k chosen by gap, dbcv, dunn or sil | 15, 8, 11, 9 of 32 (always-H 14); told k 22; best k 23; same as published on 31 of 32 | The tree works. Choosing k is the open part. dunn always says 2; gap sometimes points far down the tree |
| EX4 | Levels on made-up rings, bars and round groups | Holds every true level as nested cuts, 140 of 140 sets | The nesting claimed in section 1 is real and useful |
