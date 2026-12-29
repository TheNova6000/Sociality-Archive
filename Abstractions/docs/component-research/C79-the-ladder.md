# C79. The ladder: how hard can it get? (EX36)
Opened 2026-12-25. The owner: *"from research where do our system actually sit? easy abstaction? can we test one by one easy medium hard and more and document all the test cases data in the new folder and also older onces so we can make report with new data not mixing with older information"*, and a folder `Abstractor` in the project's main folder for friends. No language model.

## Sources [abstracts]
repliclust 2303.14301 and HAWKS 2102.06940 (difficulty set by overlap, shape, size), ClusBench 2606.10673, Peel and Schaub 2009.07525 (a hierarchy has limits of its own), Dreveton 2306.00833 (joining bottom-up reaches middle levels where cutting top-down does not).

## What we learned and what it changes
| We learned | Change |
|---|---|
| EX35 carries over, one run, no known difficulty | six steps with known difficulty, 40 sets each, numbers and words |
| tree F was not compared with the tree without the luck test | the full Ward tree stands beside it |
| finest groups too many | share of pieces is reported |

## Plan, marks, predictions, pre-mortem
All fixed in [`Abstractor/tests-new/PLAN.md`](../../../Abstractor/tests-new/PLAN.md) of the main folder before the run: a step is passed if 80% of 40 sets show every known level with F .90.
**Predictions** (climbed, numbers and words): nothing 95 and 90%, easy 100 and 95, medium 95 and 85, hard 75 and 50, very hard 5 and 0, not a tree 0 and 0.
**Pre-mortem:** made-up texts are cleaner than real ones; the luck test may stop before small groups.
*Seen before the run:* two sets per step while checking the program (seed 77): numbers fell already on medium, words on hard. Nothing was changed after it; the real run has another seed.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| **EX36** (2026-12-25 13:27) | where does it sit | numbers: easy passed, medium 14 of 40; words: medium passed, hard 1 of 40; nothing passed in both | the place: medium |

## Result of EX36 (one run; `results/ex36/tables.md`)
**Numbers**

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

| Step | Climbed | Passed (80%) | Fit of each level, coarse to fine | Full tree without the luck test | Pieces | Rand, finest: Abstractor | k-means | HDBSCAN |
|---|---|---|---|---|---|---|---|---|
| 0 nothing | 40 of 40 | **yes** | - | - | - | - | - | - |
| 1 easy | 40 of 40 | **yes** | 1.00 | 1.00 | 0% | 1.00 | 1.00 | 0.96 |
| 2 medium | 14 of 40 | no | 1.00, 0.84 | 1.00, 0.99 | 0% | 0.74 | 0.39 | 0.41 |
| 3 hard | 0 of 40 | no | 1.00, 1.00, 0.54 | 1.00, 1.00, 0.94 | 0% | 0.46 | 0.22 | 0.31 |
| 4 very hard | 0 of 40 | no | 1.00, 0.72, 0.36 | 1.00, 0.88, 0.53 | 0% | 0.24 | 0.12 | 0.13 |
| 5 not a tree | 0 of 40 | no | 0.50, 0.58 | 0.69, 0.74 | 37% | 0.21 | 0.31 | 0.30 |

**Words**

| Step | Climbed | Passed (80%) | Fit of each level, coarse to fine | Full tree without the luck test | Pieces | Rand, finest: Abstractor | k-means | HDBSCAN |
|---|---|---|---|---|---|---|---|---|
| 0 nothing | 38 of 40 | **yes** | - | - | - | - | - | - |
| 1 easy | 40 of 40 | **yes** | 1.00 | 1.00 | 2% | 0.99 | 1.00 | 1.00 |
| 2 medium | 40 of 40 | **yes** | 1.00, 1.00 | 1.00, 1.00 | 7% | 0.98 | 1.00 | 0.61 |
| 3 hard | 1 of 40 | no | 1.00, 1.00, 0.72 | 1.00, 1.00, 0.87 | 13% | 0.59 | 0.43 | 0.16 |
| 4 very hard | 0 of 40 | no | 1.00, 0.97, 0.54 | 1.00, 0.97, 0.65 | 18% | 0.45 | 0.24 | 0.16 |
| 5 not a tree | 0 of 40 | no | 0.69, 0.68 | 0.69, 0.68 | 91% | 0.23 | 0.47 | 0.02 |

**Real data**

| Data | Items | Known groups | Fit of each level | Full tree | Nearest neighbour of the same group | Pieces | Rand, finest: Abstractor | k-means | HDBSCAN |
|---|---|---|---|---|---|---|---|---|---|
| iris | 150 | 3 | 0.77 | 0.77 | 85% | 0% | 0.54 | 0.55 | 0.54 |
| wine | 178 | 3 | 0.92 | 0.92 | 94% | 0% | 0.77 | 0.88 | 0.57 |
| breast cancer | 569 | 2 | 0.90 | 0.90 | 95% | 50% | 0.60 | 0.69 | 0.37 |
| python library | 500 | 15, 35 | 0.48, 0.46 | 0.54, 0.55 | 68% | 90% | 0.03 | 0.13 | 0.04 |

1. **The place is medium:** two levels in words, one level in numbers.
2. **On hard the upper levels are found (1.00); only the finest is lost.** In numbers the full tree still holds it (.94) and the luck test throws it away (.54): one bell curve with the same directions is too good a copy when three groups lie side by side. In words the tree itself holds only .87.
3. Two groupings that cross do not fit into one tree, as predicted.
4. *Python library* used the faulty luck for counted data (card C80); its row does not count.
*Predictions:* nothing, easy, words medium right; **numbers medium 95% wrong (35%), hard 75 and 50% wrong (0 and 2%)**; very hard and not a tree right.
