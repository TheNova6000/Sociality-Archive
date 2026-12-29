# C80. The luck was dealt wrongly for counted data (EX37)
Opened 2026-12-25, found while writing an example for the owner's friends: 100 texts of randomly mixed words gave 46 groups instead of none.

## The fault
For counted data the machine of EX35 shuffled every **translated** column by itself. Pieces of letters of one word ("sta", "tat", "ati") always come together, columns of one trait exclude each other, and a called name is also a name. Shuffling destroys that, so any real text looks better than its copies. On 12 sets of random words: with letters 12 of 12 with invented levels, words only 0 of 12.
**EX35's mark G2 ("can say none", 5 of 5) is withdrawn for news, code and animals:** its empty data came from the same faulty shuffle and could not show it. Pictures and movement use the bell curve and are not touched. EX36 used whole words only and one trait table is not in it; it stands.
Source for the principle: our cards C4b (luck of the right type) and C70 (check against shuffled copies).

## What we learned and what it changes
| We learned | Change |
|---|---|
| Luck must keep everything but the groups | the **raw** words, names or traits are dealt, then translated |
| Empty data from the same recipe as the luck proves little | empty data now made another way: every piece drawn by its frequency |
| Looking at the first six splits together did not help on numbers (4 sets, development) | not taken over |

## EX37, one run (`code/honest/ex37.py`), old and new side by side
**Marks, fixed now:** **M1** new finds a level in at most 10% of 20 empty sets, for at least 4 of 5 kinds. **M2** new fits the finest known level better than chance (97.5% point) **and** at most .05 worse than old, for at least 4 of 5 kinds (same items as EX35). **M3** in words the steps easy and medium of the ladder stay passed (80% of 40 fresh sets).
**Predictions:** old invents in about all empty sets of news, code and animals; new 0 to 10%; M1 85%, M2 65% (news may lose small events), M3 90%.
**Pre-mortem:** names of two words always come together and stay a kind of structure; small groups get lost.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| **EX37** (2026-12-25 13:27) | does the repair hold on real data | **M1, M2, M3 all passed:** empty data of news, code and animals: old 59 of 60 with invented levels, new 1 of 60; known groups kept in 5 of 5 | the repaired machine |

## Result of EX37 (one run; `results/ex37/tables.md`)
| Data | Invents levels in empty data: old | new | Level | Groups | Fit: old | new | full tree | chance | Pieces: old | new | Rand: old | new | Finest groups: old | new |

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| news | 20 of 20 | 0 of 20 | event | 211 | 0.799 | 0.758 | 0.829 | 0.215 | 60% | 55% | 0.316 | 0.268 | 333 | 263 |
| code | 19 of 20 | 1 of 20 | lib | 5 | 0.653 | 0.679 | 0.679 | 0.335 | 99% | 99% | 0.020 | 0.045 | 299 | 175 |
| code | 19 of 20 | 1 of 20 | package | 37 | 0.648 | 0.635 | 0.651 | 0.181 | 97% | 94% | 0.058 | 0.094 | 299 | 175 |
| code | 19 of 20 | 1 of 20 | file | 95 | 0.633 | 0.586 | 0.633 | 0.156 | 92% | 88% | 0.215 | 0.185 | 299 | 175 |
| pictures | 0 of 20 | 0 of 20 | digit | 10 | 0.845 | 0.845 | 0.848 | 0.189 | 46% | 46% | 0.728 | 0.728 | 13 | 13 |
| movement | 0 of 20 | 0 of 20 | moving or still | 2 | 1.000 | 1.000 | 1.000 | 0.672 | 79% | 75% | 0.278 | 0.348 | 8 | 7 |
| movement | 0 of 20 | 0 of 20 | activity | 6 | 0.825 | 0.825 | 0.891 | 0.320 | 50% | 42% | 0.635 | 0.748 | 8 | 7 |
| animals | 20 of 20 | 0 of 20 | class | 7 | 0.947 | 0.932 | 0.947 | 0.434 | 70% | 31% | 0.253 | 0.637 | 24 | 9 |

| Step, words | climbed old | climbed new | fit new | pieces old | new |
|---|---|---|---|---|---|
| 0 nothing | 37 of 40 | 39 of 40 | - | 0% | 0% |
| 1 easy | 40 of 40 | 40 of 40 | 1.00 | 5% | 0% |
| 2 medium | 40 of 40 | 40 of 40 | 1.00, 1.00 | 7% | 4% |
| 3 hard | 0 of 40 | 0 of 40 | 1.00, 1.00, 0.71 | 9% | 12% |
| 4 very hard | 0 of 40 | 0 of 40 | 1.00, 0.97, 0.54 | 16% | 18% |
| 5 not a tree | 0 of 40 | 0 of 40 | 0.69, 0.67 | 91% | 89% |

M1 does not invent {'news': True, 'code': True, 'pictures': True, 'movement': True, 'animals': True} PASSED
M2 still finds {'news': True, 'code': True, 'pictures': True, 'movement': True, 'animals': True} PASSED
M3 words, easy and medium PASSED

1. The old check was worthless for news, code and animals: 20, 19 and 20 of 20 empty sets got levels.
2. The price is small: news .799 to .758, code .633 to .586, animals .947 to .932; pictures and movement the same.
3. Fewer pieces: animals 24 finest groups before, 9 now, for 7 classes (Rand .253 to .637).
4. As one flat grouping it now reaches standard methods in 2 of 5 kinds (pictures, animals); EX35 had 1.
*Predictions:* right.
