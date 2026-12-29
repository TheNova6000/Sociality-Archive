# Research log

> **Guide.** *What:* Record of past work. *Use it when* you ask how a result came about. *Watch out:* history: read, do not rewrite.

Every search of the rebuild loop, also those that found nothing. Newest last. One line per question; details are in the cards. How read: **full** (nearly all of it), **part**, **summary** (search result only, not to be used as proof). The page reader is a tool that answers questions about a page; its numbers are second hand.

*Rule (the owner, 2026-12-23): waiting time is research time. Every search is written down here at once.*

## 2026-12-23, 03:40 to 04:10

| Question | Found | How read | What we take from it | Where |
|---|---|---|---|---|
| Can the splits of a tree be tested by new draws? | Kim et al. 2016, arXiv 1605.06416: a band around the density tree, prune what is shorter than twice the band | part | same idea as AuToMATo; bandwidth stays a free choice | C27 |
| Is stability a good judge for k? | Ben-David, von Luxburg & Pál 2006: can fail, it follows symmetries of the data; survey arXiv 1007.1075 | summary | not our main judge | C27 |
| Which method in the Genie family finds k alone? | none found; Lumbermark can only be asked for k | summary | choosing k stays our job | C27 |
| Merge what was cut too finely? | arXiv 2609.01958: join the least important hill; the user picks where to stop. SigMA, arXiv 2211.14225: test the dip at the border | part, part | the dip became a measure of the judge | C27 |
| Has anybody *learned* the judge? | PoAC arXiv 2409.16218, ML2DAC, AutoClust; analysis arXiv 2602.18348 | part, summary, part, part | our EX11. Their real data: .22 and .27 on 22 sets | C27 |
| Transformers that group? | TabClustPFN arXiv 2601.21656, TabK arXiv 2611.28335, DAC arXiv 1909.13433, Set Transformer, ZEUS arXiv 2505.10704 | part + code, part + code, passages, summary, README | EX12 | C28, case study |
| Is attention clustering? | arXiv 2512.01868: blurring mean shift on a sphere; β decides how many groups stay | part | link to levels | case study |
| One architecture for all data? | Perceiver IO arXiv 2107.14795 | summary | each kind of data needs its own way in | case study |
| Does deep clustering beat k-means on tables? | CLUBench arXiv 2605.29933 (131 sets): no clear advantage; also arXiv 2212.14111 | summary | expect little from networks on small tables | case study |
| What do good methods reach on UCI sets when k is not told? | **no ranking found**; TabClustPFN about .39 on 44 sets, TabK + k-means .23 on 50 | | .85 on real data is far above everything found | here |
| Rings and spirals: a better distance? | path distances, arXiv 1712.06206; robust path-based (Chang & Yeung 2008) | part, summary | spectral clustering on path distances as a new proposer; fails at dense bridges | C29 |
| Learn "same group?" for neighbours? | **Hi-LANDER, arXiv 2107.01319**; ACTGNN arXiv 2501.18112 | part, part | next proposer, with levels | **C29** |
| Best measure for winding shapes? | DBCV ahead of DCSI, CDbw and VIASCKDE in one study of 2025 (PMC12453699): moved the right way in 26 cases against 20, 16, 14; agreed with AR in 9 of 15 medical tests. DISCO is newer, no comparison found | part | DBCV is worth adding to the judge's measures; **not a verdict**, 9 of 15 is little more than chance | here |
| Are labels of real sets groups at all? | Jeon et al. 2025, arXiv 2503.01097: 96 labelled sets ranked by how well labels and groups match; Spambase and Hepatitis in the worst third; advice: use the best third | part; **the ranks of our nine sets were not found** | a way to say *beforehand* which real sets can be solved; more real sets for training or testing | here |
| Scale the features or not? | PLOS ONE 2024 (PMC11623793), 10 real sets: helps when units differ, about the same when they do not; arXiv 2012.00477: weights per feature | summary | our rule "3 features or fewer: as they are" has no source. **Better: give both versions as answers and let the judge choose** | here |
| Tools that make varied data | repliclust arXiv 2303.14301 (bends groups with a random network), MDCGen, PyClugen, DENSIRED | summary | bending by a random network is a cheap new family for `worlds.py` | here |

**Not reachable:** the ICCV version of Hi-LANDER (403; the arXiv version was used), AutoClust and TabK through the page reader (read from the PDF text instead).

## Open questions, for the next wait
1. Our nine real sets in the ranking of Jeon et al. (their site, hyeonword.com/clm-datasets).
2. Can s3 and s4 reach .95 at all? A classifier told the labels gives the answer; needs one small run.
3. Which published method does best on s3, s4, graph and mk3 when told k? (Gagolewski's results are public; allowed only for the 32 development sets.)
4. The full papers of Set Transformer and ZEUS.

## Measurement: how high can the nine real sets go? (written 2026-12-23, before running)
**Not an experiment and not a result of our system: it uses the labels.** Three ordinary classifiers learn from the labels (5-fold, each point predicted by a model that did not see it); the AR of their predictions is a rough guide to what the features can tell. Code: `code/ex/ceiling.py`. It changes no goal, no threshold and no set.
**Expected:** above .85 on iris, wine, cancer, digits, penguins; below on glass, yeast, ecoli; seeds near .80.
**Limits:** not a strict ceiling (a better classifier may score higher), and grouping without labels will usually be lower.

**Outcome (2026-12-23 04:04), `results/ex/ceiling-real.json`.** Best of the three classifiers per set, chosen with labels, so slightly kind:

| Set | AR | Plain accuracy |
|---|---|---|
| wine | .967 | .989 |
| penguins | .967 | .988 |
| digits | .949 | .977 |
| cancer | .917 | .979 |
| iris | .886 | .960 |
| seeds | .824 | .938 |
| ecoli | .805 | .887 |
| glass | .561 | .805 |
| yeast | .268 | .605 |
| **mean** | **.794** | **.903** |

All expectations held. **Meaning:** classifiers that learn from the labels average .794 AR here, below the goal of .85. A mean AR of .85 on these nine without labels is therefore very unlikely, mostly because of yeast and glass. Five sets (wine, penguins, digits, cancer, iris) leave room for .85. This is a guide, not a proof: a better classifier could score higher.
**Not changed:** goal, sets and measure stay as fixed. Whether the real-data goal should be stated differently is the owner's decision; no set may be dropped by the session.

## 2026-12-23 04:10: all branches of clustering (asked by the owner)
About 20 searches and 5 page reads, nearly all [summary]. Result: [method-map.md](method-map.md), 43 branches: 11 tested, 2 running or ready, 11 only read, 19 unseen (our own cut). Found nothing on: one survey that covers all branches; a comparison of the parameter-free methods with each other; figures for UniForCE and Torque Clustering (their papers must be read). Correction on the way: annealing and single and complete linkage first looked unseen, but we had run them.

## 2026-12-23 04:16: HBCL, and methods that move through space
10 searches; 6 papers downloaded, parts read. **Found:** the recursion of context tree weighting (HBCL) and of Bayesian hierarchical clustering is the same (C30). ClAM: groups as valleys of an energy; needs k and tuning per set. Speciation (arXiv 2611.39479): proves that for well separated groups there is a range of noise with exactly one hump per group. Attention without training behaves as mean shift. UniForCE: joins pieces by a dip test, starts from 50 pieces, code public. Persistable: the usual one-knob slices of density clustering are unstable. **Not found:** a random-matrix rule for the number of groups; tensor methods in use for clustering; hierarchical coalescent. Map now: 57 branches: 11 tested, 2 running or ready, 18 only read, 26 unseen.

## 2026-12-23 04:18: other fields, and what the published results say about our failures
**Correction:** the method map said the published results on the 32 development sets were "not used yet". Wrong: A12 already stored them (`results/a12/kaggle-a12-battery.json`).

**Open question 3 answered, from that file** (56 published settings, **all told the number of groups**, best setting picked with labels, so a ceiling and not a score of ours):

| Set | Best published, told k | Reading |
|---|---|---|
| s2 | .935 | close to solved |
| s3 | .728 | nobody passes .75, our free methods .73 |
| s4 | .635 | the same, .63 |
| mk3 | .815 | our mixture with BIC gets .88 |
| graph | .575 | our mixture with BIC gets .86 |
| mk2, x2, x3, chameleon_t5, labirynth | .96 to 1.0 | the tree has the answer; **only the number or the choice is missing** |

- Over all 32: the best single published setting (Lumbermark, f .25, M 5) averages **.923** told k; the best per set .950. So on this collection the number of groups is what stands between .80 and .85.
- s3 and s4 stay low for every method seen. Likely overlap, **not shown**: open question 2 (a classifier told the labels) still needs its small run.

**Other fields**

| Field | Found | How read | Use |
|---|---|---|---|
| Brain signals (spike sorting) | **ISO-SPLIT**, arXiv 1508.04841: starts with many small groups, compares neighbours on one line, merges or redraws the border by a one-hump test; one fixed threshold; no number of groups | parts: abstract, method outline, discussion | sister of UniForCE that also *redraws* borders. Limits by its authors: groups close together get merged; meant for few features; groups must be split by a flat cut, so no rings |
| Astronomy | **Bayesian Blocks**, Scargle 2001, arXiv math/0111128: cells around points, merged while a Bayes factor says "same density" | sections 1 to 6 | **a node model without a shape** for card C30 |
| Astronomy | halo finders, comparison arXiv 1104.0949: most fail below 30 to 40 points per group; ROCKSTAR shrinks the linking length step by step and keeps the subgroups | summary | detection limit; same idea as our levels |
| Particle physics | object condensation, arXiv 2002.03605: a learned space in which each object pulls its own points together; no number needed | summary | for a later network of ours |
| Statistics | hierarchical mixtures arXiv 1905.05022; groups of unknown form arXiv 2502.19605 | summary | other node models for C30 |

**Not found:** a method that joins the sum over all cuts (C30) with a shape-free node model. *One search only.*

## 2026-12-23 04:31: baselines on the nine real sets in plain accuracy (measured, `results/ex/accuracy-real.json`)
| Nine real sets, mean | Plain accuracy | AR |
|---|---|---|
| everything in one group | .372 | 0 |
| HDBSCAN 1% | .557 | .345 |
| k-means, number by silhouette (2 to 20) | **.703** | **.536** |
| classifier told the labels (ceiling) | .903 | .794 |

- HDBSCAN's AR equals the figure measured earlier by `plain.py` (.345). The matching was checked against a slow definition on 60 random cases.
- k-means with silhouette is far ahead of HDBSCAN here, the reverse of the 32 sets. EX11's judge must be compared with .536 (AR), not only with .345.
- These nine sets are few and well known; the figures describe them, not real data in general.

## 2026-12-23 04:37: joining small pieces into groups (while EX11 runs)
**Correction:** the method map put UniForCE first and called it not tried. Card C24 had tested it: right on 24 of 80 small made-up sets. The map is corrected; the owner was told the wrong thing at about 04:20 and is told now.
- Searches: Hennig 2010 and Baudry 2010 (web, one search each way); a second tool gave an access error (401), nothing from it. UniForCE method read from our copy; Baudry sections 2 to 4.4; KNOB-SynC method and tables.
- **Found: KNOB-SynC** (arXiv 1805.09505), the first method seen here with good reported scores on shapes *and* real tables without the number of groups. Card [C31](component-research/C31-cut-fine-then-join.md), idea I42.
- Not found: a comparison by people other than its authors; a test on data with one group. Next: read their data preparation; look for papers that cite it.

## 2026-12-23 04:58: KNOB-SynC read in its source text (arXiv 1805.09505)
Method section in full, data preparation, discussion. It fills what the PDF text had lost: the overlap formulas, κ, the stop rule. What we found while building is in the [log](experiment-log-ex.md) under "number 13" and in card C31, section 6. Open: which kernel they used for data with more than 10 features; papers that cite it.

## 2026-12-23 06:55: where to cut one tree on thin shapes (while EX12 runs)
- Searched: OpenAlex by meaning (20 titles seen: Stuetzle 2003, Saha & Bandyopadhyay 2009 and 2012, Favati & Menchi 2023 and others, none opened), web search on indices for shapes, web search on DCSI.
- Opened: DISCO (arXiv 2503.00127), the 2025 test bench of 11 indices, the 2025 comparison of DBCV with three others. Findings in card [C27](component-research/C27-a-judge-that-learns.md), section 5.
- Not found: a study that separates "too many groups" from "too few" for shape indices.

## 2026-12-23 07:15: who built on KNOB-SynC? (while EX12 runs)
- One search in OpenAlex by meaning, 2019 and later, 15 titles and abstracts seen, none opened. **This was not a list of citations.**
- Same idea by others: Melnykov & Michael 2019, "Clustering Large Datasets by Merging K-Means Solutions" (DEMP-K; R package MergeKmeans, 2026), where the *user* picks the number from an overlap map; Cheng et al. 2023, k-means with natural density peaks and graph distance; Kober 2025, joins k-means groups whose radii overlap.
- Shin, Rinaldo & Wasserman 2019, "Predictive clustering" (arXiv 1903.08125): the size of a prediction set tells k *and* which groups to join. **A new way to choose the number that is not on our list; to be read next.**

## 2026-12-23 07:16: "Predictive clustering" read (Shin, Rinaldo & Wasserman 2019, arXiv 1903.08125; sections 1 to 5 from the PDF text)
1. **What it does.** Half the data makes the groups. On the other half: how far is each point from its nearest centre? Take the distance that covers 90%. Balls of that size around the centres form a region that holds a new point with probability at least .9, *for any distribution*. **Choose the k with the smallest region.** Balls that touch are one group, so joining comes for free.
2. **Why it can work.** The usual spread inside groups always falls with more groups; the size of this region falls and then rises again, because each new ball costs space.
3. **Shown on:** drawings only (4 clouds with noise, 3 stretched clouds, two shapes from 6 centres). **No benchmark, no scores.** k = 1 is allowed; not shown on data without groups.
4. **Limits.** The size of a region must be estimated by random points, which gets hard with many features. Whether balls "touch" is checked on data points and can miss weak links. Random ups and downs of the size can give a too large k; they add a bootstrap test for that.
**Use for us:** the size of the 90% region could be one more measure for *any* answer in the list, "one group" included, and it judges by points not used for the grouping. No measure we have does that. Not added to number 14 (its plan is fixed). Idea I44.

## 2026-12-23 08:55: which methods give good answers on real tables? (while EX13 runs; for component 2)
1. **Hennig 2021, "An empirical comparison and characterisation of nine popular clustering methods"** (arXiv 2102.03645; read in part: results on true classes, regression, discussion, technical notes). 42 real sets, 30 with known classes, yeast, glass, iris and a breast cancer set among them. **All methods were told the true number of groups.**
   - Mean AR over methods and sets **.28**; if the best method is picked for each set with the labels, **.46**. No method passes .5 on more than half of the sets.
   - Times best by AR: Gaussian mixture 8, mixture of t 5, mixture of skew t 5, clara (medoids) 4, k-means 3, average 3, complete 1, spectral 1, single 0. The author says the differences between k-means, clara and the three mixtures do not seem significant.
   - Which measure goes with better AR: groups that look Gaussian (.024, p .001), the only one the author calls safe; balanced sizes too, but this may come from the choice of sets.
   - The author's warning: the given classes need not be the best groups in the data, and recovery "cannot be reliably predicted" from measures of the answer.
2. **Murray, Browne & McNicholas, mixtures of skew-t factor analysers** (arXiv 1305.4301, read through the page reader, part). "Yeast .85" there means **2 of the 10 classes and 3 chosen variables**, against .6 for Gaussian mixtures. Not comparable with our yeast (10 classes, 8 variables). The same warning holds for other high yeast figures in papers.
3. Two web searches; nothing found that compares these methods on glass and ecoli without telling the number. One OpenAlex search failed (daily budget used up); to be repeated.

**What we take.** (a) Our list has Gaussian mixtures but no mixture of t, no skew t, no medoids: together best on 14 of the 30 sets there. Idea I45, for component 2. (b) "Looks Gaussian" as a measure for the judge: check first whether number 14's measures already hold it. (c) **On the goal:** our nine sets are easier than Hennig's thirty (our ceiling with labels is plain accuracy .838), but a stable .85 on real tables in general is not supported by anything read so far. To be told to the owner plainly.

## 2026-12-23 09:36: better answers for real tables, second search (while EX14 waits and runs)
- Four web searches; three papers opened as PDF text and read in part (result tables, discussion): arXiv 2011.09152 (skewed groups or transformed groups), 1507.07114 (starts for mixtures), 2012.00477 (feature weights). OpenAlex (daily budget) and the paper search (not signed in) did not answer.
- **Taken:** a mixture where all groups share one shape found the three Italian wines at AR .949 without being told the number; we never offered this kind. Models for skewed groups hardly differ from each other. The high figures for weighted features use settings that were supplied, so they are ceilings.
- All in card [C33](component-research/C33-answers-for-real-tables.md). Still open: mixtures of t read past the abstract; a search on glass and ecoli.

## 2026-12-23 10:05: deep research over all branches (while EX14 runs)
- Seven paper searches with Firecrawl, three with OpenAlex (one useful title). Read in part: arXiv 2612.30845, 2503.09134, 2606.10673, 2605.29933, 2509.25289, 2503.00127, 2512.06522; matching lines only: 2505.11904, 2004.13160; the rest abstracts.
- **Found:** ClusBench, practice sets modelled on 200+ real tables; accuracy of 11 methods on 48 real tasks, number not told (best mean .570); learned judges gain little on real data; path measure weak on real data when used alone.
- **Not found:** a study that trains a judge on real-like tables and checks it on unseen ones; a proof that sums over tree cuts find the number of groups better.
- Report: Clustering plan for unknown group number (`reports/Clustering plan for unknown group number.md`). Not searched: ecology, image segmentation, books, papers not in English.

## 2026-12-23 10:15: Torque Clustering read (while EX14 runs)
- Opened: arXiv 2004.13160 (method, pseudocode, rule for undoing joins, tables), and what arXiv 2612.30845 says about it. No new search.
- **Found:** where it fails, it returns hundreds or thousands of groups: the stopping rule breaks. We can use its tree and let our judge choose. Card [C34](component-research/C34-torque-as-extra-answers.md).
- Not read: the 2025 journal version, whose rule (largest gap, as described in arXiv 2503.09134) differs from the 2020 one (above both averages). Whether its tree adds anything to Ward's is open.

## 2026-12-23 10:35: is the gap statistic the right "one group" gate? No (while EX14 runs)
- **From our own files, which should have been read before the plan was written:** EX11's judge says "one group" on 35 of 35 empty sets. Its errors are elsewhere: "one group" instead of several on 71 made-up sets (mostly boxes and rings), several instead of one on 26 (curves 13, warp 7, rings 6). The gap statistic and BIC give one group for a round cloud but cut a ring.
- arXiv 2612.30845, Table 24: 15 or more methods recognise a round cloud and a flat square. That test is easy; it says nothing about curved shapes.
- Two Firecrawl searches, 16 titles and abstracts seen, none opened. **Leads:** Kpotufe & von Luxburg 2011, arXiv 1105.0540 (remove false branches from neighbour trees, with a guarantee for finite samples); warped mixtures, arXiv 1206.1846 (a bent cloud counted as one group; heavy to compute).
- Not found: a simple published test of "one curved group or several".

## 2026-12-23 10:55: EX11's errors weighed by AR lost, not only counted (while EX14 runs)
- New script `code/ex/trace14.py`, written before any EX14 result was fetched. On EX11 it gives the known counts (208, 132, 71, 26, 10).
- **EX11, AR lost on the 1,500 left-out sets:** one group instead of several 48.8, several instead of one 26.0 (together **74.8**); cut too fine 66.5; cut too coarse 41.4; right number, wrong shape 2.4. All: 185.1.
- **So "one group or several?" was the largest cause by AR lost**, though only 97 of 447 errors: each such mistake costs far more. The earlier list by number of sets hid this.
- Adding the two directions together is our choice. Taken apart, cut too fine is first and "one instead of several" second.
- On the 32 development sets it is 1 of 15 errors (1.0 of 6.6 AR lost), on the nine real sets none. Repairing it helps the made-up collection first.

## 2026-12-23 11:15: pruning neighbour trees, read for plan step 5 (while EX14 runs). Dead end
- Opened: Kpotufe & von Luxburg 2011, arXiv 1105.0540, 12 passages (rule, both theorems, one figure). Not the whole paper.
- **Rule:** two pieces are joined again if they meet at a density only a little lower. "A little" is a setting.
- **Its guarantee does not reach us.** It needs the setting to be at least 3 x 11 F x root(ln(2n/delta) / k), with F the highest density. For that to be below F itself (above it, everything becomes one group) and delta = .05, k must be at least 10,785 neighbours for 500 points, 11,540 for 1,000, 13,293 for 5,000: more neighbours than points. In their figure they use F / root(k), which is not covered by the theorem.
- **We had the idea already:** the 2014 version is in cards C16 and C19, and EX3 tested a relative of it (false groups on single rings).
- **What our own files offer instead:** AuToMATo (C26, EX10) was right on 34 of 35 empty sets and 64 of 72 thick shapes without groups, but said "one group" on five of the 32 sets that have groups. Too strict as a gate; as one measure among others the judge can weigh it. *Idea, not tested.* Cost in EX10: 6 s for 1,000 points per draw set, so about 2.5 processor-hours for 1,500 sets.

## 2026-12-23 12:26: one group or several? (after EX14)
- Two Firecrawl searches, 16 titles and abstracts; opened (7 passages each): arXiv 1502.02574 and 1808.08317.
- **Found:** the dip test on all pairwise distances is the only method in that comparison that leaves a single circle whole; comparing measures with luck data made for each set puts them on one scale, but the luck model must be chosen by hand.
- **Leads, abstracts only:** 1602.06687 (dip on distances), 2311.16614 (mud-pod), Sparse clusterability 2023 (doi 10.1186/s12859-023-05210-6), Helgeson et al. 2021 (doi 10.1111/biom.13376).
- Everything is in card [C35](component-research/C35-one-group-or-several.md).

## 2026-12-23 14:05: how HBCL and Bay's lab choose (the owner's idea, while EX15 runs)
- **Read in our own labs:** HBCL `gate.py`, `contextual_weights.py`, `System-Workings.md`, `Navigated-Evolution.md` (faults, round 5), READMEs of p16 to p28, p42 to p51; Bay's lab `System.md`, `Hypotheses.md`, `Results-Ledger.md`, e006 (4c, 4d, 4e, G), e010, e018, e024. Passages, not every page.
- **Paper searches (Firecrawl), 4:** default with a learned switch; safe improvement over a baseline; ranking against regression for algorithm selection; learned choice of clusterings. Two papers read in passages (1311.4319, 2210.17341), the rest abstracts.
- **Found:** both labs choose by comparing candidates, by evidence and by a calibrated gate; our judge scores each answer alone. The papers lean the same way but not strongly (HARRIS: no clear win).
- **Also:** a plain margin over HDBSCAN does not help (`look50.py`). Card C36, ideas I50, I51.

## 2026-12-23 14:08: second deep research, the plan after EX15 (the owner's request, while EX15 runs)
- About 15 Firecrawl searches, 11 papers read in passages, the rest abstracts. OpenAlex: three searches gave nothing new, two stopped at the daily budget.
- **Found:** three studies (2601.21656, 2505.10704, 2611.28335) show that varied practice data raises results on real tables. New first step after EX15: our own made-up tables, card [C37](component-research/C37-practice-tables.md).
- **Also:** pooled scaling, column weights and kernel PCA as extra answers (C33); repeatability and weighted silhouette for the short list (C36).
- **Against:** merging answers, special training for unseen data, ready-made transformers.
- Report: `reports/Clustering plan after EX15.md`; notes in `research_notes/`.

## 2026-12-23 14:38: exact recipes for the new answers (while EX15 runs)
- Read again for the steps, 8 passages each: arXiv 2508.07952 (column weights), PMC9202178 (EDO), arXiv 2604.22099 (kernel PCA).
- **Found:** SHARK's column weights are pooled scaling repeated until it settles, so one kind instead of two. EDO needs a mixture per column and a choice of "dominant" groups: more parts, not built.
- **Also:** in the kernel PCA study the hierarchical answer was the one with the best silhouette over several distances and linkages, so its gain is not that of Ward alone.
- Everything is in card C33, section 4b.

## 2026-12-23 15:21: exact recipes for the two choosing measures (while EX15 runs)
- Read again for the steps: arXiv 2606.00327 (CARVE, 8 passages), arXiv 2503.00379 (FIR, 6 passages). Recipes and our changes: card C36, 6b.

## 2026-12-23 18:02: how to test whether an answer repeats without breaking thin shapes (while EX16 runs)
- **Searches (Firecrawl), 3:** noise against subsampling; size of the parts, bootstrap against subsampling; density trees under gaps. About 36 titles and abstracts seen.
- **Read in passages:** arXiv 2006.08530 (Stadion: noise instead of resampling, stability between minus within groups), arXiv 2609.17892 (when gaps make the number of groups unknowable).
- **Leads, abstracts only:** 2604.13816 (silhouette over many parts), 2005.09048 (Persistable: density trees that are stable to changes), 1107.2379.
- Tried at once on 30 cut rings: card C36, 6b.

## 2026-12-23 18:35: third deep research, who solved the choice and which simple rules work (the owner's request, while EX16 runs)
- **Found:** no general solution. Learned choosing with many methods and measures is the branch that works best, and it depends on practice data like the target. Simple rules: none wins everywhere.
- **New for us:** a vote over all answers (2505.04464), Wemmert-Gancarski, point-biserial, DBCV (2511.05983, 2006.08530), stable splits inside groups (2006.08530), practice sets made to look like the given table (1906.04555).
- **Against:** one default or a plain average did as well as learned choosing on 838 medical tables (2311.05473, outliers).
- Report: `reports/Choosing clusterings without labels.md`; how each source was read: `research_notes/`. Our own comparison: `look58.py`, card C36, 6d.

## 2026-12-23 20:05: how to repair the choice itself (the owner's request, while EX17 is reviewed)
- **Tools:** Firecrawl's research search was not connected after the account changed; web search (5), Consensus (1), three papers read in passages.
- **Found:** choose by expected agreement weighted by the judge (Wade and Ghahramani 1505.03339; minimum Bayes risk). Idea I59, card C36, 6f. Not in our records before.
- **Nothing new for us:** UniForCE 2312.11323 (its pair test is in `dip.py`), HARRIS 2210.17341, special training for unseen kinds.
- **Against:** hierarchical clustering with confidence 2512.06522 assumes round Gaussian groups.
- **Lead:** Simpson's thesis 2025 (doi not noted, Figshare): which index works where, by measurable traits of the data [abstract].

## 2026-12-23 20:18: idea I59, main sources read further
- Wade and Ghahramani 1505.03339 [passages]: Binder's loss gives too many groups (9 and 12 for 4), variation of information gives 4. Error-span decoding 2512.07540 [passages]: gain shown with 256 candidates, not with 64 or fewer. Details and our test: card C36, 6g.

## 2026-12-23 21:14: learning the number of groups, varied practice data, lucky scores (the owner: "do more research on papers while the notebooks run")
- **Tools:** Firecrawl not connected; 7 web searches, 8 papers opened (6 readable: PLoS ONE 0227788, 2510.24318, 2605.18971, 2102.06940, 2210.03905, 1910.14134) [passages].
- **Found:** the number of groups can be learned from the order of merges in a tree, trained on made-up data only (Zalay 2020). Varied kinds of practice data, then long tails, help most (O'Prior). Table in card C38, section 2.
- **Tested at once:** correcting the judge's scores for their noise (`look62.py`, saved tables, two forest seeds): no gain on tables (c = 1: 0.000), worse on rings, gauss and tails (-.017). Dropped.
- **Not found:** a learned judge of clusterings that scores the list as a whole.

## 2026-12-23 21:34: which new measures could tell the number of groups (the owner: "do more research on papers while the notebooks run")
- **Tools:** Firecrawl's paper search refused the login (401), so web search: 8 searches, 7 papers opened, 6 of them readable. Read through a reading tool, not word by word: figures must be checked in the paper before they are quoted elsewhere.
- **Read:** 2009.00921 (adequacy), 1502.02574 (no-groups model with skewed columns), 2409.16218 (PoAC), 2602.18348 (which measures matter), 2509.25289 (ClustRecNet), 2002.01822 again (calibrating against random groupings), PLoS ONE 0227788 again (how HLR writes a tree as a picture). TabK's PDF could not be read this time; earlier notes in C28.
- **Found:** card C38, section 2. New: "the smallest number of groups that could have produced the data".
- **Not opened:** a 2026 paper on predicting methods over 94 OpenML sets (only a news page, 403); a thesis from Madrid on learned thresholds (no connection).
- **Tried at once:** HLR's idea on our own sets, `look64.py` (idea I62). **21:34: does not work on our sets** (right on 13 to 15% of unseen kinds; the judge gets no better), dropped.

## 2026-12-23 22:43: needless cuts, varied practice data (while EX18's measuring runs)
- **Tools:** 3 web searches, 3 papers opened in arXiv's web version [passages]; PDF addresses give no text.
- **Read:** 2609.01958 (new: a group's significance as a likelihood ratio above its border), 2601.21656 and 2611.28335 again (what each kind of practice data is worth). UniForCE 2312.11323 was found again; known since C31.
- **Used:** card C38, section 7, idea I65, `look68.py`.
- **Not found:** a study of whether long-tailed practice data stops needless cuts on real data.

## 2026-12-23 23:56: number of groups with long tails (before EX19)
- **Tools:** 1 web search [abstracts and passages]. **Found:** 2009.00921 (known), 2309.08468 and 2005.01404 (new to us, not opened in full), 2605.08995 (elliptical mixtures for long tails, no choice of the number seen).
- **Not found:** a bootstrap for the number of groups that resamples each group's own radii. **Used:** card C38, sections 8 and 9.

## 2026-12-24 00:35: columns that separate the groups, and physics (the owner's two ideas, while EX19 runs)
- **Tools:** 8 web searches [abstracts, passages]; 6 arXiv papers opened in the web version and read through a summary: 2604.19091, 2503.00379, 2606.14592, 2603.19840, 1811.00102, 2611.22000.
- **Found:** k-means and PCA are one problem relaxed (Ding and He 2004); a group splits at temperature 2 x its largest covariance eigenvalue (Rose 1990), so SVD and heat give the same quantity; the longest-living grouping as the right one (1811.00102, 13 of 14 sets).
- **Not found:** anyone judging an answer by whether different methods agree on the **columns**. One evening's search, not proof that it is new.
- **Used:** card C39, ideas I67, I68, `look70.py`, `look71.py`.

## 2026-12-24 00:40: magnets, and other defined properties of groups
- **Tools:** 5 web searches [abstracts, passages]; cond-mat/9702072 and 1810.02529 opened in the web version, read through a summary [passages].
- **Found:** full recipe for magnets (card C39, section 10) and its known weakness, groups of unequal density; list of defined properties (section 12).
- **Not found:** closure used to score groupings of ordinary data tables; no benchmark of magnets against many methods.
- **Used:** `look72.py`, idea I69.

## 2026-12-24 00:52: equations of groups, prediction by the big picture
- **Tools:** 2 web searches [abstracts, passages], none opened in full. **Found:** GPCA (1202.4002), Markov aggregation (Geiger 2204.13896), entrograms (1711.01987), and that finer groupings do not always lose less information (1804.00910).
- **Not found:** a rule for the number of states. **Used:** card C39, sections 15 to 17, `look73.py`, `look74.py`, ideas I70, I71.

## 2026-12-24 01:06: entropy ladder and dissipative structures (the owner's ideas)
- **Tools:** 11 web searches (one in extended mode) [abstracts, passages]; 2311.04036 and 1907.04463 opened in the web version, read through a summary.
- **Found:** map equation as the balance of two entropies; MCL as a flow with spreading and sharpening. **Not found:** a clustering method named after dissipative structures; MCL's own statement on large groups (thesis not opened).
- **Used:** card C40, `look75.py`, `look75b.py`.

## 2026-12-24 01:16: learned cut of a tree (card C41)
- **Tools:** 2 web searches [abstracts, passages]; card C30 read again. **Found:** the recursion is known (Bayesian clustering, HDBSCAN's excess of mass, FOSC). **Not found:** quality of a group learned from examples and then cut by recursion.
- **Used:** `look76.py`.

## 2026-12-24 01:55: which practice data (before a new EX20)
- **Tools:** 2 web searches [abstracts, passages]. **Found:** diversity of made-up data helps most on unseen kinds (2412.02980, language models); weighting the worst kinds (group DRO, 1911.08731) is often no better than plain training on new domains, and is weak with few domains.
- **Not found:** either question for clustering or for forests. **Used:** error-classes, idea I74.

## 2026-12-24 02:15: category columns; measures for thin shapes
- **Tools:** 5 web searches [abstracts, passages]; 2203.16287 and 2503.00127 in the web version, read through a summary; 2511.19755 gave no text.
- **Found:** Hennig and Liao's half weight for category variables; KAMILA best in a benchmark with the number given. DISCO is a silhouette over largest jumps: **already read (C27) and already in the judge as `path`**, so nothing to build.
- **Not found:** how category columns disturb a choice among many answers, or the number of groups. **Used:** card C42, `mixed.py`, `look79k.py`.

## 2026-12-24 03:55: stretched groups cut in slices
- **Tools:** 1 web search [abstracts, passages], nothing opened. **Found:** Hennig 2010, joining the parts of a mixture that are not separated (misclassification, dip, ridgeline, prediction strength); the same after a factor model (MOBSynC). **Not found:** the slicing of k-means as a problem of its own.
- **Used:** idea I75, not built.

## 2026-12-24 04:57: joining slices, second look
- **Tools:** 1 web search [abstracts, passages]; cards C24, C31 read again. **Found:** DEMP-K (Melnykov and Michael 2020) joins the parts of a k-means with too many groups by closed-form overlap; no results on real data seen. Hennig: joining needs a chosen idea of a group, the data alone do not decide. **Not new for us** (C31, EX13).

## 2026-12-24 07:35: one-way (monotone) forests
- **Tools:** 1 web search [abstracts, passages]. **Found:** one-way rules can help when they match the truth and cost when they do not (credit data, 2512.17945). **Not found:** any test on kinds of data never practised on. **Used:** ideas I76, I77.

## 2026-12-24 07:55: telling the judge what kind of data it has
- **Tools:** 2 web searches [abstracts, passages]. **Found:** measures of the whole set are common in choosing a clustering method (AutoClust, ML2DAC, PoAC 2409.16218, already in C38); no single index is trusted everywhere; indices with a connection term for thin shapes (S1568494611004972).
- **Not found:** a rule that detects thin or round data and then changes the weight of the measures; agreement split by the type of method. **Checked in our own code:** five measures of the whole set are already in the judge.
- **Used:** ideas I76 (corrected), I78.

## 2026-12-24 09:09: the suggestion step in HBCL (the owner's pointer)
- **Read:** HBCL's own code and experiments p18, p20, p22 and four documents (read-only). **Found:** formula, strengths, what failed. Card C36 had taken the gates and missed this step. **Used:** card C43, idea I79.

## 2026-12-24 09:13: adding a hint to a finished score (the owner: "do a deep research on this")
- **Tools:** 4 web searches (one in extended mode) [abstracts, passages]; 2204.11051 opened in the web version, read through a summary; HBCL's `memory_rescaling.py`.
- **Found:** πBO, shallow fusion, logarithmic pools: the same step in three other fields. **Not found:** which form is better on unseen kinds of data. **Used:** card C43, sections 5 and 6; `ex23m.py`, `ex23.py`.

## 2026-12-24 09:40: a better way for each part of EX23? (the owner)
- **Tools:** 10 web searches (two in extended mode) [abstracts, passages]; 2510.15013 and 2603.09947 opened in the web version, read through a summary; 2612.30845 read as PDF text (results table, discussion, conclusion).
- **Found:** a benchmark of 50 ways to find the number of groups, three days old; disagreement as a sign of being unsure; regularised map equation.
- **Not found:** a proof or test for overruling a judge only when its lead is small; ranking against regression for choosing groupings; a better tool than magnets for thin shapes.
- **Used:** card C43, section 8 (proposals); ideas I81, I82.

## 2026-12-24 11:16: paper check of ClusBench
- **Tools:** 1 web search, 6 pages (paper, repository, names, provenance, CLUBench, PMLB), read through a summary. **Found:** licence, 278 names, copies and not real tables, our nine sets inside. **Not found:** a test of practising a judge on it. **Used:** card C44.

## 2026-12-24 14:43: EX24 read
No new papers. The suggestion form (card C43, from HBCL) is now supported by our own data for one signal: +.007 over no hint, +.011 over columns.

## 2026-12-24 16:09: do extracted facts help to group news, and how do archives work? (the owner)
Report: `reports/Facts for grouping news events.md`. Nine sources, seven of them in passages. Action and time carry most, place and people little (gun crime corpus, and our 013). Systems group by words and time, then read the facts from the group. Proposal: facts decide only doubtful pairs. Idea I84.

## 2026-12-24 18:31: how to raise the news grouping score (the owner)
Report: `reports/Raising the news grouping score.md`, card C46. Main find: HLGD, 20,056 public headline pairs with our definition of an event. Second: a sentence model beside the words (needs the owner: neural network, and headline text on Kaggle). Third: the cut from the silhouette, without labels.

## 2026-12-24 19:34: meaning without a neural network
Two searches. SVD on our own articles: already tried twice by the main project, no gain; only slight gains reported elsewhere. Chosen: GloVe word vectors, weighted means (card C47).

## 2026-12-24 19:38: published methods for grouping news, first round
Linger 2020 (page summary), Lauren 2026 (passages), the main project's own deep dive. List of methods with state: [methods-from-papers.md](methods-from-papers.md); card C48.

## 2026-12-24 19:44: published ways to compare articles
Three searches, card C49. Main find: relevance models for story link detection (Lavrenko 2002), enrichment of short stories by their closest neighbours. Warning: expansion harms strong rankers (Weller 2023). TF-IDF beats word vectors on short news (Sitikhu 2019).

## 2026-12-24 21:23: who else does this, and how well
Card C50, table of published scores. Read in passages: 2506.01488, 2101.11059, 2612.02360, 2011.12249. Finds: words with time are a hard baseline to beat (.917 against .948 with an adapted language model on Miranda); language models without training do badly on the Gun Violence Corpus mentions (.384, .411); no article-level score found there.

## 2026-12-24 21:34: the strong news models taken apart
Card C51. Passages of 2612.02360, 2101.11059, 2304.04099, 2309.06192, 2001.04139; abstract of 2105.05391. Finds: words and time carry most of the score; a language model helps beside the words after training on event pairs, untrained it can harm; all strong systems read the whole article.

## 2026-12-24 21:44: a language model as a measure of likeness
Card C52. HBCL read in passages; 2612.25077 and 1801.03844 abstracts. Finds: scoring a text by how well another predicts it is an old method for this task; adding related words by vectors gave others no significant gain.

## 2026-12-24 21:58: Bay's lab read as a set of modules
Card C53. Finds: the tagger reads our news well (17,235 articles in under half a minute); support of a combination and power-law forgetting are the two parts that aim at known errors (E81 near things joined, late reports).

## 2026-12-24 22:19: paraphrases from papers that report one event
Card C54. Shinyama 2002 (search summary), 0912.3747 (abstract). First look: 370 pairs learned from 1,094 events, among them hc = high court, ceasefire = truce.

## 2026-12-24 22:29: navigating the space
Card C55. Passages of 2605.23821, 2607.26369, 2512.01868; abstracts of 2406.01506, 2008.02217, 2311.13110, 2105.10446, 2309.08600, 2503.17547, 2602.11881, 2409.14507, 2609.30576, 1808.01175. Finds: levels come out of plain word counts; time as rotation gives our fading; attention at endless sharpness joins the closest pair first, which is nearly our recipe.

## 2026-12-24 22:50: articles as sets of vectors
Card C56. Passages of 2105.14403, 2306.04116, 2403.13291, 2410.19931; abstracts of 2004.15003, 2004.12832, 1906.10827. Finds: averaging = matching every word with every word; attention can solve the matching by gradient descent; in many directions matching falls back to shared words unless the vectors are good.

## 2026-12-24 23:25: why matching works
`Abstractor/docs/WHY-IT-WORKS.md`. Abstracts of 2603.21437, 2512.12458, 2005.00181, 2508.21038, 2603.29519, 2601.20844, 2604.27398; Markman and Gentner 2000. Finds: proofs that averaging dilutes and that matching keeps neighbours stable; trained models survive averaging.

## 2026-12-24 23:43: likeness in many directions
Card C57. Abstracts of 2309.04823, 2111.08366, 2601.03435, 1905.10650, 1905.09418. Finds: comparing stories facet by facet agrees better with people; few heads do the work.

## 2026-12-24 23:44: layers kept apart
Card C57. Passages of 1408.2925; abstracts of PMC4690346, PMC5809009, PMC5125641, 1807.03602, 1610.07126, 1706.06613, 1711.08611, 2406.10984, 2109.04404. Finds: the idea is a multilayer network; the map equation (our entropy ladder) exists for layers; adding up helps when layers repeat each other.

## 2026-12-25 00:14: one rule at every size
`Abstractor/RECURSIVE.md`. Abstracts of 1906.10827, 1803.00179, 2401.18059, 2610.06902, 1809.09632, 2412.12988, 2612.24768. Finds: nested matching exists for two levels; recursive trees of text exist with language models; physics calls the principle coarse-graining.

## 2026-12-25 00:17: the recursion, longer search
`Abstractor/docs/surveys/recursive-structure.md`. The nested block model (1310.4377; text 1708.01677) already has the recursion with an entropy rule. Correction of the entry before: only the combination was not found.

## 2026-12-25 00:36: grouping again inside a group
`Abstractor/docs/surveys/zoom-in.md`. Two-stage news work (Yang 2002, Kumaran and Allan 2004) beat one stage; cell biology does it recursively and warns of over-clustering; going up is safer than going down alone (2306.00833). Mostly abstracts.

## 2026-12-25 01:25: word n-grams
Card C62; abstracts of 2210.04261, 1112.6222, 1406.6312. N-grams find copies; neural models beat them.

## 2026-12-25 02:13: what reaches .80?
`Abstractor/docs/surveys/above-80.md` (helper; how each source was read is marked there). No system without a network found with .80 over pairs on data like ours. Best bets: more true pairs, a learned rule for joining groups, a map from headline to body.

## 2026-12-25 08:14: one event or a step of a story
`Abstractor/docs/surveys/event-or-story-step.md` (helper; reading marked there). Names, places and verb lists did not carry it elsewhere either; teaching a model "same event?" matters more than its size. Counted here: look105.

## 2026-12-25 08:32: finding the leak in a chain of parts
Card C69. Perfect parts one at a time (1611.08309); branches cut at different heights (Langfelder 2008, 2606.18972, 2512.08741); mixing scores of different scales (2210.11934, Nandakumar 2008). Abstracts.

## 2026-12-25 08:50: words with several meanings, attention without a network
Card C71. A word vector is the sum of its meanings (1601.03764); attention is a step downhill (2603.06875) and washes out when repeated (2103.03404); few heads matter (1905.09418). Abstracts.

## 2026-12-25 09:45: public news for both tests
Card C73. Miranda 1809.00540 (test 8,726 articles, 222 stories; F1 .941), News Category 2209.11429 (CC BY 4.0), USTORY and SCStory repositories (copy of the stream, two more sets not taken).

## 2026-12-25 10:29: trained vectors for places, people and things
Card C74. Wikipedia2Vec 1812.06280, Neural Attentive Bag-of-Entities 1909.01259 (dictionary, entity vectors, attention), word2vec Google News. Abstracts.

## 2026-12-25 11:09: an AI as judge of groups
Card C75. AutoRankCS 2612.04124 (two questions: belongs together, split apart), 2503.06778 (AI helps with event labels, not good alone). Abstracts. Google AI Studio prices page read: free tier exists, its content may be used by Google.

## 2026-12-25 11:18: news sorted into events by people
Survey [labelled-news](../Abstractor/docs/surveys/labelled-news.md). Best: OG2021 (2502.06648), 4,009 English articles in 729 events, sorted by people; then SemEval 2022 task 8, Football Coreference Corpus, ECB+.

## 2026-12-27: JEPA world models
Card [C91](component-research/C91-jepa-prediction-as-the-ladder.md). Searched with OpenAlex (six searches). Passages: I-JEPA 2301.08243, LeJEPA 2511.08544, slow features 2211.10831, stepwise learning 2303.15438, regimes 2511.09783, Predictive Closure 2610.27364, H-JEPA 2610.06805, JEPA Paradox in Language 2607.23531. Abstracts: 2407.03475, 2607.12547, zenodo 25596278 and 23890657, slow feature analysis 2002, slowness and predictability 2018.

## 2026-12-27: looking ahead, component 1 of LOOP-PREDICT
Card [C92](component-research/C92-look-ahead.md). OpenAlex, four searches (one found nothing), and one paper search. Passages: TICA of random walks (doi 10.1021/acs.jctc.1c00273), IVAC 2007.08027. Abstracts: Pérez-Hernández 2013, McGibbon 2015, Huang 2009, Schreiber 1996, Harris 2020. Title only: PCCA+ 2013.

## 2026-12-27: luck for time data, and the parts of JEPA
Card [C93](component-research/C93-luck-with-memory.md): five searches (OpenAlex, one refused for load, one with nothing fitting; paper search). Passages: Schreiber and Schmitz chao-dyn/9909037, Liégeois 2021. Abstracts: Prichard and Theiler comp-gas/9405002, Kugiumtzis physics/9905021, Cliff 2003.03887.
Card [C94](component-research/C94-jepa-taken-apart.md): passages of 2306.02572, 2102.06810, 2105.04906, 2603.19312, 2512.24497, 2602.03604, 2506.09985, 2610.02344.

## 2026-12-27: entropy, description length and levels
Card [C95](component-research/C95-the-entropy-ladder-as-one-equation.md). OpenAlex: structural entropy, description length and hierarchy, near-decomposability; paper searches on the no-hypercompression inequality, on annealing, on switching series. Passages: 1908.08484, PMC11495616, 2010.07955, physics/0303011, 1310.4377, survey doi 10.24963/ijcai.2025/1183. Abstracts: Wallace and Kanade 1990, Simon and Ando 1961.

## 2026-12-27: what holds a whole together
Card [C96](component-research/C96-two-forces-one-equation.md). Four searches (info-clustering, minimum information partition, early warning, high-order dependence). Passages: 1605.01233, doi 10.1371/journal.pone.0201126, PMC4583305. Abstracts: 0809.1605, Lenton 2012, 1806.09373.

## 2026-12-27: the ladder both ways
Card [C97](component-research/C97-the-ladder-both-ways.md). Five searches (pruning from below, context tree weighting, Bayesian trees, jump models, partition tree weighting). Passages: 1711.09220. Abstracts: Willems 1995, 1211.0587, 1203.3468, 2509.26029, 2402.05272.

## 2026-12-27: the two forces, names and laws
[Survey 14](survey-14-the-two-forces.md). Fifteen searches (OpenAlex and papers). Passages: PMC10941977, 2206.06477, PMC12385218, 2106.06511, 2003.00381. Abstracts: Lawrence and Lorsch 1967, Tononi 1994, 2403.07618, works on the holon and on Simon 1962. Not reached: full text of Tononi 1994, Koestler 1967, Simon 1962; no record found for Watanabe 1960.

## 2026-12-27: e-means
Card [C98](component-research/C98-e-means.md). Three searches (papers, OpenAlex, web). Passages: 2611.09501 (version 1), 2611.22065, 2611.18238, 2612.10064, 2611.29241. Abstract: 2611.36708. Seen in the lists, not read: 2611.39057, 2603.20009, the benchmark KEO (Zenodo), the package `emeans`.

## 2026-12-27: the price of a place
Card [C99](component-research/C99-the-price-of-a-place.md). Three searches (price of a cluster by its own size; walks and unit roots). Passages: 1710.07954. Abstracts: doi 10.1109/TCYB.2014.2298401, 1211.6451.

## 2026-12-27: real movement
Card [C100](component-research/C100-real-movement.md). Two searches of papers, pages of both data sets at UCI. Passages: 2402.14041, 2611.03039. Abstract: PMC4029702.

## 2026-12-27: own spread
Card [C101](component-research/C101-own-spread.md). Three searches (unequal spreads; switching states and too many of them; likelihood without limit). Abstracts only: 2612.11344, pmid 7786997, PMC2953822, 0905.2592, 1405.0377.

## 2026-12-27: the two forces on news
Card [C102](component-research/C102-two-forces-on-news.md). Two searches (Bayesian trees of documents; events in news). Abstracts: 1301.3899, cs/0606069; one paragraph of PMC6582336.

## 2026-12-27: do more items make more groups?
Card C102, section 6. One search. Abstract: 1506.06101. Passages: PMC4750551, PMC10041359, PMC9203419. Abstract: 2207.14717.

## 2026-12-27: why big groups break
[Survey 15](survey-15-why-big-groups-break.md). Seven searches in papers, two in OpenAlex without a hit. Passages: 1506.06101, 1107.1155, 1811.00102, PMC4750551, PMC10041359, PMC8153611. Abstracts: 1108.4244, physics/0607100, doi 10.1109/TSMCB.2008.2004559, 1606.03561, 1803.00189, 2506.00277, PMC2919907, 1512.00792.

## 2026-12-27: many ladders
[Survey 15](survey-15-why-big-groups-break.md), section 9. Four searches. Abstracts: pmid 21377146, 1512.01272, doi 10.1109/TPAMI.2013.180, 0910.0165, doi 10.1103/PhysRevE.108.054308, 2005.13977, 0810.1355.

## 2026-12-27: steering a grouping
[Idea book](IDEA-BOOK.md) O14. One search. Abstracts: 2303.00522, 2412.13690.

## 2026-12-27: H-JEPA again, and vectors that lie too close
Card [C104](component-research/C104-answers-too-close.md). Five searches. Passages: 2610.06805, 2609.37644; Foca 2026, zenodo 25596278 (12 of 21 pages fetched, the first part read). Abstracts: 1702.01417, 2103.15316, 1411.4166, 1605.07766, 1706.00374.

## 2026-12-27: new people and the hidden Markov model
Card [C105](component-research/C105-new-people-and-the-real-rival.md). Two searches, pages of both data sets at UCI. Abstracts: PMC8659926, PMC10006863, 1701.08673, 2411.18826.

## 2026-12-27: a few labels choose the ladder
[Idea book](IDEA-BOOK.md) O21. No new search; abstracts of the search for O14: 2303.00522, 2611.36003.

## 2026-12-27: the first moment after a gap
Card [C106](component-research/C106-the-first-moment-after-a-gap.md). No search; found by calculation.

2026-12-27 17:24, card C107: merging and names in news clustering. Read in passages: 2204.13418, 1607.05142. Finds: a taught merge step helps across languages; names help only after cleaning.

2026-12-27 18:01, card C108: page of the Olympics set with text (CLARIN 11356/1921) read: academic login, licence ACA ID-BY-NC-INF-NORED; not usable on Kaggle.
