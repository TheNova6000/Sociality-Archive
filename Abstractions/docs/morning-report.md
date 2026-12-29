# Morning report: ten experiments, night of 2026-12-22 to 23

> **Guide.** *What:* Record of past work. *Use it when* you ask how a result came about. *Watch out:* history: read, do not rewrite.

Written 2026-12-23 02:18. Details: [experiment-log-ex.md](experiment-log-ex.md).

## In short
- **Best: 17 of 32 development sets**, without being told the number of groups. Always using HDBSCAN gets 14. A12, before the night, got 2.
- **17 against 14 is not proven** (p = .38: it wins 4 sets and loses 1). It is also the best of many tries on the same 32 sets, so it may be partly luck.
- The 17 comes from combining published methods (HDBSCAN, mixture, k-means) with our split test on a published tree (Lumbermark). It is not one new method of ours.
- **The target of 99% is far away.** With the four answers in this combination, even a perfect choice gets 21. With the best cut of every tree we tried, 27. No answer or tree we tried solves graph, mk3, s2, s3 or s4.
- The 29 held-out sets were not touched.

## The ten experiments
"Empty" = how many data sets without groups were given groups, of 35.

| | Question | Result | Empty | Kept? |
|---|---|---|---|---|
| EX1 | Which judge picks best among three methods? | 16 of 32 | 30 | The judge (dunn) is used |
| EX2 | Is Lumbermark's tree useful? | 15; the tree holds many right answers | 35 | The tree is used |
| EX3 | Split only where luck from flat data cannot | 9; in the pool 15 | 5 | Only as a step to EX5 |
| EX4 | Levels with rings and bars | Lumbermark's tree 46% exact, Ward's 0% | | The tree, not the rule |
| EX5 | Judge each side by its own dimension | 13 alone, **17 in the pool** | 5 | **Best so far** |
| EX6 | Merge many answers | 11 alone, 15 in the pool | 2; 5 | No |
| EX7 | Levels from two trees that must agree | 90% on known shapes, 32% on new ones | | No |
| EX8 | A judge that asks "anything left to split?" | 14 | 5 | No |
| EX9 | Give the coarsest level as the answer | 86% on long shapes, 0% with one far group | | No |
| EX10 | AuToMATo, a published method | 11 alone, 17 in the pool | **1** | Candidate for saying "no groups" |

## What we learned
1. **Different methods for different data does help a little**, as you said. No single method we tried gets above 15 on the 32 sets in a fair test.
2. **HDBSCAN finds groups in almost everything**, also in empty data. AuToMATo and our strict test do so much less often: 1 and 2 of 35 simple empty sets, and 8 and 18 of 72 long or thick ones (HDBSCAN 30 and 72).
3. **Levels:** our two-tree rule is good on shapes like those it was made with, and poor on new ones. This is the core question and it is still open.
4. **Real data is our weak side.** On 9 real sets our strict split test has a mean agreement of .16; plain k-means has .54.

## What went wrong
- EX8 first used damaged trees from a file, and my second count read the same file and missed it. Repaired; the scores did not change.
- Two kinds of made-up sets in EX7 had doubtful labels, my mistake. They were counted as failures.
- The 32 sets have now been used in nine experiments. New ideas need new data.

## What you must decide
1. **May the held-out sets be used, and when?** One look, for one final method. I would wait.
2. **Marks for T2 (empty data) and T3 (levels).** Suggestion: T2 at most 2 of 35.
3. **What next?** (a) AuToMATo as the "no groups" step, tested on real data; (b) the five sets nobody solves; (c) back to levels. I suggest (a), then (c).
4. The older decisions (a) to (i) in [handoff.md](../handoff.md), section 0.7.
5. The portfolio index (`COLLEGE.md`) is outside this folder, so I did not change it.

**Start a fresh session** for the next work: this chat is long. Your exams start on 2026-12-28; nothing here needs you before then.
