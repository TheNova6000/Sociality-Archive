# C27. A judge that learns from data with known answers (research card, 2026-12-23, for EX11)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

**Components rebuilt:** number of groups, judge and "no groups" gate, as one part. **Why together:** they lose 10 of the 15 failed sets ([error-classes.md](../error-classes.md)), and all three are the same question: *which of these finished answers, "one group" included, is right?*

## Why the old parts fail (step 2 of the loop)
| Sets | What happened | Cause |
|---|---|---|
| chameleon_t4, isolation | own-ground cuts true groups (8 for 6, 5 for 3); own-strict is exact | the strict answer was not among the four; the bar is a matter of taste: strict here, loose on a1 (18 for 20) |
| chameleon_t8, labirynth | 11 for 8 and 7 for 6; a tree cut is right | one bar for all splits; no other number is tried |
| mk2, x2, x3 | "one group", or nearly | the gate is one test; few points or groups that touch |
| chameleon_t5, engytime, a1 | a right answer is there | dunn looks at one thing only: the distance at the borders |

**In one line:** each part uses *one* measure with *one* fixed bar. No measure is right for all shapes (EX1: seven judges, best 16 of 32).

## Sources and how each was read
| Source | How read |
|---|---|
| Camilo da Silva et al. 2024, PoAC, arXiv 2409.16218 | [read through a page reader: data, model, results, limits] |
| Survey and analysis of these systems, arXiv 2602.18348 | [first half, through a page reader] |
| Poulakis et al. 2020, AutoClust, *ICDM* | [PDF text extracted; only part read] |
| Treder-Tschechlov et al. 2023, ML2DAC, *SIGMOD* | [search summary] |
| Kim et al. 2016, Statistical inference for cluster trees, arXiv 1605.06416 | [read through a page reader, not the last part] |
| Ratzenböck et al., SigMA, arXiv 2211.14225; Burman & Polonik's test inside it | [method part, through a page reader] |
| Merging modal clusters, arXiv 2609.01958 | [read through a page reader, not the last part] |
| Ben-David, von Luxburg & Pál 2006, stability | [search summary]: proves stability can fail for choosing the number |

## 1. Three ways to do this job
1. **A better single test on each border** (SigMA: compare the thinnest point between two groups with their peaks; Kim et al.: draw again and prune). Answers over-cutting. AuToMATo is of this kind: 11 of 32 (EX10). Still one bar.
2. **Merge by smallest loss** (2609.01958). A good order of merging, but the user picks where to stop. Does not answer "how many".
3. **Learn it.** Make thousands of sets with known groups, let many methods answer, measure each answer without labels, and learn which measures go with a high true score. PoAC: a random forest on silhouette, Davies-Bouldin and data features, 6,130 made-up sets.

**Results of way 3:** PoAC .70 mean ARI on 100 made-up sets (ML2DAC .67; one index alone .53 and .41). **On 22 real sets only .22, ML2DAC .27.** So it works on data like the training data, and real data stays hard for everybody.

**Chosen: way 3, with the tests of way 1 as measures.** The tests become evidence, not a verdict.

## 2. What we do differently from PoAC, and why
- 30 measures of each answer instead of 2, among them tree gaps, the dip at the borders, agreement with other methods, and each one's place among the answers for the same data.
- The training answers are real answers of real methods, not true labels with noise added; their mistakes are the mistakes the judge will meet.
- "One group" is an answer like the others, and a quarter of the training data has one group.
- **Tested on families of shapes left out of the training**, not on more of the same.

## 3. The check question
*Right piece?* Yes, if the judge carries over to new shapes. That is what the test on left-out families measures. If it fails there, more families are needed, not more sets.

## 4. What we expect to go wrong
- Shapes unlike any family: the judge falls back on habits of the training data.
- Real data: labels are not always groups. The ceiling may be low.
- The makers were written by someone who has seen descriptions of the 32 sets (rings, moons, bars are common in all such collections). That may help on them more than on others. Fresh families and the held-out sets are the check.

## 5. Round 2, research: where to cut one tree on thin shapes (2026-12-23 06:55)
**The question** (from EX11's errors): on rings and curves the right answer is mostly another cut of the same tree, with fewer groups. Which measure tells the right cut?

| Source | How read | What it gives |
|---|---|---|
| Beer et al. 2025, DISCO, arXiv 2503.00127 | HTML, through a page reader, all but the end | **The silhouette with another distance:** the largest jump on the way through the minimum spanning tree (after core distances, 5th neighbour). A thin chain is then "close together". Fixed setting, no noise labels needed. With one group the score is 0. Best correlation with AR on 5 of 19 sets, not on all |
| Gauss et al. 2023, DCSI, arXiv 2310.12806 | search summary | separation of core points against connectedness inside; near to DCVI and DBCV |
| Schlake & Beecks 2025, test bench of 11 indices | through a page reader | on made-up density groups DBCV and one other stay useful for any number of groups; no figures in the text; too fine against too coarse not separated |
| Chicco et al. 2025, PeerJ CS | through a page reader, most of it | DBCV agrees most often (26 of 40; 9 of 15), but the count is of rises and falls with noise, and the number of groups was not varied |

**What we have already:** DBCV as a rule for the cut was poor (EX2: 8 of 32). The judge has gap measures and a density dip at each border, but its silhouette, Davies-Bouldin, r2 and Calinski measures all use straight distance: for these a ring in pieces *is* better than a whole ring. **Not among the 30 measures: any compactness measured along the chain.** *That this is the reason for the fine cuts is a guess, to be tested.*

**Candidate:** the silhouette on path distance (our own code from the formula), as one more measure for the judge, not as a rule alone. Risk: one stray point joins groups on path distance (single link's old weakness); so touching groups will look like one.

**Practice look (2026-12-23 06:56; `code/ex/trypath.py`, seed 8699, made-up sets with 2 or more groups, development only).** One tree (Lumbermark, .25); each silhouette picks the cut alone. Mean AR:

| Families | Sets | Best cut with labels | Path silhouette | Straight silhouette | Path minus straight |
|---|---|---|---|---|---|
| Rings and curves | 25 | 0.681 | 0.622 | 0.238 | +0.384 (+0.276 to +0.495) |
| The other eight | 80 | 0.873 | 0.626 | 0.753 | -0.128 (-0.198 to -0.062) |
| All | 105 | 0.827 | 0.625 | 0.631 | -0.006 (-0.080 to +0.065) |

- On thin shapes the path silhouette picks nearly the best cut (too fine in 4 of 25 sets, the straight one in 18 of 25). On touching clouds it stops too early, as expected (too coarse in 51 of 105 sets against 25).
- So neither is right alone, and they fail on different sets: a reason to give the judge both. *Whether the judge gains from it is not tested.*

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX11 | The judge: about 200 answers, 30 measures, a forest trained on ten made-up families | Left-out families .819 (HDBSCAN .619), rings .579; 32 sets .747 (pool .801); 9 real sets AR .614, plain accuracy .769; empty 35 of 35 | Learning from made-up data carries over in part. Not adopted (rings below .60). It cuts thin shapes too fine; the agreement measures are not the reason (left out: .767 against .805, as many fine cuts); the right cut is mostly another cut of the same tree |
| EX14 | Round 2: path-distance silhouette, exact agreement, single link | Left-out .837, rings .592 (floor .60), 32 sets .745, real plain accuracy .742 with AR .599. Not adopted | The new measure helps thin shapes only a little. The largest loss is now "one group" instead of several |
