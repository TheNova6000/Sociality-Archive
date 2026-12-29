# C81. A luck test that sees several small groups side by side

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"lets fix the luck test first and test it on kaggle"*.

## Sources [abstracts]
| Source | Finding | For us |
|---|---|---|
| Chakravarti, Balakrishnan, Wasserman 1910.02566 | the SigClust test (two groups, one bell curve) has low power in large regions, also when used step by step down a tree | our case |
| Keefe, Marron 2308.13079 | it misses groups of unequal size | small groups in large nodes |
| Shen, Bhamidi, Liu 2023, PMC11524530 | test after reducing the data to few directions | look along strong directions |
| M3C, PMC7000518 | compare every number of groups with luck, not only two | look at several cuts |
| our X3, X95 | several cuts, or a mixture test: more classes and far more false groups on real tables | shapes without groups must stand beside |

## What we learned and what it changes
| We learned | Change |
|---|---|
| EX36, numbers: the full tree holds the small groups (.94), the test drops them (.54) | the statistic changes, tree and luck stay |
| three groups in a triangle: no cut into two takes much | first 1, 2, 3, 5 cuts together |
| 20 columns, few of them carry the groups | also along the 2, 3, 5, 9 strongest directions |
| several looks need a fair total | real and 19 copies are ranked by one total, so luck passes once in 20 |

## Practice (`code/luck/practice.py`, seed 811, development)
Variants OLD, CUTS, VIEWS, BOTH_MAX, BOTH_MEAN, FEW. 16 sets each: numbers and words, steps 0 to 4; six shapes without groups (round, stretched, flat box, skewed, heavy tails, ring).
**Rule for the choice, written before the result was seen:** the variant with the most climbed sets over medium and hard, numbers and words, among those that invent on the six shapes in at most 2 sets of 96 more than OLD, and on step 0 in at most 2 of 32. In a draw the simpler one. If none beats OLD by at least 8 sets, OLD stays.
**After that:** marks for one run on fresh sets (EX38), written here before it is sent.

*Predictions:* VIEWS and BOTH beat OLD clearly on medium numbers; flat box, skewed and ring get invented levels more often with BOTH.
*Pre-mortem:* a bell curve is not the only shape without groups; every more powerful test sees the difference and calls it groups.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| practice (2026-12-25 14:19, seed 811) | choose a variant | climbed on medium and hard, of 64: OLD 27, CUTS 25, VIEWS 28, BOTH_MAX 32, BOTH_MEAN 31, FEW 32; invented on 96 shapes: 0, 0, 0, 1, 0, 1 | **by the rule OLD stays:** +5, needed +8 |
| **EX38** (2026-12-25 14:38) | FEW against OLD on fresh data | N1, N2, N3 passed; **N4 NOT PASSED:** real data is cut into more pieces | **OLD stays** |

## Why it goes on although the rule said no (2026-12-25 14:19)
The threshold of 8 was badly set: words on medium were full already and numbers on medium left room for 5. Seen in the same table: fit of the smallest groups, numbers hard .53 to .80, very hard .34 to .46. The threshold is **not** changed afterwards and nothing is adopted from the practice. Instead FEW, named by the rule's order (most climbed, then the simpler), meets a test with marks of its own on fresh data, stricter than the first and with real data.

## EX38, one run (`code/luck/ex38.py`)
**NEW** = FEW: shares of the spread taken by the first 1, 2 and 3 cuts, in all directions and along the 2 and 3 strongest; each of the 9 numbers is measured against the mean and spread of all 20 (real and 19 copies); a split is kept if the largest of its 9 is above the largest of every copy. Tree, luck and translators unchanged.
| Mark, fixed now | |
|---|---|
| **N1** | numbers, medium: at least 32 of 40 fresh sets climbed (OLD had 14 of 40 in EX36) |
| **N2** | fit of the smallest groups in numbers, NEW minus OLD on the same sets: 95% interval above 0 on hard **and** on very hard |
| **N3** | invents in at most 10 of 120 shapes without groups (six shapes, 20 each), at most 4 of 40 on step 0 in numbers and in words, and at most 10 of 100 empty sets of the five kinds |
| **N4** | five kinds of real data: fit at the finest level at most .02 below OLD **and** pieces at most .10 above OLD, in at least 4 of 5; the same for iris, wine and breast cancer in at least 2 of 3 |
**NEW replaces OLD only if all four pass.**
*Predictions:* N1 90%, N2 95%, N3 80%, N4 60% (on real tables stronger tests found more false groups before: X95).
*Pre-mortem:* real pictures are no bell curves, so digits may be cut into pieces.

## Result of EX38 (one run; `results/ex38/tables.md`)
| Steps | climbed old | new | fit old | fit new | pieces old | new |
|---|---|---|---|---|---|---|
| numbers, step 1 | 40 of 40 | 40 of 40 | 1.00 | 1.00 | 0% | 2% |
| numbers, step 2 | 24 of 40 | 39 of 40 | 1.00, 0.89 | 1.00, 0.98 | 0% | 1% |
| numbers, step 3 | 0 of 40 | 3 of 40 | 1.00, 0.98, 0.53 | 1.00, 1.00, 0.80 | 0% | 0% |
| numbers, step 4 | 0 of 40 | 0 of 40 | 1.00, 0.76, 0.39 | 1.00, 0.89, 0.47 | 0% | 6% |
| words, step 1 | 40 of 40 | 40 of 40 | 1.00 | 1.00 | 0% | 2% |
| words, step 2 | 40 of 40 | 40 of 40 | 1.00, 1.00 | 1.00, 1.00 | 7% | 5% |
| words, step 3 | 0 of 40 | 0 of 40 | 1.00, 1.00, 0.68 | 1.00, 1.00, 0.71 | 11% | 14% |
| words, step 4 | 0 of 40 | 0 of 40 | 1.00, 0.97, 0.54 | 1.00, 0.97, 0.54 | 16% | 16% |

smallest groups in numbers, new minus old: {3: '+0.268 (+0.242 to +0.295)', 4: '+0.087 (+0.067 to +0.109)'}

invented | old | new
  round: 0 | 1 of 20
  stretched: 0 | 0 of 20
  flat box: 0 | 1 of 20
  skewed: 0 | 1 of 20
  heavy tails: 0 | 0 of 20
  ring: 0 | 2 of 20
  news: 0 | 0 of 20
  code: 1 | 1 of 20
  pictures: 0 | 0 of 20
  movement: 0 | 0 of 20
  animals: 1 | 1 of 20
  step 0: {'numbers': (0, 0), 'words': (1, 0)}
  shapes 5 of 120; empty sets of the five kinds 2 of 100

| Real data | fit old | new | pieces old | new | finest old | new | Rand old | new |
|---|---|---|---|---|---|---|---|---|
| movement | 1.00, 0.78 | 1.00, 0.89 | 25% | 84% | 5 | 26 | 0.53 | 0.50 | WORSE
| animals | 0.93 | 0.93 | 29% | 45% | 8 | 11 | 0.64 | 0.60 | WORSE
| pictures | 0.84 | 0.84 | 41% | 69% | 12 | 22 | 0.75 | 0.70 | WORSE
| news | 0.75 | 0.77 | 55% | 58% | 261 | 298 | 0.24 | 0.26 | ok
| code | 0.68, 0.64, 0.59 | 0.68, 0.64, 0.60 | 88% | 89% | 182 | 211 | 0.15 | 0.18 | ok
| iris | 0.77 | 0.77 | 0% | 0% | 2 | 2 | 0.54 | 0.54 | ok
| wine | 0.92 | 0.92 | 0% | 7% | 3 | 3 | 0.77 | 0.75 | ok
| breast cancer | 0.90 | 0.90 | 40% | 50% | 3 | 3 | 0.60 | 0.60 | ok

 {'N1': 'passed', 'N2': 'passed', 'N3': 'passed', 'N4': 'NOT PASSED'} -> OLD STAYS

1. **On made-up numbers the new test does what it was built for:** medium 24 to 39 of 40, smallest groups on hard .53 to .80, and it invents hardly more (5 of 120 shapes).
2. **On real data it cuts on:** pieces in movement 25 to 84%, pictures 41 to 69%, animals 29 to 45%, while the known groups are found hardly better (movement .78 to .89, the others the same). The luck copy is a bell curve; real activities and digits are not bell curves, and a stronger test sees that and calls it groups. The same as X95.
3. So the strict test was not only a fault: it also protects against a luck model that is too simple. **To be less strict the luck copy must first become more like real data.**
4. Whether the extra pieces are real sub-groups (ways of walking, ways of writing a 1) the labels cannot say.
*Predictions:* N1, N2, N3 passed as said; N4 60%, did not pass.
