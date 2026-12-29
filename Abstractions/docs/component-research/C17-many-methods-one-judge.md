# C17. Many methods, one judge: combining clustering methods and choosing between them without labels (research card, 2026-12-22)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Tag: [experiment]. New component, **the judge** (no number in the component map yet) (it sits after several proposers instead of one tree). Asked for by the owner on 2026-12-22: "one method can be good at some form of data and other method can be opposite, we can combine both and cover both areas". No card on this existed before; the lab had stayed with one builder (Ward).

## Sources and how each was read
| Source | How read |
|---|---|
| Akhanli & Hennig 2020, "Comparing clusterings and numbers of clusters by aggregation of calibrated clustering validity indexes", arXiv 2002.01822 | [passages: abstract, lines on calibration (§4), simulation and conclusion, found by word search] |
| Gagolewski, Bartoszuk & Cena 2021, "Are cluster validity measures (in)valid?", arXiv 2208.01261 | [passages: §3.2, §4.2, §4.3, §5] |
| "Benchmarking of Clustering Validity Measures Revisited", 2025, arXiv 2511.05983 | [passages, through page summaries: set-up, results, Table 10, conclusion] |
| Fern & Lin 2008, "Cluster ensemble selection" | [passages: abstract, §6, §7] |
| ClustRecNet 2025, arXiv 2509.25289 | [passages, through a page summary] |
| CLAMS 2024, arXiv 2407.11286 | [passages, through a page summary; result tables could not be read] |
| Moulavi et al. 2014, DBCV; Fred & Jain 2005, evidence accumulation; Ben-David, von Luxburg & Pal 2006, "A sober look at clustering stability"; Tibshirani & Walther 2005, prediction strength | [search summaries only]. **Read before building on them** |
| AutoClust 2020, ML2DAC 2023, survey of AutoML for clustering (Poulakis et al. 2024) | [abstract] |

Searches: OpenAlex (one search answered, two refused by the daily limit), web search (seven). The Firecrawl paper index refused access. So this is a first pass, not a full survey.

## 1. Same component elsewhere
- **Pick one method per data set, learned from other data sets** (AutoClust, ML2DAC, AutoCluster, ClustRecNet, CLAMS). ClustRecNet trains a neural network on 34,000 made-up sets; its paper gives no comparison with one fixed method such as HDBSCAN. Neural networks are outside our rules (LAB-RULES §7).
- **Score every answer and keep the best** (validity indexes). See 2.
- **Merge the answers** (ensembles). Fern & Lin: choosing a good and varied subset beat merging everything on 5 of 6 data sets. They compare with the full ensemble; no comparison with the best single member was found in what we read.

## 2. Different components for the same job: how to judge without labels
| Judge | For | Against |
|---|---|---|
| One index (silhouette, Calinski-Harabasz) | Simple | Favours round groups. Gagolewski et al.: no index is best everywhere, and it is better not to use them as the objective |
| Near-neighbour Dunn (DuNN) | Built for groups of any shape; best family in Gagolewski et al. on this benchmark's data | Tested there with k given, not for choosing k |
| DBCV | Made for density groups of any shape; among the reliable ones in the 2025 comparison | That comparison used round groups only; may favour density methods over mixtures |
| BIC | Principled within mixtures | Cannot score an HDBSCAN answer |
| **Several indexes, each calibrated against random groupings of the same data, then averaged** (Akhanli & Hennig) | Made to compare answers from **different methods and different k**; close to our own luck idea | The authors do not recommend their basic versions for automatic use; the random groupings are another "empty" model that can be wrong |
| Stability (does it come back on resampled data?) | Works for any method | Ben-David et al.: stable answers can still have the wrong number of groups; few groups are easier to repeat |

The 2025 comparison also says **the index should fit the method that made the answer**, and suggests a set of indexes instead of one.

## 3. Proven implementations: what the pieces reach on our 32 development sets (A12, seed 8101)
| Proposer, not told k | Solved |
|---|---|
| HDBSCAN, smallest group 1% of n | 14 |
| + Gaussian mixture with BIC | 18 if the right one is always picked |
| + k-means with silhouette | 19 if the right one is always picked |
| All 7 baselines and ours | 19 if the right one is always picked |

- The second method adds a1, a2, a3 and engytime; the third adds x3. **They fail on different sets, as the owner expected.**
- 13 sets are solved by none of them. At least one method *told* k solves 27, so new proposers (Genie's and Lumbermark's trees) and a better choice of k are both needed.
- 18 and 19 use the labels to pick. They are ceilings, not results.

## 4. The check question: is this the right component?
Yes for the next step. Ours solves 2; the ceiling with methods already run is 19. **But a judge that picks badly can fall below plain HDBSCAN (14), so that is the baseline to beat.**

**Candidate for A13 (to be pre-registered):**
1. Proposers: HDBSCAN (1%), Gaussian mixture + BIC, k-means + silhouette.
2. Judges compared: (a) always HDBSCAN; (b) silhouette; (c) DBCV; (d) near-neighbour Dunn; (e) calibrated average in the Akhanli & Hennig way; (f) agreement under resampling.
3. "No groups" must stay a possible answer: each judge is also run on data with no groups (target T2 is a guard).

**Doubts to settle first:**
- 32 related sets and six judges: the best judge will look good partly by luck. The held-out 29 stay closed.
- Is the judge only learning "prefer HDBSCAN"? Report how often each proposer is picked.
- What this does to the tree: these proposers give flat groupings. HDBSCAN has a tree inside; the mixture does not. How levels are kept is open, and the owner's core question (levels across branches) needs it.

## Addition for EX1 (2026-12-22, read before the code was written)
| Source | How read |
|---|---|
| Akhanli & Hennig 2020 | [passages: §3.2 index definitions, §4 in full, §5.1, simulation summary, conclusion] |
| Gagolewski et al. 2021, near-neighbour Dunn, formula (10) and §4.2.2 | [passages] |
| DBCV as programmed in the `hdbscan` package, `validity.py` | [passages of the code, through a page summary]. The 2014 paper could not be opened. The Wikipedia page describes a different, silhouette-like formula, so it is **not** used |

- **How the calibration works.** For each number of groups K, make random groupings of the same points in four ways: nearest random centre, and growing K random seeds by single, complete and average linkage. Each index becomes a z-score against all those groupings together. Pooling all K worked better for them than separate K.
- **Two averages, because no single one works everywhere.** A1 = within-group distance + Pearson (do groups follow distances) + stability: for round groups. A2 = separation at the border + widest gap inside a group + stability: for shapes. In their tests at least one of the two worked in every situation. **Which of the two to use is left to the user: exactly our problem, one step later.**
- **What others report going wrong:** no index is universal; the authors chose A1 and A2 on the same experiments that show them working; near-neighbour Dunn was tested with k given, and dividing by nothing (its best form) should favour few groups when k is free.
- **Our changes, so failures are ours and not theirs:** stability is taken out of A1 and A2 and tried as its own judge; the random groupings are made on at most 1,000 points.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| A12 | Seven methods not told k, and ours, on the 32 development sets | Best single 14; perfect pick among all 19; ours 2 | The methods complement each other; the judge is worth building |
| EX1 | Seven judges over H, G and K | dunn 16, dbcv, a2 and stab 15, vote 14, sil 8, a1 6; always-H 14; perfect pick 19. All return groups on 30 of 35 empty sets | Judges made for shapes (dunn, dbcv, a2) roughly match always-H; judges made for round groups (sil, a1) are far worse here. Averaging judges did not help. The limit is now the proposers |
| EX2 | dunn choosing between H, G, K and Lumbermark-with-gap | 15 (16 without Lumbermark) | A new method with a wrong k can push out right answers. More proposers do not help until each offers a good k |
| EX3 | dunn choosing between H, G, K and z-cuts, "none" when z-cuts finds one group | 15, mean AR .83, no set of H lost; empty data 5 of 35 | A separate "no groups" gate works better than asking the judge |
| EX6 | dunn with a fifth, coarse answer; and agreement with the others as a judge | 15 against 17 without it; agreement 16 | dunn rewards coarse answers with a clean gap (infinite on mk4). A judge that also asks "is anything left to split?" is missing |
