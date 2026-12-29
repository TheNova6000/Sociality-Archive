# C78. One machine, many translators (EX35)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"the total idea was navigating hyperspace and creating abstraction segrigation ... news was one method to dealing with strings ... we did translator which changes strings to hyperspace and our system working on that ... can we try to generalise this to other data type like others can we just try this one last time"*. No language model.

## Sources
Our own records: Ward and a luck test at every split (Kimes 2017, cards C4, C7); equal mean of voices (C71); luck of the right type (C4b); shuffled copies (C70). F of a tree against known groups: Larsen and Aone 1999 [known, not re-read].

## What we learned and what it changes
| We learned | Change |
|---|---|
| An equal mean of cosines is one dot product in one joined space | **translator = every item becomes one point of length 1**; voices are laid side by side |
| Fixed numbers (.22, 48 hours) did not travel (EX28, EX34) | the machine has no number that depends on the kind of data |
| One bell curve is wrong luck for counted or yes/no data; shuffling is wrong luck for correlated numbers | the translator says which of **two** kinds of luck fits: counted, or measured |
| A tree always returns groups | the machine must say "none" on data without structure |

## EX35, one run after a trial (`code/translate/ex35.py`)
| Data | Item | Voices | Known levels |
|---|---|---|---|
| news titles (OG2021, English, whole events up to 1,200 articles) | article | letters, words | event |
| **program code** (installed Python libraries, 1,200 functions) | function | words in names, names it calls, letters | library, package, file |
| pictures (digits, 1,200) | picture | pixels, rows and columns, blurred | digit |
| movement (HAR, one person) | time window | time features, frequency features | moving or still, activity |
| animals (Zoo, 101) | animal | traits | class |
**Machine, the same for all:** Ward tree on the points; from the top, a split is kept if its share of the spread is higher than in 19 copies made by luck; go on inside kept halves of 6 or more items; the kept nodes are the levels.
**Marks, fixed now:**
- **G1, it carries over:** on at least 4 of 5 kinds the kept tree fits the finest known level better (tree F) than 200 deals of the labels at random do at their 97.5% point, **and** than the same machine with every voice shuffled.
- **G2, it can say none:** on data made without structure (20 per kind) it finds a level in at most 10%, for at least 4 of 5 kinds.
- **G3, it is worth it:** its finest grouping has an adjusted Rand index at least as high as the better of HDBSCAN and k-means with silhouette, on at least 3 of 5 kinds; each compared at the known level that suits it best.
**Predictions:** G1 80%; G2 70% (the copies come from the same luck, so it is not a hard test); G3 25%. Code: files found in part, libraries well. Animals: mammals found, small classes not.
**Pre-mortem:** thousands of small groups in news end in too coarse leaves; Gaussian luck stops early on pictures; names in code give the file away or not at all; only one seed.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| **EX35** (2026-12-25 12:54) | one machine, five translators | **G1 passed 5 of 5, G2 passed 5 of 5, G3 not passed (1 of 5)** | the pipeline; the choice of the wanted level stays open |

## Result of EX35 (one run; `results/ex35/recount35.txt`; tree F and Rand index counted again with other code: the same)
| Data | finest known level | tree F | chance | voices shuffled | Rand index: machine | k-means | HDBSCAN | level found without structure |
|---|---|---|---|---|---|---|---|---|
| news titles, 1,200 | event, 211 | **.799** | .228 | .220 | .316 | .363 | **.393** | 1 of 20 |
| program code, 1,200 | file, 95 | **.633** | .171 | .053 | .215 | .231 | **.235** | 2 of 20 |
| pictures, 1,200 | digit, 10 | **.845** | .190 | .182 | **.728** | .704 | .522 | 0 of 20 |
| movement, 347 | activity, 6 | **.825** | .320 | .318 | .635 | .335 | .522 | 2 of 20 |
| animals, 101 | class, 7 | **.947** | .459 | .413 | .253 | .129 | **.397** | 0 of 20 |

**G1, it carries over: PASSED, 5 of 5. G2, it can say none: PASSED, 5 of 5. G3, as good as standard methods as one flat grouping: NOT PASSED, 1 of 5** (movement is lost because k-means reaches .966 at the level "moving or still"; the machine's finest groups lie one level lower, where it is ahead).

1. **One machine with nothing tuned to the kind of data finds known levels in five kinds of data;** only the translator changes. This is the owner's idea.
2. **Several levels in one tree:** moving or still (F 1.000) and the activities below it (.825); library (.653), package (.648) and file (.633) in program code.
3. **It cuts too fine at the bottom:** 333 finest groups for 211 events, 299 for 95 files, 24 for 7 classes of animals. So as one flat grouping it loses to standard methods. It has the right groups in the tree but does not say which level is wanted.
4. Two kinds of luck are needed, counted and measured; the translator names the one that fits.

*Limits:* tree F takes the best node for every known group, with the labels, and a tree with many nodes has more chances; chance and shuffled voices were given the same help. One seed. The empty data come from the same luck as the test, so G2 is not hard. Movement is one person. Not compared with the full Ward tree without the luck test.
*Predictions:* G1 80% passed; G2 70% passed; G3 25% did not pass. Libraries well: only partly (.653). Small classes of animals not found: wrong, 6 of 7 found.

**Withdrawn 2026-12-25 13:27:** G2 does not hold for news, code and animals; the empty data came from the same faulty shuffle (card C80). With the repaired machine it holds (EX37: 1 of 100 empty sets).
