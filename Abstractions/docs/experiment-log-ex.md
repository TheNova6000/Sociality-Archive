# Experiment log: EX (the overnight loop)

> **Guide.** *What:* Record of past work. *Use it when* you ask how a result came about. *Watch out:* history: read, do not rewrite.

Rules and state: [LOOP-EX.md](LOOP-EX.md). Newest entry last. Predictions are written before the run; results are added under them. All development unless it says otherwise. `code/lab.py check` fails if an entry lacks its card link, predictions or pre-mortem, or, once it has a result, its ledger row, index row and card line.

## EX1: Can a judge without labels choose between three methods well enough to beat always using HDBSCAN?
Opened 2026-12-22, before any code. Card: [C17](component-research/C17-many-methods-one-judge.md).

**What changes / what is held.** The proposers are the ones of A12, unchanged: HDBSCAN with smallest group 1% (H), Gaussian mixture + BIC (G), k-means + silhouette (K). Only the way of choosing one answer changes. Sets, score and solved mark (AR ≥ .95) as in A12.

**Judges**
| Judge | Picks the answer with the best |
|---|---|
| always-H | (baseline) |
| sil | silhouette |
| dbcv | DBCV |
| dunn | near-neighbour Dunn, 25 neighbours, smooth minimum, no divisor |
| a1 | calibrated within-group distance + Pearson |
| a2 | calibrated border separation + widest gap |
| stab | agreement (AR) between the answer and the same method refitted on 10 random halves |
| vote | mean rank over sil, dbcv, stab |

"No groups" is returned when H and G both find one group (K cannot say it). Ties go to H, then G.

**What was already seen.** A12: H solves 14, G 6, K 8; a perfect pick 19. The sets where the pick matters: a1, a2, a3, engytime (G or K right, H wrong), x3 (only K right), and every set only H solves. No judge score has been seen on any set.

**Predictions** (32 development sets, seed 8101)
- **P1.** The three proposers reproduce A12 exactly: 14, 6, 8, and a perfect pick of 19.
- **P2.** sil solves 7 to 11, fewer than always-H.
- **P3.** dbcv solves 13 to 16.
- **P4.** a1 solves 7 to 12 and a2 solves 12 to 16.
- **P5.** dunn solves 9 to 14.
- **P6.** stab solves 10 to 15.
- **P7.** The best judge solves 15 to 17: more than always-H, less than the perfect pick.
- **P8.** On data with no groups, the pick returns groups in more than 40% of cases overall, mostly on shapes that are not Gaussian.

**Pre-mortem: how could this look good and be wrong?**
1. Seven judges on 32 sets: the best one is partly luck. A lead of one or two sets proves nothing.
2. A judge may only be learning "take H". So how often each proposer is picked is reported.
3. H gives its noise points to the nearest group before judging. That can put stray points in groups and make the gap index look bad for H.
4. Our own DBCV may be wrong. Self-check: two far blobs score near 1, wrong answers lower, two rings prefer the ring answer.
5. Silhouette judges K, which was itself chosen by silhouette: K has an unfair advantage there.
6. Stability with the number of groups fixed is easier than finding it again.
7. The tuned 1% of H was picked in A12 as the better of two settings, on these same sets. So 14 is itself a little optimistic, which makes the baseline harder, not easier.

**What each outcome means.** A judge at 16 or more with few losses: keep it, test on the panel. All judges at or below 14: choosing between final answers is too crude, and the next question is the number of groups. a2 good on shapes and a1 good on round groups: the next question is how to choose between a1 and a2.

**Build and tests (21:44).** Code: `code/ex/judges.py` (self-check passes: tree length against SciPy, two far blobs, two rings, tiny and duplicate data), `code/ex/ex1.py`. Whole program run on 4 made-up sets and 7 kinds of empty data (55 s, `results/ex/standin/ex1.json`). Seen there, before the real run: H returned groups on 6 of 7 kinds of data with no groups. No prediction was changed.
Timing: judges take under 1 s per answer at 3,000 points; calibration about 36 s per set here. **Expected on Kaggle: 15 to 35 minutes.** Sent 21:44 as `levels-dev-ex1`, version 1.

**Result (22:15).** Kaggle ran 28.5 minutes, no errors. Source: `results/ex/kaggle-ex1.json`. Recounted by a second program, `code/ex/recount1.py`: same figures.

| Judge | Solved of 32 | Mean AR | Took H / G / K | Gained against always-H | Lost |
|---|---|---:|---|---|---|
| always-H | 14 (95% CI 28 to 61%) | .78 | 32 / 0 / 0 | | |
| **dunn** | **16 (34 to 66%)** | .76 | 18 / 3 / 11 | a1, engytime, x3 | chameleon_t5 |
| dbcv | 15 (31 to 64%) | .74 | 21 / 4 / 7 | a1, a2, a3 | chameleon_t5, stripes |
| a2 | 15 (31 to 64%) | .74 | 23 / 2 / 7 | a3, engytime | chameleon_t5 |
| stab | 15 (31 to 64%) | .73 | 9 / 7 / 16 | a1, a2, a3, engytime | atom, chameleon_t5, square |
| vote | 14 (28 to 61%) | .69 | 9 / 3 / 20 | a1, a2, a3, x3 | atom, chameleon_t5, square, stripes |
| sil | 8 (13 to 42%) | .56 | 4 / 0 / 28 | a1, a2, a3, x3 | 10 sets, all shapes |
| a1 | 6 (9 to 35%) | .56 | 9 / 3 / 20 | x3 | 9 sets, all shapes |
| *perfect pick (a ceiling, uses the labels)* | *19* | | | | |

**Data with no groups** (7 kinds, 5 each): every judge, always-H included, returned groups on **30 of 35** (86%, 95% CI 71 to 94%). Only the 10-feature Gaussian was called empty. H found groups in the 2-feature Gaussian and the long Gaussian every time, where G correctly found one.

| Prediction | Found | Verdict |
|---|---|---|
| P1 proposers as in A12 | identical on every set | Held |
| P2 sil 7 to 11 | 8 | Held |
| P3 dbcv 13 to 16 | 15 | Held |
| P4 a1 7 to 12, a2 12 to 16 | 6 and 15 | **Failed** for a1 (worse), held for a2 |
| P5 dunn 9 to 14 | 16 | **Failed** (better than we thought) |
| P6 stab 10 to 15 | 15 | Held |
| P7 best judge 15 to 17 | 16 | Held |
| P8 groups on more than 40% of empty sets, mostly not Gaussian | 86%; 20 of the 30 not Gaussian | Held |

**How sure is the gain?** dunn wins 3 sets and loses 1 against always-H. A two-sided sign test gives p = .63, and dunn is the best of seven judges. **So it is not shown that any judge beats always-H.**

**Errors traced** (for dunn, 16 sets not solved)
- **13: no proposer solved it**: chameleon_t4, chameleon_t8, graph, isolation, labirynth, mk2, mk3, mk4, parabolic, s2, s3, s4, x2. No judge can fix these.
- **3: the judge** took the wrong answer: a2 and a3 (took H, which merged close round groups), chameleon_t5 (took k-means with 2 groups instead of the right 6).
- dunn has no term for what is inside a group, so an answer with fewer, wider groups can win. That fits all three; it was expected in card C17 and is not tested separately.
- Empty data: the proposers, not the judge. There was nothing right to choose.

**Verdict.** Not adopted. dunn is kept as the **candidate judge**; it has not been run on the 9-set panel. Choosing better can add 3 sets at most; better proposers could add 13. **Next: more proposers (branch C).**

*Seen afterwards, so an idea and not a result:* G finds one group on 15 of 35 empty sets and on none of the 32 development sets. "If G finds one group, say no groups" would cut the false finds from 30 to 20 at no cost here (idea I24).

## EX2: Does Lumbermark's tree, with the number of groups chosen without labels, beat always using HDBSCAN?
Opened 2026-12-22 22:19, before any code. Card: [C18](component-research/C18-lumbermark-without-k.md). Branch C (more proposers), with a first look at B (number of groups). Aimed at error E40.

**What changes / what is held.** One new proposer, L: Lumbermark written by us from the paper, f = .25 and M = 5 as its author recommends, no tuning. Cut into 2 to 60 groups. H, G and K and their judge scores are taken from the EX1 file, unchanged.

**Ways to choose the number of groups** (all fixed now)
| Name | Takes the k where |
|---|---|
| **gap** (main) | the last edge cut is longest compared with the next edge that would be cut |
| dbcv, dunn, sil | that index is best over the cuts |

Then a pool: H, G, K and L-with-gap, chosen by the EX1 candidate judge (dunn), "no groups" when H and G both find one.

**Baselines.** Always-H 14; EX1's dunn pick over H, G, K 16; published Lumbermark told k 22.

**What was already seen.** The published L answers solve 22 told k (A12). No score of L with a free k has been seen. In EX1 dunn liked answers with too few groups.

**Predictions** (32 development sets; L uses no chance)
- **P1.** Our L agrees with the published one at the same k: AR ≥ .95 on at least 28 of 32 sets.
- **P2.** Our L, told k, solves 20 to 24.
- **P3.** The best k for each set, found with the labels (a ceiling), solves 22 to 26.
- **P4.** gap solves 12 to 18.
- **P5.** dbcv solves 12 to 17; dunn 8 to 14; sil 7 to 12.
- **P6.** The pool with L solves 15 to 20.
- **P7.** gap returns groups on all 35 empty sets, because it has no way to say "none".

**Pre-mortem: how could this look good and be wrong?**
1. f and M were chosen by the author on this battery, so L's quality here is partly tuning by someone else.
2. Four ways to choose k: the best of four is partly luck. gap is named as the main one before the run.
3. Our code may differ from the published method. P1 checks it against the author's own answers.
4. The smallest allowed size shrinks as groups are added, so a later cut can be longer than an earlier one. Then the gap can point at a late, odd k. The chosen k is saved for every set.
5. The gap may find a true but coarser level than the labels. That is a "wrong level" and not a wrong grouping, and it will be reported apart: is the labelled answer another cut of the same tree?
6. The pool judge prefers few groups, so L's good answers may not be picked.

**What each outcome means.** gap above 16 with P1 held: L becomes the main proposer, then the panel. Ceiling high but gap low: the number of groups is the problem, next is branch B. P1 fails: fix the code before believing anything.

**Built and tested (22:20, before the real run).** `code/ex/lumber.py` (the method) and `code/ex/ex2.py` (the run). Self-checks pass: four far groups, two rings, unequal sizes, nested answers, equal points, very small sets, and the first cut against a slow search over every edge. The stand-in run is complete with no errors; it already shows groups found in all 7 empty kinds. `judges.py` got one helper so the neighbours are found once; a check shows the same value.
**Expected time:** measured here, tree and cuts take .9 s at 4,000 points and one cut's three scores .2 to .4 s. At 9,000 points that is about 5 times more, so about 2 minutes for the largest set and **under 10 minutes in all** on Kaggle.
**The pool** (H, G, K and L-with-gap) is judged here afterwards, from the EX1 and EX2 files. The empty data is the same draw as in EX1.

**Result (22:30).** Kaggle ran 3.4 minutes, no errors. Source: `results/ex/kaggle-ex2.json`. Recounted by `code/ex/recount2.py`, which works out every choice of k again: same figures.

| L with k chosen by | Solved of 32 | Mean AR | Gained against always-H | Lost |
|---|---|---:|---|---|
| always-H (baseline) | 14 (95% CI 28 to 61%) | .78 | | |
| **gap** (main) | **15 (31 to 64%)** | .75 | isolation | none |
| dunn | 11 (20 to 52%) | .56 | mk2, parabolic | 5 sets |
| sil | 9 (16 to 45%) | .64 | a2, a3, parabolic, x3 | 9 sets |
| dbcv | 8 (13 to 42%) | .66 | none | 6 sets |
| Pool: H, G, K, L-with-gap, chosen by dunn | 15 | .74 | isolation | none |
| *told k (not a fair comparison with the rows above)* | *22 (51 to 82%)* | *.91* | *8 sets* | *none* |
| *best k, found with the labels (a ceiling)* | *23* | *.94* | *9 sets* | *none* |

**Ceilings with the labels:** H, G, K together 19; with L-with-gap 20; with L at any k **25**.
**Data with no groups:** all four rules return groups on **35 of 35** (95% CI 90 to 100%). The pool: 30 of 35, as in EX1.

| Prediction | Found | Verdict |
|---|---|---|
| P1 same as published on 28 or more | 31 of 32; x2 is .51 | Held |
| P2 told k 20 to 24 | 22 | Held |
| P3 best k 22 to 26 | 23 | Held |
| P4 gap 12 to 18 | 15 | Held |
| P5 dbcv 12 to 17, dunn 8 to 14, sil 7 to 12 | 8, 11, 9 | **Failed** for dbcv (worse), held for the others |
| P6 pool 15 to 20 | 15 | Held, at the lowest edge |
| P7 gap returns groups on all empty data | 35 of 35 | Held |

**How sure?** gap beats always-H by one set. That shows nothing (sign test p = 1.0). The pool is one set **below** EX1's 16: L brought in chameleon_t5 and isolation, and pushed out right answers for a1, engytime and x3.

**Errors traced** (gap, 17 sets not solved)
- **8: the number of groups.** The right answer is a cut of the tree, and gap took another. Too many: chameleon_t4 (30 for 6), mk2 (35 for 2), mk4 (33 for 3), parabolic (11 for 2). Too few: a3 (13 for 50), x3 (2 for 3), labirynth (2, best 5), a2 (34 for 35, AR .93).
- **9: not in the tree** at any k: a1 (just under .95), chameleon_t8, engytime, graph, mk3, s2, s3, s4, x2.
- The four "too many" cases fit pre-mortem point 4: far down, the allowed size is small and two neighbouring cuts can differ a lot by chance. **Likely, not tested.**
- dunn takes 2 groups on every one of the 32 sets. As a rule for k it does not choose at all.
- x2, our tree against the published one: **cause not known**. It has few points; ties or leaves are possible.

**Verdict.** The **tree is kept** as a proposer: it matches the published method and holds 23 of 32 answers, more than H, G and K together. The **rules for k are not adopted**: none is shown to beat always-H, and none can say "no groups". Not run on the 9-set panel, since nothing is adopted. **The number of groups is now the bottleneck: 22 when told, 15 when not. Next: branch B.**

## EX3: Can a luck cut-off on each split choose the number of groups, and say "no groups"?
Opened 2026-12-22 22:38, before any code. Card: [C19](component-research/C19-excess-mass-number-of-groups.md). Branches B and F, idea I25. Aimed at errors E43 and E42.

**What changes / what is held.** Same tree as EX2 (Lumbermark's, M = 5, f = .25). Only the rule for the number of groups changes: keep a split if its runt excess mass is above the luck cut-off (95% point of the largest value in uniform data of the same size and number of features). H, G, K from the EX1 file.

| Name | Splits that may be kept |
|---|---|
| **em-cuts** (main) | the cuts Lumbermark proposes (up to 60 groups) |
| em-all | any edge of the tree |

Second, a pool: H, G, K and em-cuts, chosen by dunn, and "no groups" when em-cuts finds one.

**Baselines.** Always-H 14; EX2's gap 15; EX1's dunn pick 16; told k 22; best k 23.

**What was already seen.** EX2's results for every k on these sets, so I know which sets have the answer in the tree. The 95% level is the usual one and is not chosen from them. No excess mass has been computed on any set.

**Predictions** (32 development sets; the cut-off uses chance, so 2 seeds)
- **P1.** em-cuts solves 15 to 20.
- **P2.** em-all solves within 2 of em-cuts.
- **P3.** Of EX2's four "too many" sets (chameleon_t4, mk2, mk4, parabolic), em-cuts solves at least 2.
- **P4.** It loses at most 2 of the 14 sets that always-H solves.
- **P5.** Empty data except the one ring: groups on at most 4 of 30.
- **P6.** One ring: groups on at least 3 of 5.
- **P7.** The pool solves 15 to 19.
- **P8.** The two seeds for the cut-off give the same groups on at least 28 of 32 sets.

**Pre-mortem: how could this look good and be wrong?**
1. The empty kinds include a uniform square, which *is* the luck model. Passing there proves nothing. The Gaussians, skew and disc are the real check.
2. The cut-off comes from a filled square, too kind for thin curves. Sets like ring and stripes may be solved for the wrong reason; the one-ring data will show it.
3. Two versions: em-cuts is named as the main one.
4. Our code: ties in edge lengths, and the size of a side counted after stray points have dropped off. Check against a slow version that breaks the edges and counts.
5. A cut-off measured on few luck runs is itself uncertain; hence P8.

**What each outcome means.** em-cuts at 19 or more with P5 held: candidate system; next the 9-set panel and more seeds. 15 to 18 with P5 held: keep for "no groups" and look at the traced errors. P5 fails: the uniform luck model is wrong; the choice of luck model is the next question.

**Amendment (22:40), before any benchmark set was scored.** The self-check run showed that the published measure cannot find small groups once its cut-off comes from flat data (card C19, addition). So the plan changes:
- **New main: z-cuts**, the repaired score z on Lumbermark's cuts. **z-all**: the same on any edge. em-cuts and em-all stay, as the published measure.
- P1, P3, P4, P5, P6, P7 and P8 now speak of **z-cuts**, P2 of z-all, with the same ranges. The pool uses z-cuts.
- **P9 (new).** em-cuts solves 8 to 14, fewer than z-cuts, and fails on a2, a3 and s1.
- Extra pre-mortem point: z was shaped on made-up round groups of equal size. Real shapes may behave differently, and I chose it after seeing em fail on that made-up data.

**Built and tested (22:40, before the real run).** `code/ex/mass.py` (the measure) and `code/ex/ex3.py` (the run). The self-check compares the fast count with a slow one that really breaks the edges, in 1, 2 and 5 features; 20 made-up Gaussians all stay one group. The stand-in run has no errors.
**Seen on the stand-ins:** no groups in 6 of 7 empty kinds; 7 groups in the one ring. z-cuts splits a made-up set of two rings into 4 (AR .69), where em-cuts gets 2. So thin rings are the main worry for P1 and P4. The predictions stay as they are.
**Expected time:** one luck set of 4,000 points takes .9 s here; 100 of them for each of 2 seeds, 18 sizes, 4 processors: **under 10 minutes**. Sets above 4,000 points use the luck figures of 4,000.

**Result (22:55).** Kaggle ran 6.7 minutes, no errors. Source: `results/ex/kaggle-ex3.json`. `code/ex/recount3.py` worked the scores and groups of z-cuts out again from the saved trees: same groups.

| Rule | Solved of 32, luck seed 1 / 2 | Mean AR | Gained against always-H | Lost | Empty data with groups |
|---|---|---:|---|---|---|
| always-H (baseline) | 14 (95% CI 28 to 61%) | .78 | | | 30 of 35 |
| **z-cuts** (main) | **9 / 10 (16 to 45% / 18 to 49%)** | .74 / .73 | parabolic (seed 2: also a2, a3) | 6 / 7 sets | **5 of 35** |
| z-all | 8 / 7 | .72 / .69 | parabolic (seed 2: also a2, a3) | 7 / 10 sets | 5 / 6 of 35 |
| em-cuts (published measure) | 11 / 11 (20 to 52%) | .64 / .63 | parabolic | atom, chainlink, s1, windows | 5 of 35 |
| em-all | 11 / 11 | .63 / .62 | parabolic | same four | 5 of 35 |
| **Pool**: H, G, K, z-cuts by dunn; none when z-cuts finds one group (seed 1) | **15** (31 to 64%) | **.83** | parabolic | **none** | **5 of 35** |

**Empty data:** z-cuts and the pool return groups on 0 of 30 sets that are not a ring (95% CI 0 to 11%), and on 5 of 5 single rings. Leaving out the square, which is the luck model itself: 0 of 25 (0 to 13%). No real development set was called "no groups" by z-cuts.

| Prediction | Found | Verdict |
|---|---|---|
| P1 z-cuts 15 to 20 | 9 and 10 | **Failed** |
| P2 z-all within 2 | 1 fewer, then 3 fewer | **Failed** (seed 2) |
| P3 at least 2 of the four "too many" sets | 1 (parabolic) | **Failed** |
| P4 loses at most 2 of H's sets | 6 and 7 | **Failed** |
| P5 empty, not ring: at most 4 of 30 | 0 | Held |
| P6 one ring: at least 3 of 5 | 5 | Held |
| P7 pool 15 to 19 | 15 | Held, at the lowest edge |
| P8 both luck seeds agree on 28 or more | the number of groups agrees on 22 | **Failed** |
| P9 em-cuts 8 to 14, fewer than z-cuts, fails on a2, a3, s1 | 11, and *more* than z-cuts | **Failed** (the order was wrong) |

**Errors traced** (z-cuts, seed 1, 23 sets not solved)
- **11: too many groups**, right answer in the tree: atom, chainlink, chameleon_t4, isolation, labirynth, mk2, mk4, square, stripes, target, windows. Many are curved, thin or uneven groups. The single rings (5 of 5 split) show that flat ground in a filled square is too kind a luck model for a thin curve. **Shown for the ring; likely, not tested, for the others.**
- **3: one split too few or another one:** a2 (34 for 35), a3 (49 for 50), x3.
- **9: not in the tree** (as in EX2): a1, chameleon_t8, engytime, graph, mk3, s2, s3, s4, x2.
- **Unsteady cut-off:** with 100 luck sets the 95% point of z moved from 1.38 to 1.09 between seeds at 1,000 points. That alone changes groups (P8).
- em fails the other way: it merges the many-group sets (a1 to a3, s1 to s4), as measured before the run.

**Verdict.** z as a rule for the number of groups: **not adopted**, it is worse than always-H here (sign test p = .12 and .34, so not shown worse either). As a **"no groups" gate: kept as a candidate.** In the pool it cuts groups on empty data from 30 to 5 of 35 and loses none of H's 14 sets. Before it is adopted: the 9-set panel, fresh empty data with more shapes, and a second luck seed for the pool. **The pool's 15 is not a shown gain** (+1).

## EX4: Does the new tree find real levels when the groups are not round?
Opened 2026-12-22 23:00, before any code. Card: [C20](component-research/C20-levels-on-the-new-tree.md). Branch H, levels (the core question). Made-up data only, because the true levels must be known. The 32 development sets are not used.

**What changes / what is held.** The rule is A09's: cut k is a level if it lasts longer (log of one cut length over the next) than the longest-lasting cut in 95% of luck data, for a Gaussian and a flat box, 99 of each. What changes is the tree: Ward's or Lumbermark's (M = 5, f = .25).

| Name | What it is |
|---|---|
| **new-tree** (main) | Lumbermark's tree, luck rule |
| ward | Ward's tree, luck rule (A09's "luck check alone") |
| plscan | layers of PLSCAN by size (our code, up to 10 peaks), no luck rule |

**Data** (2 features, 600 points, 20 sets per kind, seed 8201)
- *Round levels:* A09's maker, 1, 2 and 3 levels.
- *Shape levels:* rings inside each other, or long bars side by side. One level: whole curves. Two levels: each curve is also broken into 3 to 5 pieces.
- *No levels:* round, stretched, flat, skewed, heavy tails, one curve, one ring.

**Scores.** *Exact*: all true levels, each at AR ≥ .9, and no others (A09's score). *Held*: the true levels are cuts of the tree at all (a ceiling).

**What was already seen.** A09's figures for Ward on round data; EX2 and EX3. This shape maker is new and nothing has been scored on it.

**Predictions**
- **P1.** Round levels: ward exact on 85 to 100%.
- **P2.** Round levels: new-tree exact on 50 to 85%, below ward.
- **P3.** Shape levels: ward exact on at most 20%.
- **P4.** Shape levels: new-tree exact on at least 60%.
- **P5.** Shape levels: new-tree holds the true levels on at least 90%.
- **P6.** No levels, except curve and ring: new-tree finds a level on at most 10% of 100 sets.
- **P7.** Curve and ring: new-tree finds a level on at least 30% of 40 sets.
- **P8.** plscan's layers contain all true levels on at least 70% of all sets with levels, but it also returns layers on more than 80% of sets with none.

**Pre-mortem: how could this look good and be wrong?**
1. I make the shape data myself, with clear gaps. A good score shows it can work, not that it does on real data.
2. The shapes are chosen to hurt Ward. So P3 is a check of the set-up, not a discovery.
3. Exact needs both levels; a method that finds only the coarse one scores 0. Each level is therefore also counted alone.
4. Our PLSCAN is written from the paper and not compared with the package. Its layer filter is not copied, only the peaks.
5. Two luck models of 99 each make a false level likelier or rarer than 5%; the empty kinds show it.

**What each outcome means.** P4 and P6 hold: the new tree becomes the candidate for levels, and carrying levels across branches is next. P4 fails but P5 holds: the rule is the problem, not the tree. P5 fails: this tree is wrong for levels.

**Built and tested (23:01, before the real run).** `code/ex/zoom.py` (levels, PLSCAN layers, the shape maker) and `code/ex/ex4.py` (the run). Self-checks pass, no errors in the stand-in run (one set per kind, half the points, 19 luck sets).
**Seen on the stand-ins (one set each):** new-tree found the rings but missed 3 of the 4 shape sets, and reported levels in skewed and heavy-tailed data. The predictions stay as they are.
**Also seen in the self-check:** with four equal groups in two pairs, PLSCAN's peaks give only the fine layer, because the sum of lifetimes falls from fine to coarse. So its groupings at *every* size are kept too, as a ceiling.
**Expected time:** .035 s per luck set here, 198 per data set, 280 data sets, 4 processors: **about 10 minutes**. Made-up data only, no download.

**Result (23:27).** Kaggle ran 19 minutes, not the 10 expected; no errors. Source: `results/ex/kaggle-ex4.json`. Recounted by `code/ex/recount4.py`: the same exact scores. Development, made-up data, one seed (8201).

| Data | Sets | new-tree exact | ward exact | new-tree **holds** all levels | ward holds | plscan: all levels among its layers |
|---|---:|---|---|---|---|---|
| Round, 1 / 2 / 3 levels | 60 | 95 / 70 / 15%; all 60% (47 to 71%) | 100 / 100 / 95%; all 98% (91 to 100%) | 60 of 60 | 60 of 60 | 45% (33 to 58%) |
| Rings, 1 / 2 levels | 40 | 80 / 5% | 0 / 0% | 40 of 40 | 0 of 40 | 25 / 10% |
| Bars, 1 / 2 levels | 40 | 100 / 0% | 0 / 0% | 40 of 40 | 0 of 40 | 70 / 85% |
| **All shapes** | 80 | **46% (36 to 57%)** | **0% (0 to 5%)** | **80 of 80 (95 to 100%)** | **0 of 80 (0 to 5%)** | 48% (37 to 58%) |

| No levels | Sets | new-tree says a level | ward says a level | plscan gives layers |
|---|---:|---|---|---|
| Round, stretched, flat | 60 | 2 | 0 | 60 |
| Skewed | 20 | **16** | 0 | 20 |
| Heavy tails | 20 | **14** | 0 | 20 |
| One curve, one ring | 40 | 0 | 4 | 40 |

| Prediction | Found | Verdict |
|---|---|---|
| P1 ward, round, 85 to 100% | 98% | Held |
| P2 new-tree, round, 50 to 85%, below ward | 60% | Held |
| P3 ward, shapes, at most 20% | 0% | Held |
| P4 new-tree, shapes, at least 60% | 46% | **Failed** |
| P5 new-tree holds the shape levels, at least 90% | 100% | Held |
| P6 new-tree, no levels, at most 10% false | 32 of 100 (24 to 42%) | **Failed** |
| P7 curve and ring, at least 30% false | 0 of 40 | **Failed** (better than we thought) |
| P8 plscan has all levels on 70% of sets; layers on 80% of empty sets | 46% (65 of 140); 100% | **Failed** for the first half, held for the second |

**Errors traced** (new-tree, shapes: 74 of 120 true levels missed)
- **72: the rule.** The cut is in the tree at the right place, but it does not beat the luck bar. **2: the tree** has the level at a neighbouring number of groups.
- **Why the bar is so high:** for Gaussian luck data it is .66 to .98 (middle 80% of the shape sets), for flat luck data .26 to .31. True fine levels have strengths of .08 to .80. So Gaussian luck data make long-lasting cuts by themselves.
- The false levels come from the same place: skewed and heavy-tailed data, the two kinds with long tails. **Likely cause, not tested:** a few stray points far out in the tail make one very long edge. The rule looks only at the length of an edge, not at what is on each side of it.
- Dropping the Gaussian luck model is no way out: exact on shapes rises only from 37 to 47 of 80, and stretched, skewed and heavy data then give false levels in 60 of 60 sets.
- Same family as E43 (EX2: gap unsteady far down).

**Verdict.** By the plan: P4 fails and P5 holds, so **the rule is the problem, not the tree.** The new tree is the first in this lab to hold levels made of rings and bars (80 of 80, Ward 0 of 80), on made-up data with clear gaps. The rule "lasts longer than luck" is **not adopted** on this tree. Ward with the same rule stays the best choice for round levels. **Next (EX5): measure a cut by what stands on both sides of it** (EX3's z was good at exactly that), not by its length alone.

## EX5: Judge each side of a split against flat ground of its own dimension
Opened 2026-12-22 23:36, before the method was built. Card: [C21](component-research/C21-each-side-against-its-own-ground.md), with the small made-up measurements that led to it. Branches B, E, F and H; ideas I26 and I27.

**What changes / what is held.** Same tree as EX2 to EX4. A split is kept if both sides beat luck on ground of their own local dimension: c on a line for dimension 1, z on flat ground for 2 or more. Smallest side: 1% of the points, at least 5 (as for HDBSCAN 1%). Bars: 95% point over 200 luck sets of the same size (EX3 used 100 and was unsteady).

| Name | What it is |
|---|---|
| **own-ground** (main) | as above, any edge of the tree |
| own-strict | the same, but filled sides must also have c above the flat bar |
| pool | H, G, K and own-ground, chosen by dunn; "no groups" when own-ground finds one |

**Levels** from the kept splits: sorted by length, a level ends where the next kept split is less than half as long; the last kept split always ends one. Halving is a convention fixed now.

**Data.** (1) The 32 development sets and EX1's 35 empty sets. (2) EX4's made-up data with a **new seed, 8202**.
**Baselines.** 32 sets: always-H 14, EX3's z 9 to 10, EX3's pool 15, told k 22. Levels: EX4's new tree (shapes 46%, round 60%, false 32 of 100) and Ward (0%, 98%, 0).

**What was already seen.** All earlier EX results on the 32 sets; ten made-up sets per kind from EX4's makers with another seed. No c and no local dimension on any benchmark set.

**Predictions**
- **P1.** own-ground solves 12 to 18 of 32.
- **P2.** It wins back at least 3 of the 6 sets EX3's z lost (atom, chainlink, square, stripes, target, windows).
- **P3.** Empty data: groups on at most 6 of 35, mostly the single ring.
- **P4.** own-strict has no more false groups than own-ground, and solves 0 to 3 fewer.
- **P5.** The pool solves 15 to 19 and loses at most 1 of H's sets.
- **P6.** Levels, shapes: exact on at least 55%.
- **P7.** Levels, round: exact on at least 80%.
- **P8.** Made-up data without levels, except curve and ring: false on at most 10 of 100.

**Pre-mortem: how could this look good and be wrong?**
1. The measure was shaped on the same made-up makers that test levels (P6 to P8). Those figures are friendly; P1 to P5 are the harder check.
2. This is the fifth experiment scored on the 32 sets. A small gain may be luck; +3 with no loss would still give p = .25.
3. Two measures joined by a switch have more freedom than one. If the switch is wrong on a set, the error will look like a wrong bar; so the dimension of each side is saved.
4. Our code: the side's dimension uses all its points, also those near the border. Checked on a line, a square and a sheet.

**What each outcome means.** own-ground at 18 or more with P3 held: candidate system, then the 9-set panel. 14 to 17: useful in the pool, trace errors. Below 14: the switch does not carry over to real shapes; look at the saved dimensions before anything else.

**Build and timing (23:38, before any result).** Code: `code/ex/ground.py` (method), `ex5.py` (run), `recount5.py` (second judge).
- Self-check passed: the two sides agree with `mass.py`, the contrast agrees with `sides.py`; four round groups in two pairs, two rings, and 15 Gaussians (no false groups).
- Stand-ins (11 small sets, 14 level sets, 20 luck sets only): no errors; the recount decides the same in 50 of 50 cases. **Seen there:** the single thick ring gives false groups, as card C21 expected. The rule was not changed after this.
- Luck data: 4,000 points take about .9 s per set on the laptop, about 26 processor-minutes in all. Expected on Kaggle: **about 15 minutes** (doubled after EX4's wrong estimate).
- Sent 23:38 as `levels-dev-ex5`, seed 8101 (same draws as EX1) and 8202 for the level data.

**Result (23:55).** Kaggle ran 687 s (11.5 minutes; expected 15), no errors. Source: `results/ex/kaggle-ex5.json`. The recount decides the same in 694 of 694 cases. Development only.

| 32 development sets, not told k | Solved (95% interval) | Mean AR | Against always-H | False groups, 35 empty sets |
|---|---|---:|---|---|
| always HDBSCAN 1% (H) | 14 (28 to 61%) | .78 | | 30 |
| **own-ground** (main) | **13** (26 to 58%) | .76 | +4 (a2, a3, mk4, parabolic), -5 (chainlink, chameleon_t5, stripes, target, windows), p = 1.0 | **5, all the single ring** |
| own-strict | 14 (28 to 61%) | .70 | +4 (chameleon_t4, isolation, mk4, parabolic), -4 (stripes, target, twodiamonds, windows), p = 1.0 | 2, both the single ring |
| **pool** (H, G, K, own-ground, by dunn) | **17** (36 to 69%) | .80 | +4 (a2, a3, mk4, parabolic), -1 (chameleon_t5), **p = .38** | 5 |

| Levels, made-up data, seed 8202 | own-ground exact | EX4: luck rule on the same tree | EX4: Ward |
|---|---|---|---|
| Round, 60 | 55% (42 to 67%) | 60% | 98% |
| Rings and bars, 80 | 51% (40 to 62%); one level 39 of 40, **two levels 2 of 40** | 46% | 0% |
| No levels, 5 kinds, 100: a level said | **2** | 32 | 0 |
| One curve, one ring, 40: a level said | **32** (own-strict 4) | 0 | 4 |

(EX4 used another seed, so these are not paired.)

| Prediction | Found | Verdict |
|---|---|---|
| P1 12 to 18 of 32 | 13 | Held |
| P2 wins back at least 3 of 6 | 2 (atom, square) | **Failed** |
| P3 at most 6 of 35, mostly the ring | 5, all the ring | Held |
| P4 own-strict: no more false groups; 0 to 3 fewer solved | fewer false groups; solves 1 **more** | First half held, second **failed** |
| P5 pool 15 to 19, loses at most 1 of H's | 17, loses 1 | Held |
| P6 shapes at least 55% | 51% | **Failed** |
| P7 round at least 80% | 55% | **Failed** |
| P8 at most 10 of 100 false | 2 | Held |

**Errors traced** (`code/ex/trace5.py`)
- **Levels: the halving rule, not the splits.** With one or two round levels the kept splits are the right number in 40 of 40 sets, yet 10 of those 40 get wrong levels. For broken bars with all splits right (11 sets), the true level has a length ratio of about 1.6 to 2.0 and every other step at most about 1.2. The jump is clear, but a fixed factor of 2 misses it. The factor was a convention fixed beforehand, and it was a bad one.
- **Levels: splits missed.** Too few splits in 17 of 20 broken rings, 9 of 20 broken bars and 10 of 20 three-level round sets. The pieces are seen as lines (dimension 1), and c against a line is weak there, as the card said.
- **Thick, long groups are still cut** (stripes, windows, chainlink, chameleon_t5, one ring). Close up they look filled (dimension 1.7 to 2.0), so they are compared with a field. In the four benchmark sets the weak splits have almost no contrast (.06 to .13); the strong ones have 1.4 to 2.1 in stripes, windows and chainlink, and .45 to .91 in chameleon_t5. That the weak ones are the false ones is read from the group counts, not checked split by split.
- **target:** the small far-out groups are under the smallest size (1% of the points); the big ring is cut once.
- graph, labirynth, mk2, mk3, s3, s4, x2, x3: no method in the pool solves them. Cause not studied here.

**Seen afterwards, not results:** the pool with own-strict in place of own-ground also solves 17, with 2 false of 35. With H, G, K and both rules, some answer is right on 23 sets, so a perfect judge would get 23.

**Verdict.** By the plan (below 14): the switch on local dimension **does not carry over to real shapes** and is **not adopted**. The pool's 17 is the highest score so far without being told k, but it is not shown to beat always-H (p = .38), and it is the fifth experiment scored on these 32 sets, so part of it may be luck. What is solid: false groups on empty data fall from 30 to 5 of 35, and false levels on tailed data are gone (2 of 100). **Next (EX6): branch D, merging answers**, which has had no experiment yet; levels again by EX8 with idea I28.

## EX6: Does merging many answers solve what no single answer solves?
Opened 2026-12-23 00:02, before the run was built. Card: [C22](component-research/C22-merge-the-answers.md), with the small made-up measurements that led to it. Branch D.

**What changes / what is held.** H, G, K are the same programs as in EX1; own-ground is EX5's rule with EX5's saved bars; same data draws (seed 8101). New:

| Name | What it is |
|---|---|
| **eac** | 200 k-means runs, k between √n/2 and √n; share of votes; single link; longest lifetime; groups under 1% of the points do not count (our repair) |
| eac-pub | the same without the repair |
| **pool-5** (main) | H, G, K, own-ground **and eac**, chosen by dunn; "no groups" when own-ground finds one, as in EX5 |
| merge | the five finished answers vote, weighted by agreement (Huang et al., θ = .4), average link, longest lifetime; same "no groups" rule |
| middle | the one of the five that agrees most with the other four (mean AR); same "no groups" rule |

k-means starts by chance, so eac runs with **two seeds**; seed 1 counts, seed 2 shows how steady it is.
**Baselines.** always-H 14; EX5's pool 17.

**What was already seen.** All earlier results on the 32 sets. Made-up shapes in the card. No evidence accumulation on any benchmark set. On those sets some of the five answers can be right by the EX5 file (21 with four of them).

**Predictions**
- **P1.** eac alone solves 9 to 15 of 32.
- **P2.** It solves at least 3 of the 5 sets EX5's rule lost (chainlink, chameleon_t5, stripes, target, windows).
- **P3.** eac gives groups on at most 5 of 35 empty sets, and on at most 1 of 5 single rings.
- **P4.** At least one of the five is right on 22 to 26 sets (a ceiling, uses labels).
- **P5.** pool-5 solves 17 to 21.
- **P6.** merge solves fewer than pool-5.
- **P7.** middle solves 14 to 19.
- **P8.** The two eac seeds agree on solved or not in at least 28 of 32.

**Pre-mortem: how could this look good and be wrong?**
1. Sixth experiment scored on the same 32 sets. Even 20 against 14 would need few losses to be more than luck (+6, -0 gives p = .03; +7, -1 gives .07).
2. k-means pieces near √n may suit the sizes of this benchmark by accident. The rule comes from a paper, not from these sets.
3. The five answers are not independent: own-ground and H both follow density. Votes may count one opinion twice.
4. Our code: a wrong lifetime would look like a weak method. The lifetime was checked against a separate count.

**What each outcome means.** pool-5 at 20 or more with P3 held: candidate system, then the 9-set panel. 17 to 19: keep eac as a member if it adds sets, work on the judge. Under 17: eac confuses the judge; look at dunn's choices.

**Build and timing (00:04, before any result).** Code: `code/ex/evid.py` (method), `ex6.py` (run), `recount6.py` (second judge), `bars5.py` (EX5's bars, copied).
- **Amendment to `merge`, before any benchmark set was scored.** On stand-ins the weighted votes gave 921 groups from five answers, which cannot be. In the paper's form, two points with the same votes everywhere are still a little apart; that never shows there, because the number of groups is told. Repair: votes are divided by the root of both points' own totals. A check for it is in `evid.py`. Seen on stand-ins afterwards: merge still makes too many groups on some shapes.
- The first self-check failed for the repair with average link. A separate count showed the lifetime was right and average link is the weak part, so `eac` uses single link only, as in the 2002 paper.
- Stand-ins: 11 sets, no errors.
- Expected on Kaggle: the three old proposers took 1,697 processor-seconds in EX1 (7 minutes on four); merging adds a few minutes. **About 12 minutes, at most 20.**
- Sent 00:04 as `levels-dev-ex6`, seed 8101.

**Result (2026-12-23 00:20).** Kaggle ran 658 s (11 minutes; expected 12), no errors. Source: `results/ex/kaggle-ex6.json`. The recount agrees, and H, G, K and own-ground are the same answers as in the EX1 and EX5 files on 67 of 67 sets. Development only.

| 32 development sets, not told k | Solved (95% interval) | Mean AR | Against always-H | False groups, 35 empty sets |
|---|---|---:|---|---|
| always HDBSCAN 1% (H) | 14 (28 to 61%) | .78 | | 30 |
| eac, seed 1 / seed 2 | 11 / 12 (20 to 52%) | .37 / .40 | +0 / +1, -3 | **2** / 2, all skewed; no single ring |
| eac-pub (no repair) | 10 (18 to 49%) | .34 | -4 | 4 |
| pool-4 = EX5's pool, again | **17** (36 to 69%) | .80 | +4, -1, p = .38 | 5 |
| **pool-5** (main) | **15** (31 to 64%) | .74 | +3 (a2, a3, parabolic), -2 (chameleon_t5, s1), p = 1.0 | 5 |
| merge | 8 (13 to 42%) | .51 | +3, -9, p = .15 | 5 |
| middle | 16 (34 to 66%) | .79 | +4 (a1, a2, a3, parabolic), -2 (target, windows), p = .69 | 5 |

| Prediction | Found | Verdict |
|---|---|---|
| P1 eac 9 to 15 | 11 | Held |
| P2 solves at least 3 of the 5 sets EX5's rule lost | 4 (chainlink, stripes, target, windows) | Held |
| P3 at most 5 of 35 false, at most 1 of 5 rings | 2, no ring | Held |
| P4 one of five right on 22 to 26 | 21 | **Failed** |
| P5 pool-5 17 to 21 | 15 | **Failed** |
| P6 merge under pool-5 | 8 | Held |
| P7 middle 14 to 19 | 16 | Held |
| P8 seeds agree on 28 of 32 | 31 | Held |

**Errors traced** (`code/ex/trace6.py`)
- **eac adds no set that another answer did not already solve.** Its four wins over own-ground are all sets HDBSCAN solves too. I looked only at the comparison with own-ground when I chose it, not with H.
- **The judge is fooled by coarse answers.** dunn took eac four times. It cost s1 (6 groups of 15) and mk4 (two of three groups joined, dunn infinite), where own-ground was right. On a1 it took 2 groups of 20. A coarse answer with a clean gap always looks good to dunn.
- **eac says "one group" on 18 of 32 sets**, though a cut of its own tree is right on several of them (labirynth, twodiamonds, a2, x2, chameleon_t8). Touching groups share votes, so one group lasts longest, as the 2002 paper warns.
- **merge:** two of the five (G and K) cut long shapes into many pieces, and the votes keep the pieces. It loses 9 sets this way.
- **middle:** goes wrong on engytime, mk4, target and windows, although one of the five is right there.

**Ceilings, using labels (not results):** some cut of the vote tree is right on 18 sets (single link) and 20 (average link); Lumbermark's tree on 23. Best cuts of all trees plus the five answers: 27. Nobody gets graph, mk3, s2, s3, s4.

**Verdict.** By the plan (under 17): eac is **not adopted as a member**, and **merge is not adopted**. "middle" needs no tuned score and gives 16, close to dunn's 17; the two cannot be told apart on 32 sets. Best stays EX5's pool, 17. The answers are often inside the trees; what is missing is the choice of the cut. **Next (EX7): levels (idea I28)**, which asks for exactly that choice, and which is due.

## EX7: Do two trees that must agree place the levels better?
Opened 2026-12-23 00:25, before the test data existed. Card: [C23](component-research/C23-levels-from-two-trees.md), with the choice of the rule on EX4's old data. Branch H; idea I28.

**What changes / what is held.** Ward with A09's rule (99 luck sets per model), own-strict splits with EX5's bars: both as before. New: the factor 1.5, and the rule that joins them.

| Name | What it is |
|---|---|
| **confirmed** (main) | Ward's levels if the kept splits confirm each of them, else the kept splits' own levels |
| plain | Ward's levels whenever it finds any, else the kept splits' |
| ward | baseline: A09's rule on Ward's tree |
| splits | the kept splits alone, factor 1.5 |
| splits-2 | the kept splits alone, factor 2 (EX5's rule with own-strict) |

**Data, all made up, seed 8303, never drawn before.**
- **A:** EX4's 14 kinds, 600 points, 20 sets each (280).
- **B:** the same kinds with 300 and with 1,000 points, 10 each (280).
- **C: kinds never used for design**, 600 points, 20 each (120): moons, one and two levels; mixed (a ring, a round group inside it, a round group outside), one and two levels; no levels: one half circle, one thick banana.

**Baselines.** ward and splits-2. HDBSCAN gives one grouping, not levels, so it is not compared here. The 32 benchmark sets are **not** used.
**Exact** = the right number of levels, each with AR at least .9 (or no level when there is none).

**What was already seen.** The design table in the card. No set with seed 8303, no moons, no mixed sets, no 300 or 1,000 points for this rule.

**Predictions**
- **P1.** A, round: confirmed exact on at least 90% of 60.
- **P2.** A, rings and bars: at least 62% of 80 (design: 75%).
- **P3.** A, no levels (five kinds): false on at most 5 of 100.
- **P4.** A, one curve or one ring: false on at most 8 of 40.
- **P5.** A in total: confirmed beats ward by at least 40 of 280 sets.
- **P6.** B in total: exact on at least 75%, and 300 points are worse than 1,000.
- **P7.** C, with levels (80 sets): exact on at least 50%.
- **P8.** C, one half circle and one banana: false on at most 10 of 40.

**Pre-mortem: how could this look good and be wrong?**
1. A repeats the makers the rule was chosen on. **C is the real test.**
2. I wrote the makers of C knowing the rule. They were fixed before any run, and stay as they are.
3. Clear gaps everywhere: real data often have none. A good result here is about made-up data only.
4. Our code: "exact" for data with no levels is easy for a method that never speaks. So shapes and empty data must be read together.

**What each outcome means.** P1 to P4 and P7 held: the rule becomes the lab's candidate for levels, next on real data with known levels. A good, C poor: chosen too closely to EX4's makers. A poor: chance in the design data.

**Build and timing (2026-12-23 00:26, before any set with seed 8303 was made).** Code: `code/ex/two.py` (rule), `newkinds.py` (new data), `ex7.py` (run), `recount7.py` (second judge).
- Self-checks passed. Stand-ins with seed 7777: 50 sets, no errors.
- **Amendment, before the run.** The stand-ins showed a flaw in my `mixed` sets: the outer group is about twice as far from the ring as the inner one, so the data arguably have one more level than my labels say. `mixed` stays as promised and P7 is judged on moons and mixed. **Added:** `even`, the same with equal distances, one and two levels, 20 sets each. **P9:** confirmed exact on at least 50% of these 40. C now has 160 sets, 720 in all.
- Seen on the stand-ins (one set per kind, 19 luck sets): moons 2, mixed 1, mixed 2 and the half circle were wrong. The rule was not changed.
- Expected: about 16 processor-minutes on the laptop. **On Kaggle about 8 minutes** (doubled).
- Sent 2026-12-23 00:26 as `levels-dev-ex7`, seed 8303, no internet needed.

**Result (2026-12-23 00:53).** Kaggle ran 595 s (10 minutes; expected 8), 720 sets, no errors. The watcher stopped early because the laptop had no connection for a moment, so the result was read at 00:52. Source: `results/ex/kaggle-ex7.json`. The recount decides the same in every case. Made-up data, one seed (8303).

| Exact | confirmed (main) | ward | splits | splits-2 (EX5's rule) | plain |
|---|---|---|---|---|---|
| A, round, 60 | **93%** (84 to 97%) | 95% | 30% | 55% | 95% |
| A, rings and bars, 80 | **74%** (63 to 82%) | 0% (0 to 5%) | 74% | 56% | 66% |
| A, no levels, five kinds, 100 | **100%** (96 to 100%) | 98% | 100% | 100% | 98% |
| A, one curve or ring, 40 | 92% (80 to 97%) | 90% | 92% | 92% | 82% |
| **A, all 280** | **90%** (86 to 93%) | 68% | 76% | 77% | 86% |
| B, 300 points, 140 | 76% (68 to 82%) | 71% | 67% | 71% | 79% |
| B, 1,000 points, 140 | **96%** (92 to 98%) | 69% | 82% | 79% | 92% |
| **C, moons and mixed, 80** | **32%** (23 to 43%) | 0% | 35% | 25% | 32% |
| C, even, 40 | 78% (62 to 88%) | 0% | 90% | **100%** | 75% |
| C, half circle and banana, 40 | 80% (65 to 90%) | 100% | 80% | 80% | 80% |
| **All 720** | **81%** (78 to 84%) | 59% | 72% | 72% | 79% |

Paired, confirmed against ward: A +65, -4; B +57, -13; C +57, -8 (each p < .001). Against splits-2: A +37, -0; B +32, -0; **C +6, -9, p = .61: on the new shapes the new rule is no better than EX5's.**

| Prediction | Found | Verdict |
|---|---|---|
| P1 A round at least 90% | 93% | Held |
| P2 A rings and bars at least 62% | 74% | Held |
| P3 A false on at most 5 of 100 | 0 | Held |
| P4 A curve or ring, false on at most 8 of 40 | 3 | Held |
| P5 A beats ward by at least 40 of 280 | 61 | Held |
| P6 B at least 75%; 300 worse than 1,000 | 86%; 76% against 96% | Held |
| P7 C, moons and mixed, at least 50% | 32% | **Failed** |
| P8 C, no levels, false on at most 10 of 40 | 8 | Held |
| P9 C, even, at least 50% | 78% | Held |

**Errors traced** (`code/ex/trace7.py`)
- **C: 47 of 71 misses: Ward gives only part of the levels** (mostly "2 groups"), the kept splits confirm that part, and the rest is never said. The confirmation looks one way only: it checks that Ward's levels are real, not that they are all.
- **C, moons with two levels:** the true jump between the levels is about 1.5 times (middle 80%: 1.37 to 1.66), right at my factor. All other jumps are under 1.2.
- **mixed:** all 40 wrong for every rule. As written before the run, the labels leave out a level that the data arguably have, so these 40 say little about the rules. Counted as failures all the same, as promised.
- **Half circle:** a false split in 8 of 20. Cause not known.
- **A and B: 47 of 67 misses: a true fine split was not kept**, mostly broken rings and bars; 25 of the 47 at 300 points. With 1,000 points rings and bars reach 92%.

**Seen afterwards, not a result:** using Ward only when it also reaches the finest kept grouping gives C 94 instead of 89 of 160, and changes nothing in A and B.

**Verdict.** By the plan ("A good, C poor"): **the rule was chosen too closely to EX4's makers.** It is the best level rule we have on round groups, rings and bars, and better than Ward in total on A, B and C. Ward alone is better on round groups with 300 points (30 against 25 of 30), slightly on round groups with 600 (57 against 56 of 60), and it gives fewer false levels on single curves and rings at 300 points and on the half circle. It is **not adopted**: on shapes it had never seen it finds the levels in about a third of the sets (three quarters when gaps are even). It has not been tried on real data. **Next (EX8): the judge that asks whether anything is left to split (I30)**. The same question, "is this all of it?", is what failed here.

## EX8: does asking "is anything left to split?" pick better answers?
**Card:** [C24](component-research/C24-is-anything-left-to-split.md). Idea I30. Written 2026-12-23, before the judge was run on any benchmark set.

**What changes:** only the judge. **Held:** the answers and the "no groups" gate of EX5 and EX6 (own-ground finds one group: none). No new run is needed: answers, trees and evidence are in `kaggle-ex5.json` and `kaggle-ex6.json`.
- **Main, "reject":** throw away the answers that join more of the well supported splits (own-strict) than the best answer does; then the best dunn.
- **Second, "half":** throw away only answers that join more than half of them; then the best dunn.
- Both on the four answers of EX5 (dunn: 17) and on five, with the coarse eac (dunn: 15).

**What was already seen.** All answers, their AR and dunn's picks on these 32 sets. The judge itself was chosen on 80 made-up sets, where it gains almost nothing (65 and 66 against 64 of 80). UniForCE's pair test was tried first and dropped there (49 and 55). A perfect judge gets 21 of 32 with four answers, also with five.

**Predictions**
- **P1.** reject on four answers: 15 to 18 of 32. It does not beat dunn's 17 by more than one set.
- **P2.** reject on five answers: 16 to 18, so better than dunn's 15, because coarse answers are thrown out.
- **P3.** s1 and mk4 (lost to eac in EX6) both come back with five answers.
- **P4.** At least one set that dunn gets right is lost by reject.

**Pre-mortem.** *Looks good and is wrong:* the 32 sets have now been used seven times; one or two sets more is luck. The judge leans to own-ground. *Our code is wrong:* the kept splits are rebuilt from saved, rounded numbers; the rebuilt groups must equal the saved labels of own-strict.

**What each outcome means.** 19 or more with four answers: take it to the panel. 16 to 18: not adopted, and branch A rests until there are better answers to choose from. Five answers better than dunn's 15: keep it in mind for pools with coarse answers.

**Result (2026-12-23 01:06).** From saved files, 4 seconds on the laptop; `results/ex/ex8.json`. The groups rebuilt from the saved trees equal the saved ones on 67 of 67 sets, and dunn gives its old 17 and 15.

| Judge | Solved, 32 development sets | Against dunn | Against always-H (14) | Empty data, false |
|---|---|---|---|---|
| dunn, four answers (EX5) | **17** (36 to 69%) | | +4 -1, p = .38 | 5 of 35 |
| **reject, four (main)** | **14** (28 to 61%) | +0 -3: stripes, target, windows | +4 -4 | 5 of 35 |
| half, four | 16 (34 to 66%) | +0 -1: stripes | +4 -2 | 5 of 35 |
| dunn, five | 15 (31 to 64%) | | +3 -2 | 5 of 35 |
| reject, five | 13 (26 to 58%) | +1 -3: s1 back | +3 -4 | 5 of 35 |
| half, five | 15 (31 to 64%) | +1 -1: s1 back, stripes lost | +3 -2 | 5 of 35 |

| Prediction | Found | Verdict |
|---|---|---|
| P1 four answers: 15 to 18, not more than one above dunn | 14 | **Failed** (worse than the range) |
| P2 five answers: 16 to 18 | 13 | **Failed** |
| P3 s1 and mk4 both come back | s1 yes, mk4 no | **Failed** |
| P4 at least one right pick is lost | 3 lost | Held |

**Second count** (`code/ex/recount8.py`): the same scores and the same picks.

**Correction (2026-12-23 01:09, found in the first step of EX9).** The first run and its recount both had wrong sides for many kept splits, some with a single point on one side. Cause: `lumber.py` decides between equal edge lengths with a tiny term, and saving the tree with 8 digits erased it; both programs read the same rounded tree. I had explained 11 differences between the two away as harmless order, which was too quick. Repair: `left.repaired` puts equal edges in the order that gives every kept split the sizes noted in the EX5 run; the recount now builds the sides another way and compares them with those sizes (197 splits, largest difference 1 point). **All scores, gains, losses and picks of "reject" in the tables stay the same;** the shares changed, and "half" now picks k-means instead of own-ground on chameleon_t5, wrong both times. The first file is kept as `ex8-first-wrong-sides.json`. The choice on made-up data was not touched: there the tree was not read from a file.

**Errors traced**
- **stripes, target, windows:** HDBSCAN is exactly right there. Own-strict cuts groups that are whole (its kept splits: 6, 2 and 5), and the judge believed it. **The evidence is wrong, not the way of judging.** The same false splits make own-ground wrong on these three sets.
- **mk4:** eac joins two groups in a way no kept split contradicts for the larger part.
- **What dunn still misses with four answers:** chameleon_t5 (H right), engytime (mixture right), a1 (k-means .97 and mixture .96; own-ground .947, just under the mark), and x3, where the gate says "no groups".

**Verdict.** Not adopted. Asking "is anything left to split?" is only as good as the splits it trusts, and those still cut long, thick groups. **Branch A rests**: a perfect judge gets 21 with these answers, and 17 is picked already. **Next (EX9): why own-strict cuts whole groups on stripes, target and windows, and whether a published test does better there.**

## EX9: is the coarsest level the better single answer?
**Card:** [C25](component-research/C25-which-level-is-the-answer.md). Idea I32. Written 2026-12-23, before any set with seed 8501 was made and before any real set was run with these rules.

**What changes:** the single answer of own-strict: all kept splits before, only the coarsest level now ("own-top", factor 2 from EX5). **Held:** tree, evidence, bars.

**Data.** T: new shapes (`code/ex/thick.py`), never used to choose anything: spirals, waves, frames, bands, far; and with no groups: spiral, wave, frame, cross, fade, tyre. 12 sets each with 1,000 points, 8 each with 3,000: 220 sets. R: the 9 real sets of loop 5. The 32 benchmark sets are recounted from the EX5 file, but **they are not a test here**: the rule was made after seeing three of them.

**What was already seen.** The labels of the 32 sets. The stand-in run (seed 7777, one set per kind): own-top is too coarse on far (AR .57, own-strict 1.00); equal to own-strict on the other four kinds with groups; both cut a single spiral and two spirals. The rule and the shapes stay as they are.

**Predictions**
- **P1.** Spirals, waves, frames and bands (80 sets): own-top solves (AR at least .95) at least 5 more than own-strict.
- **P2.** far (20 sets): own-top solves at most 5, own-strict at least 17.
- **P3.** No groups (120 sets): own-strict and own-top false on the same sets, at most 30; HDBSCAN 1% false on at least 90.
- **P4.** The 9 real sets: neither rule reaches AR .95 on any; the mean AR of own-top is not above own-strict's by more than .02.
- **P5.** The 32 sets, recounted: own-top 17 (own-strict 14 plus the three). Fitted, not a result.

**Pre-mortem.** *Looks good and is wrong:* the 17 on the benchmark is fitted. Shapes made by me may suit the rule; far is there to hurt it. *Our code is wrong:* labels of a level must have the number of groups the level says; equal lengths. The recount rebuilds the levels from the saved lengths.

**What each outcome means.** P1 held and far lost: the coarsest level is right for one form and wrong for another; no adoption as the only answer, both levels go to the pool. P1 failed: the false splits on thick shapes are not a matter of levels; the evidence itself must change. Adoption needs P1, and no loss on far and the real sets.

**Build and timing (2026-12-23 01:19).** Code: `code/ex/thick.py`, `ex9.py`, `recount9.py`. Self-checks passed; stand-ins (13 sets, seed 7777) without errors, copy in `results/ex/standin/ex9.json`. Laptop: 13 s per set with 3,000 points, about 2.7 s with 1,000; in all about 27 processor-minutes. **Expected on Kaggle: 14 minutes** (doubled). Sent 2026-12-23 01:19 as `levels-dev-ex9`, seed 8501, internet for the real sets.

**Result (2026-12-23 01:44).** Kaggle ran 1,180 s (20 minutes; expected 14), 229 sets, no errors. Source: `results/ex/kaggle-ex9.json`. The recount agrees in every case. One seed (8501).

| Right | own-top (main) | own-strict | own-ground | HDBSCAN 1% | mixture | k-means |
|---|---|---|---|---|---|---|
| Spirals, waves, frames, bands, 80 | **86%** (77 to 92%) | 50% (39 to 61%) | 21% | **96%** (90 to 99%) | 0% | 0% |
| far, 20 | **0%** (0 to 16%) | 100% (84 to 100%) | 100% | 100% | 100% | 0% |
| All with groups, 100 | 69% (59 to 77%) | 60% (50 to 69%) | 37% | **97%** (92 to 99%) | 20% | 0% |
| No groups, 120 (right = one group) | **75%** (67 to 82%) | 75% | 38% | **0%** (0 to 3%) | 0% | 0% |
| 9 real sets, mean AR | .16 | .16 | .32 | .30 | .47 | **.54** |
| *32 benchmark sets, fitted, not a result* | *17* | *14* | *13* | *14* | | |

Paired, own-top against own-strict: long and thick +29 -0 (p < .001), far +0 -20, together +29 -20 (p = .25).

| Prediction | Found | Verdict |
|---|---|---|
| P1 long and thick: at least 5 more than own-strict | 29 more | Held |
| P2 far: own-top at most 5, own-strict at least 17 | 0 and 20 | Held |
| P3 no groups: the same sets false, at most 30; HDBSCAN at least 90 | the same 30; 120 | Held |
| P4 real sets: none at .95; own-top not better by more than .02 | none; equal | Held |
| P5 the 32 sets: 17 | 17 | Held (fitted) |

**Errors traced** (`code/ex/trace9.py`)
- **far, 20:** the drop between the first and the second split is 13 to 30 times, much larger than on spirals (about 2.5). So no factor can save both: a big drop does not mean that the finer split is false.
- **Spirals 9 and waves 2 missed by own-top:** the drop is under 2, so there is only one level.
- **No groups, 30 false:** 19 of 20 single spirals, waves 4, cross 3, frames 2, fade 1, tyre 1. Why the spiral is cut is not known.
- **dunn on far:** k-means with 2 groups gets an infinite score, so a pool judged by dunn is right on 2 of 20 only. The same fault as in EX6.
- **Real sets:** own-strict finds nothing or little on groups that touch. k-means and mixtures are far better there.

**Seen afterwards, not results**
- Factor 1.5 gets 80 of 80 on the long and thick shapes, and also 0 on far.
- **HDBSCAN 1% as the answer, own-strict only as the "no groups" gate:** 97 of 100 with groups and 90 of 120 without on this data. On the 32 sets 13 (twodiamonds is lost), with 2 false of 35 on EX5's empty sets where HDBSCAN alone has 30. On the real sets mean AR .14.

**Verdict.** Not adopted as the only answer: right for long, thick groups, wrong when one group is far away. By the plan both levels may go to the pool; but the pool's judge fails on far, so nothing changes yet. Best on the 32 sets stays 17. **Next (EX10): AuToMATo, a published method for the same task, on our 32 sets.**

## EX10: how does AuToMATo, a published method, do on our sets?
**Card:** [C26](component-research/C26-automato.md). Written 2026-12-23, before it was run on any benchmark set.

**What changes:** a new proposer that decides the number of groups itself, with the authors' defaults (k = 10, 1,000 draws, 65%, features scaled to 0..1). Nothing is tuned. **Held:** the four answers of EX5's pool, dunn, and the gate.

**Data.** The 32 development sets; EX1's 35 sets without groups; EX9's thick shapes with 1,000 points (60 with groups, 72 without), all the same draws as before. Two sets of bootstrap draws.

**What was already seen.** The stand-ins (22 sets, seed 7777; of the thick shapes the first draw of each kind, seed 8501, with 60 draws): no groups in 13 of 13 empty sets with the first draws, 1 of 13 false with the second (one ring); wrong on two spirals (3 groups) and four waves (5). Nothing was changed after that. The authors tested on this collection, so the defaults may suit it.

**Predictions**
- **P1.** AuToMATo alone solves 10 to 16 of 32.
- **P2.** EX5's pool with AuToMATo added, by dunn: 16 to 19 (without: 17).
- **P3.** EX1's empty data: groups in at most 6 of 35. Thick empty shapes: at most 10 of 72.
- **P4.** The two sets of draws differ in at most 3 of the 32 solved or not.
- **P5.** It solves at least one set that none of the four answers solves.
- **P6.** s2, s3, s4 (groups that overlap) stay unsolved.

**Pre-mortem.** *Looks good and is wrong:* the 32 sets have been used nine times now; the pools are read off the same sets. *Our code is wrong:* it is our own version, not the authors' program; a difference to their figures would not show here. The movement of the diagram is checked against trying all pairings, the joins against a hand-made case.

**What each outcome means.** Alone 18 or more: it becomes the main proposer and goes to the 9 real sets next. Pool 19 or more: the same. P3 held but few sets solved: use it as the "no groups" gate. P3 failed: not better than what we have.

**Also printed, not predicted:** HDBSCAN 1% used only where AuToMATo finds groups; the best number of hills with the labels (a ceiling).

**Build and timing (2026-12-23 01:48).** Code: `code/ex/peaks.py`, `ex10.py`, `recount10.py`. Self-checks and stand-ins passed. Laptop, 1,000 draws: 6 s with 1,000 points, 14 s with 3,000, 39 s with 9,000; twice per set, so about 55 processor-minutes. **Expected on Kaggle: 30 minutes** (doubled). Sent 2026-12-23 01:48 as `levels-dev-ex10`, seed 8101 (as EX1 and EX6).

**Result (2026-12-23 02:18).** Kaggle ran 1,538 s (26 minutes; expected 30), 199 sets, no errors. Source: `results/ex/kaggle-ex10.json`. The recount rebuilds the labels from the saved joins and agrees in every case.

| | Solved, 32 development sets | Against always-H (14) | EX1's empty data, false |
|---|---|---|---|
| **AuToMATo alone** | **11** (20 to 52%), mean AR .65 | +1 (parabolic), -4 (atom, chainlink, chameleon_t5, twodiamonds), p = .38 | **1 of 35** (one ring) |
| EX5's pool | 17 (36 to 69%) | +4 -1, p = .38 | 5 of 35 |
| **EX5's pool with AuToMATo added** | **17** (36 to 69%) | +4 -1 | 5 of 35 |
| AuToMATo in place of HDBSCAN | 16 (34 to 66%) | +4 -2 | 5 of 35 |
| HDBSCAN 1% if AuToMATo finds groups | 12 (23 to 55%) | +0 -2 (chameleon_t5, twodiamonds) | 1 of 35 |
| *best number of hills, with the labels (a ceiling)* | *18* | | |

| Thick shapes, 1,000 points, the same sets | AuToMATo | own-strict | HDBSCAN 1% |
|---|---|---|---|
| With groups, 60 | 48 (68 to 88%) | 37 | **57** |
| Without groups, 72 (right = one group) | **64** (80 to 94%) | 54 | 0 |

| Prediction | Found | Verdict |
|---|---|---|
| P1 alone 10 to 16 | 11 | Held |
| P2 pool with it 16 to 19 | 17, the same sets | Held |
| P3 false on at most 6 of 35 and 10 of 72 | 1 and 8 | Held |
| P4 the two draws differ on at most 3 | 0 | Held |
| P5 solves one that none of the four solves | none | **Failed** |
| P6 s2, s3, s4 stay unsolved | .94, .68, .60 | Held |

**Errors traced** (`code/ex/trace10.py`), 21 missed
- **Right hills there, wrong number kept, 7:** a2, a3, twodiamonds, labirynth, chameleon_t4 (too few), atom and chainlink (too many).
- **Hills never right, whatever the number, 14:** a1, chameleon_t5, chameleon_t8, engytime, graph, isolation, mk2, mk3, mk4, s2, s3, s4, x2, x3. s2 (.94) and a1 (.94) are just under the mark.
- **"One group" where there are several, 5:** chameleon_t5, engytime, twodiamonds, x3, x2.

**Seen afterwards, not a result:** AuToMATo as the gate of EX5's pool instead of own-ground: 16 of 32, false on 1 of 35.

**Verdict.** By the plan: not a new main proposer, and it adds nothing to the pool. **It is the best answer so far to "are there groups at all?"** on made-up empty data, at the price of one or two solved sets. Not adopted as the gate yet: it has not been run on the 9 real sets, and it says "one group" on five benchmark sets that have groups. This is our own version of the method with the authors' defaults, not their program.

# The rebuild loop (from 2026-12-23, [LOOP-REBUILD.md](LOOP-REBUILD.md)). Goal: mean AR .85 on each of three collections

## EX11: a judge that learns which answer is right
**Component:** number of groups + judge + gate (10 of 15 failures). **Card:** [C27](component-research/C27-a-judge-that-learns.md). Plan written 2026-12-23, while the code was in its self-checks and before any judge was trained.

**What changes.** Instead of four answers, one formula and one gate: about 200 answers per data set (k-means, Ward, average link, Lumbermark's tree with two settings, mixtures of two kinds, spectral, HDBSCAN with four sizes, "one group"), 30 label-free measures of each, and a forest of random trees that has learned to predict the true AR. The answer with the highest predicted AR is given.

**Training data.** Ten families of made-up data (`code/ex/worlds.py`), about 1,500 sets, seed 8601. **Held:** the 32 sets and the 9 real sets are not used for training, for choosing measures, or for settings.

**How it is judged**
1. **Left-out family:** train on nine families, test on the tenth, ten times. This is the validation.
2. Trained on all ten: the 32 development sets, the 9 real sets, EX1's 35 empty sets. **One look with the settings fixed before.**
3. Beside it: HDBSCAN 1%, best silhouette, the best answer with labels (a ceiling), and on the 9 real sets a classifier told the labels.

**Settings fixed now:** extremely randomised trees, 400, at least 5 rows per leaf, every data set the same weight. No other model is tried before the first look.

**Predictions**
- **P1.** Left-out families: mean AR .70 to .85; HDBSCAN 1% at least .10 lower.
- **P2.** 32 development sets: mean AR .80 to .90 (now .801).
- **P3.** 9 real sets: .40 to .60.
- **P4.** Empty data: groups in at most 7 of 35.
- **P5.** Ceiling (best of all answers, with labels) on the 32 sets at least .95.

**Validation threshold:** left-out families at least .80, **and** at least .10 above HDBSCAN 1%, **and** no family below .60. For the goal: .85 on each collection.

**Pre-mortem.** *Looks good and is wrong:* the families share code, so a left-out family is not fully new; the 32 sets have been used nine times, though not by this judge. *Fails for a dull reason:* a measure behaves differently at sizes the training never had (32 sets go up to 9,000 points, training to 3,000). *Hidden help:* our makers include shapes common in all benchmark collections.

**What each outcome means.** Threshold met: this judge replaces dunn, the gate and the number rules. Not met: sort its errors by family, repair the largest cause (more families, better measures, or better answers), new seed, same threshold.

**What was already seen before the run** (stand-ins, seed 7777, 60 training sets, `results/ex/standin/ex11.json`): the judge was above HDBSCAN 1% on all ten left-out families (.99, .66, .99, .81, .90, .30, .32, .74, .57, .92 in the order of `worlds.py`), above silhouette on nine; weak on rings and curves. Iris .57 and wine .81 (2 of the 9 real sets, seen now). Empty data: one group on 5 of 7. The stand-in "stretched" got 0: with 3 features or fewer we do not give each feature equal spread. **Nothing was changed after this.** The best possible answer on the ring family averaged only .74 there: some made-up rings overlap.

**Build and timing (2026-12-23 03:53).** `worlds.py`, `answers.py`, `ex11.py`; self-checks pass (adjusted Rand and silhouette equal scikit-learn's). Laptop: about 5 s per set with 1,000 points, 7 s with 3,000, 23 s with 9,000. About 2 processor-hours for 1,551 sets, then 11 forests. **Expected on Kaggle: 60 to 90 minutes.** Sent 2026-12-23 03:53 as `levels-dev-ex11`, seed 8601.

**Correction (2026-12-23 03:56, before the result).** Above it says the judge beat HDBSCAN 1% on all ten families in the stand-ins. **That was wrong.** When two methods give the same answer, `answers.py` keeps only the first name, so HDBSCAN's answer was often missing and I counted it as 0. Computed on its own (`code/ex/plain.py`): the judge was above HDBSCAN on 5 of 10 families (gauss, highdim, boxes, scene by .003, warp), below on 5 (many, tails, rings, curves, dense); mean .72 against .64. HDBSCAN's true figures for the full run are in `results/ex/plain11.json`: .62 on average over the ten families; `recount11.py` uses them, not the ones in `ex11.json`.
**A second effect, not repaired in this run:** dropping equal answers also hides from the judge that several methods agree *exactly*, which is strong evidence. To be repaired in the next round.

**Added 2026-12-23 04:31, before the result:** a second baseline for the 9 real sets, k-means with the number chosen by silhouette: AR .536, plain accuracy .703 (HDBSCAN 1%: .345 and .557). Prediction P3 (.40 to .60) is unchanged; a judge inside that range can still lose to this baseline. The loop's goal on the real sets is now plain accuracy ([decisions](decisions-log.md)); the validation threshold of EX11 is unchanged.

**The run is late (2026-12-23 05:55).** Expected 60 to 90 minutes; still running after two hours. Not doubled as in earlier runs, and the eleven forests were not timed at full size. Timed now: 18 minutes on four processors at our speed. With Kaggle at 1.9 to 2.9 times our processor time: about 92 to 139 minutes from its start at 03:58.

**Result (2026-12-23 06:30).** Complete at about 06:22, 8,685 s (145 minutes), no errors, 1,576 sets. Recounted by `code/ex/recount11.py` from the saved table: the same choice on all 1,576. Made-up data and development sets, one seed (8601).

| | Judge | HDBSCAN 1% | Best answer with labels |
|---|---|---|---|
| Left-out families, 1,500 sets, mean AR | **.819** (.804 to .833) | .619 | .951 |
| 32 development sets, mean AR | **.747** (.653 to .834), 10 solved | .775, 14 solved | .963 |
| 9 real sets, mean AR | **.614** (.420 to .784) | .345 | .704 |
| 35 empty sets, right | 35 | 5 | 35 |

By family: gauss .936, many .831, highdim .940, tails .944, boxes .756, **rings .579**, curves .673, scene .846, warp .774, dense .915. Above HDBSCAN on all ten.

**Real sets, plain accuracy .769 with AR .614** (one group: .372 with AR 0; k-means with silhouette: .703 with AR .536). Difference to k-means with silhouette .066 in accuracy (95% -.014 to .149), better on 5, worse on 2: **may be luck with nine sets.** For glass, ecoli and yeast the accuracy and AR here leave out classes with fewer than 10 members, because the laptop copies lack them (9, 9 and 5 rows); glass and ecoli rows were matched to Kaggle's by an exact AR, yeast's answer was made again here with nearly equal group sizes (`code/ex/accuracy.py`).

**32 sets, against EX5's pool (.801):** -.054 (-.182 to .076), not shown to be different, but not better. Gains above .05 on 8 sets (largest: x3, chameleon_t5, mk2, x2), losses on 13 (largest: engytime, windows, mk4, atom, ring_noisy, target, ring).

**Predictions.** P1 held (.819; HDBSCAN .20 lower). **P2 failed** (.747, below .80). **P3 failed, on the good side** (.614, above .60). P4 held (0 of 35). P5 held (.963).

**Verdict: threshold not met, not adopted.** Two of three parts hold (.819 is at least .80; .20 above HDBSCAN is at least .10); the third does not: rings .579 is below .60. The threshold does not move.

**Errors traced** (`code/ex/trace11.py`; 462 sets where the judge lost more than .1 against the best answer: 447 made-up, 15 of the 32).
- Made-up: **cut too fine 208**, too coarse 132, "one group" instead of several 71, several instead of one 26, right number but wrong shape 10.
- Lost AR is largest in curves (38), rings (32), boxes (30), many (23). Too fine: scene, curves, rings. Too coarse: many. "One group": boxes and rings.
- The 32 sets: too fine 10, too coarse 4, "one group" 1. On atom, target, ring, ring_noisy, ring_outliers and mk4 the right answer was in the list, HDBSCAN gave it too, and the judge took 8 to 49 pieces.
- On those six the chosen cut has the *higher* agreement measures (for ring .91 against .69) and the higher silhouette. *Reading, not tested:* k-means, Ward and average link agree with each other on compact pieces, so agreement rewards cutting a ring into pieces; the agreement measures are also the ones the forest uses most.
- False groups on one-group sets of the left-out families: 26 of 378 (curves 13, warp 7, rings 6). So "35 of 35" on EX1's empty sets does not hold for every kind of one-group data.
- Rings: the best possible answer averages only .801, so part of the loss there cannot be repaired by a judge.

**Mistake in the recount:** `recount11.py` read the table again for every set and took 6.8 GB of memory (the rule is 1 GB). Stopped by process id, repaired (read once), run again in 1 s.

**A guess tested and refused (2026-12-23 06:42; `code/ex/trace11b.py`; made-up families only, seed 8601).** The guess above, that the agreement measures make the judge cut thin shapes too fine, **is wrong.** A small copy of the judge (a third of the training sets, 40 trees; mean .805, the full one .819) was trained with and without them:

| | All | Rings | Curves | Scene | Cut too fine (sets) |
|---|---|---|---|---|---|
| All measures | .805 | .552 | .607 | .837 | 256 |
| Without the 9 agreement measures | .767 | .501 | .548 | .829 | 259 |
| Without the names of the methods | .809 | .546 | .601 | .830 | 248 |

Without agreement it is worse by .038 (.027 to .049) and cuts too fine as often. The agreement measures stay.
**What the lost sets show instead:** on rings and curves the right answer is mostly another cut of the *same* tree the judge chose from (46 and 48 of the lost sets: tree with setting .25), with about 3 groups where it chose 6, and only 7 to 9 of about 200 answers are near the best. So the open question is where to cut one tree on thin shapes. *Not tested yet:* that no measure looks at the border along the chain itself.
Rule not kept: this took 350 s on the laptop, over the two minutes the rule allows; it should have gone to Kaggle or been made smaller.

**Why "one group" is said where there are several (2026-12-23 07:15; made-up families of EX11, from the saved results).**

| Family | Wrongly "one" | Best possible AR on those sets | Dip at the borders of the best answer, there / other sets | Points, there / other sets (medians) |
|---|---|---|---|---|
| boxes | 27 of 115 | .87 | 1.0 / 2.0 | 408 / 776 |
| rings | 19 of 107 | **.36** | .6 / 2.7 | 614 / 734 |
| warp | 8 of 108 | .65 | 1.0 / 3.2 | 1,582 / 738 |
| highdim | 6 of 109 | .78 | -1.2 / 4.1 | 406 / 929 |

- **Rings: mostly not repairable by a judge.** On those 19 sets none of the 200 answers is near the truth (.36): the makers drew rings that run into each other. Other answers could still help.
- **Boxes: repairable.** The right answer is in the list (.87); the sets are small and the dip at the border is weak. The judge is not sure there (it expects .52, for true one-group sets .67). This is the next cause to research after number 14.

## EX12: how do two published transformers do on our sets?
**Card:** [C28](component-research/C28-two-transformers-taken-apart.md). Asked for by the owner. Written 2026-12-23, before either model was run by us and before EX11's result was known.

**What:** TabClustPFN and TabK, the authors' own code and weights at fixed versions, their own preprocessing, nothing tuned. TabK says only the number of groups; k-means, a mixture and Ward then make them. **On:** the 32 development sets, the 9 real sets, and the first 20 sets of each of EX11's ten families (same draws, so set by set beside our judge). Two passes: a small one to see that it runs, then all.

**Where:** Kaggle only; nothing is installed on the laptop. TabClustPFN's licence forbids commercial use: test only.

**Predictions**
- **P1.** 32 sets: TabClustPFN mean AR .35 to .60, below HDBSCAN 1% (.775) and EX5's pool (.801).
- **P2.** 9 real sets: TabClustPFN .40 to .65, above HDBSCAN 1% (.35).
- **P3.** TabK + the best of its three partners: within .10 of TabClustPFN on the real sets.
- **P4.** Made-up families: TabClustPFN best on gauss, highdim and tails (at least .75 on sets with 2 to 10 groups), under .50 on rings and curves.
- **P5.** Told the number of groups, TabClustPFN gains less than .10 on the real sets.

**Pre-mortem.** *Unfair to them:* sets with one group, or more than 10 or 15, cannot be right by design, so figures are also given for 2 to 10 groups only; many of our sets have more rows than their training. *Unfair to us:* our makers trained our judge. The 32 sets favour shapes; theirs is built for tables.

**What each outcome means.** Better than our judge on real sets: it becomes one of the proposers (as a test; its licence must be settled before any other use), and its ideas go into ours. Weak on shapes: that is the gap a model of our own would have to fill.

**Small pass sent 2026-12-23 06:31** as `levels-dev-ex12-small`, seed 8601, scale .1: 15 sets, to see that both models load and to time them. Before sending: loading is now forced to weights only (`TORCH_FORCE_WEIGHTS_ONLY_LOAD`), as our rule for downloaded files asks; the script did not do so. Predictions unchanged.

**Small pass, result (2026-12-23 06:42): half of it failed.** TabK ran on all 15 sets (.2 to 28 s each, 28 s with 4,096 points). TabClustPFN gave an error on all 15: its code imports R (`rpy2`) when it starts. Read in their source at our fixed version: R is used only in `generate_mixsim_params`, which makes *their training data*; grouping never calls it. So an empty stand-in replaces the import; their model, weights and preprocessing are untouched. The new small pass adds the largest development set (isolation, 9,000 points) to time the worst case. Some TabK scores were seen (15 sets); predictions unchanged.

**Second small pass (2026-12-23 06:54):** both models ran on all 16 sets, no errors, 331 s in all (`results/ex/kaggle-ex12-small2.json`). TabK's time grows with the square of the number of points (119 s with 9,000); TabClustPFN 27 s there. **Full pass: 241 sets, expected 55 to 120 minutes** (timed on Kaggle itself, from these times and the true sizes; sets with many features, digits and cancer, were not timed). Scores of these 16 sets have now been seen, among them 4 of the 32 and 2 of the 9 real sets; the predictions stay as written before.

**Result (2026-12-23 07:42).** Full pass complete at about 07:40, 2,540 s (42 minutes; expected 55 to 120), 241 sets, no errors. Counted again from the saved labels by `code/ex/recount12.py`: 206 sets, none different. The other 35 (the 32 sets, not on the laptop; glass, ecoli, yeast, whose laptop copies lack small classes) keep Kaggle's scores. TabK's partners were not saved as labels. Mean AR:

| | 32 development sets | 9 real sets | Made-up, 200 | Made-up, 2 to 10 groups, 129 |
|---|---|---|---|---|
| TabClustPFN | .432 (.344 to .523), 2 solved | .546 (.394 to .682) | .448 | .652 |
| TabClustPFN told the number | .610 (25 sets), 6 solved | .570 | .668 (129) | .668 |
| TabK + mixture (its best partner) | .443, 4 solved | .492 | .405 | .573 |
| EX11's judge (left-out families) | .747, 10 solved | .614 | .847 | .817 |
| HDBSCAN 1% | .775, 14 solved | .345 | | |
| k-means with silhouette | | .536 | | |

TabClustPFN minus the judge: 32 sets -.315 (-.433 to -.195); real sets -.068 (-.187 to .045), **may be luck**; made-up with 2 to 10 groups -.165 (-.217 to -.117).

**Predictions: all five held.** P1 .432, below HDBSCAN and the pool. P2 .546, above HDBSCAN. P3 TabK's best partner .054 behind. P4 with 2 to 10 groups gauss .92, highdim .85, tails .89; rings .27, curves .08. P5 told the number: +.024 on the real sets.

**Verdict: neither model is adopted or offered as a proposer.** Neither is better than our judge on the real sets, which was the condition written before.

**What it does not say.** (1) The made-up comparison favours us: our makers also trained the judge (other families, same author). (2) The 32 sets are mostly shapes; these models are built for tables. (3) On the real sets TabClustPFN (.546) is level with plain k-means and silhouette (.536). (4) They cannot say "one group", and TabClustPFN not more than 10.

**What we learn from the errors.**
- **The number of groups is their weak point too:** right on 3 of the 32 sets (judge 12). Told the number, TabClustPFN is exact on atom, ring, ring_noisy and twodiamonds, where our judge is not.
- Curves stay near 0 even in the range they were made for: the gap a model of our own would have to fill (idea I36).

## EX13:: cut fine, then join by overlap (our own KNOB-SynC)
**Card:** [C31](component-research/C31-cut-fine-then-join.md). Component: number of groups and proposer. Written 2026-12-23 04:55, before our code existed or ran, and before EX11's result.

**What:** `code/ex/knob.py`, written by us from the paper (arXiv 1805.09505, source text read), not from their package. k-means for 1 to max(√n, 50) groups; the number of pieces by the jump statistic; overlap of two pieces from the smoothed spread of real distances to centres; join the pair with the most overlap and all pairs above κ times the total overlap; stop when the total no longer falls; κ from 1, 2, 3, 4, 5, ∞ by the smallest final overlap.
**Our choices where the paper is silent or too slow:** 10 starts for k-means (theirs: n·K·p); features scaled by their spread only when the widest is more than 4 times the narrowest (their rule); no kernel components for more than 10 features (their kernel is not named in the text read); **one group:** allowed only when k-means itself says one, or when joining two pieces that are still not separated at the end. Both kinds are counted apart.

**On:** (a) the same ten families and the same draws as EX11 (seed 8601, first 40 per family), so set by set beside EX11's 200 answers; (b) fresh draws (seed 8701, 40 per family); (c) EX1's 35 empty sets; (d) one look at the 32 and the 9 real sets.

**Predictions**
- **P1.** Families, mean AR .60 to .75 (HDBSCAN 1%: .62).
- **P2.** Rings and curves at least .75; many and dense under .65.
- **P3.** Empty data: right on fewer than half of the 35. It was never shown on such data.
- **P4.** 9 real sets: plain accuracy .60 to .75, not clearly above k-means with silhouette (.703).
- **P5.** 32 development sets: mean AR .65 to .80, below EX5's pool (.801); s3 and s4 not helped.

**Validation threshold:** alone at least .10 above HDBSCAN 1% on (b); **or**, as one more proposer, it raises the best-possible answer on (a) by at least .01 mean AR. Neither: not adopted.

**Pre-mortem.** *Looks good and is wrong:* the families were made by us and are mostly shapes, which favours it. *Fails for a dull reason:* the jump statistic picks too few pieces on shapes, so there is nothing to join; checked by noting the number of pieces. *Unfair to it:* fewer k-means starts, no kernel components.

**What each outcome means.** Alone good: it becomes a main proposer and its order of joins is studied for levels. Only adds: one more answer for the judge. Neither: joining is tried once more on mixture pieces, then parked.

**Build notes for number 13 (2026-12-23 04:58; nothing run on the test draws or on any benchmark).** `code/ex/knob.py` agrees with slow definitions (smoothed distribution by numerical integration, group overlap by loops, total overlap by hand). Seen on a few design shapes (`code/ex/tryknob.py`, seeds 0 and 8699), so no longer blind:
- **My shortcut was wrong:** with 10 k-means starts the jump statistic cut three plain blobs of 100 points into 45 pieces; with 100 starts, 3. Now 30,000/n starts, between 10 and 100, and at least 10 points per piece on average (the second is our addition).
- **Joining alone:** three blobs are right from 3 to 25 pieces; two waves right with 10 pieces, .62 to .75 with more; ring with a core at best .37 with given pieces and .64 with its own number.
- **No groups:** one round cloud gave 5 groups, a flat square 2. Fits P3.
- **Cause found:** in the paper's formula the overlap of a joined group is raised to the power of its number of pieces. The larger a group grows, the more separate it looks, so it stops growing. *Our reading; it would also explain the crumbs in the authors' tables, not shown.*
**The predictions above stay as written.** A second version, to be named before the run: the overlap of two groups = that of their two closest pieces, no power. The faithful version is run beside it.

**Second version for number 13, design figures (2026-12-23 05:20; made-up practice data, seed 8699, 24 sets in each of the ten families, no benchmark).** `knob.tree`, `cut`, `touch`: k-means pieces (15 points each, at most 50), a tree of the strongest overlaps between pieces, no power.
- *Is there a signal?* (`tryknob2.py`) Overlap of neighbouring pieces, inside a group against across: the inside one is larger in .78 to .99 of pairs on eight families, **but only .41 to .62 on rings and curves**. Its usual size differs much between families (.02 to .4), so one fixed bar cannot work.
- *Choosing the cut without labels* (`tryknob3.py`), edges under a share of the middle overlap: mean AR .49, .52, .49 for shares .03, .1, .2. **Worse than HDBSCAN 1% (.57).** One group right on 30 of 64.
- *Choosing the cut with labels* (`tryknob4.py`, a ceiling, not a result; 1 to 50 groups for all):

| Overlap tree | Same pieces, joined by distance (single link) | Ward | k-means | Average link |
|---|---|---|---|---|
| **.875** | .861 | .827 | .821 | .813 |

  Against the best of Ward, average and k-means: higher by .02 or more on 47 sets, lower on 41, of 240. The gain is on rings, curves and scene; on clouds the plain methods are equal or better.
- **Reading:** most of the gain comes from cutting into pieces first, only .014 from the overlap measure (one seed, no interval computed). The tree is good, the rule for the number is not: the same bottleneck as before. So this version's use is as **a proposer whose cuts the learned judge chooses from**, not alone. Rings and curves stay weak (.66, .60) even with labels: pieces of 15 points are too coarse for thin shapes that lie close.
- The share .1 is kept for the run and not tuned further.

**Run script for number 13 (2026-12-23 05:36):** `code/ex/ex13.py <seed> <scale> <processors>`, tried end to end on 28 sets (seed 8699, scale .025), no errors. Laptop: 2 to 10 s per set, most of it the many k-means starts. 876 sets, about 1.5 processor-hours here; **expected on Kaggle 45 to 70 minutes** (first written as 30 to 60; corrected 2026-12-23 05:55: it uses 1.9 to 2.9 times our processor time in EX9 and EX10; the largest sets, 5,000 to 9,000 points, are not timed).
**Seen in this try, so not blind any more:** the first set of each family of part (a) (10 of 400: knob .51, touch .49, HDBSCAN .41, best cut .88), iris (knob .54, touch .56, HDBSCAN and k-means .57), 7 empty sets (paper's version never says one group, second version on 3 of 7). Nothing was changed after it.

**Do finer pieces help thin shapes? (2026-12-23 06:18; practice data, seed 8699, 240 sets; `code/ex/tryknob5.py`.)** Best cut chosen with labels, at most 50 groups: ceilings, not results.

| Offered | All ten families | Rings | Curves |
|---|---|---|---|
| Overlap tree, 15 points per piece | 0.875 | 0.656 | 0.604 |
| Overlap tree, 8 points per piece | 0.862 | 0.686 | 0.712 |
| Overlap tree, 5 points per piece | 0.793 | 0.582 | 0.661 |
| Single link on all points | 0.780 | 0.669 | 0.852 |
| Both trees (15 and 8) | 0.899 | 0.712 | 0.721 |
| Ward, average link, k-means together | 0.845 | 0.448 | 0.433 |
| The same with single link | 0.925 | 0.694 | 0.852 |
| All together | 0.935 | 0.745 | 0.864 |

- **Finer pieces help curves a little and hurt clouds.** No single size is right.
- Plain single link is the best single method here on curves: thin shapes need the finest scale. (Part of the ring sets overlap, so their ceiling stays low; see EX11's build notes.)
- The two trees add 0.010 (95% 0.003 to 0.018) to the best answer of the four plain methods. *More answers always raise such a ceiling; whether a judge can use them is not shown.*
- **Number 13 is not changed by this.** For the next round of the judge: offer several scales, single link among them.

**Sent 2026-12-23 07:43** as `levels-dev-ex13`, seed 8701, scale 1, expected 45 to 70 minutes. Predictions and threshold unchanged.

**How the threshold will be read, fixed 2026-12-23 07:55 while the run is going and before any result was fetched** (`code/ex/recount13.py`). (a) "Alone" = `knob` (the paper's) or `touch` (ours), fresh draws, minus HDBSCAN 1%. (b) "One more proposer" = the best answer over *all cuts* of our tree of pieces, added to EX11's answers on the same draws; the single answers of `knob` and `touch` are shown beside it. **Weakness of (b):** up to 50 more answers can only raise a best-possible score, so passing (b) means "worth offering to the judge", not "better". Labels of the made-up sets were not saved, so a few of them will be computed again on the laptop as the second count.

**Result (2026-12-23 09:30).** Complete, 5,187 s (86 minutes; expected 45 to 70, **too short again**), 876 sets, no errors. Second counts: scores of 6 real sets from the saved labels (24 values, none different; glass, ecoli, yeast not possible here, the 32 sets not on the laptop); 12 fresh made-up sets computed again on the laptop (`code/ex/second13.py`), none different. Mean AR (95% range):

| | Paper's version | Our second version | HDBSCAN 1% | k-means with silhouette | Best cut of our tree, with labels |
|---|---|---|---|---|---|
| Fresh made-up, 400 | .492 (.454 to .532) | .530 (.487 to .573) | **.639** | .501 | .903 |
| EX11's draws, 400 | .487 | .574 | **.620** | .480 | .909 |
| 32 development sets | .458, 2 solved | .408, 6 solved | **.775**, 14 solved | .527, 6 solved | .827 |
| 9 real sets | .222 | .200 | .301 | **.537** | .572 |
| 35 empty sets | .000 | .371 | .143 | .000 | |

**Threshold: failed on both halves.**
- (a) Alone, minus HDBSCAN on fresh draws: paper's version -.147 (-.178 to -.116), ours -.109 (-.150 to -.067). Needed: +.10.
- (b) As one more proposer: the best possible answer rises by .003 (.001 to .005) with all cuts of our tree, by .000 with the single answers. Needed: .01. The easy half, and still not reached. Only rings gain (.019).

**Predictions**
- P1 **failed**: .492 and .530, not .60 to .75.
- P2 **half**: rings .28 and .43, curves .24 and .38, far under .75; many (.50, .23) and dense (.50, .54) under .65 as said.
- P3 **held**: right on 0 and 13 of 35 empty sets.
- P4 **failed on the low side**: plain accuracy .486 and .494 on the 6 real sets that can be counted here; k-means with silhouette .775 on the same six. AR on all nine .222 and .200.
- P5 **failed on the low side**: .458 and .408, not .65 to .80; s3 and s4 not helped, as said.

**Verdict: not adopted, neither alone nor as a proposer.**

**What it does not say.** The authors report .91 on shapes and .69 on real tables with their own package; ours is written from the paper, with fewer k-means starts, a floor on points per piece and no kernel components for more than 10 features. **We did not reproduce their scores,** and cannot tell how much of the gap comes from our version and how much from the data. (On the sets we share: E. coli .72 there, .43 here; yeast .22 against .10; wine .92 against -.01.)

**What we learn from the errors.** The tree is good (.903 with the right cut), the rule for where to cut is not (.530): **the same bottleneck as in every experiment so far.** Offering more answers no longer helps on made-up data; choosing does.

**Consequence for number 14, decided before it runs:** its plan offered the trees of pieces (15 and 8 points) as new answers. The 15-point tree has now failed as a proposer, so **both trees are taken out**; single link, the path measure and exact agreement stay. The 8-point tree was not tested here; it is dropped with the other, to keep the list short. The plan written for the case "neither" (one more try with mixture pieces) is parked: the ceiling is not what is missing.

## EX14: the learned judge, round 2
**Card:** [C27](component-research/C27-a-judge-that-learns.md), section 5. Component: number of groups + judge + gate, round 2 of at most 3. Plan written 2026-12-23 06:58, before its code existed, before EX12's full result and before number 13.

**What changes against EX11 (three things, all from its errors):**
1. **One new measure:** the silhouette on path distance (DISCO's distance), with its place among the answers and the best value for the data set.
2. **Exact agreement is counted:** how many kinds of method gave this very answer. EX11 threw this away.
3. **New answers:** single link; trees of k-means pieces with 15 and with 8 points per piece (number 13's tree, joined by overlap).

**What is held:** the ten families and their makers, 150 sets each, the forest and its settings, all other measures and answers, the tests. **New seed: 8801.** Not repaired here: scaling with 2 or 3 features (idea I38).

**Predictions**
- **P1.** Left-out families: mean AR .83 to .88 (EX11: .819).
- **P2.** Rings at least .62 and curves at least .72 (EX11: .579 and .673).
- **P3.** No other family falls by more than .03.
- **P4.** 32 development sets: .78 to .86 (EX11: .747).
- **P5.** 9 real sets: plain accuracy within .03 of EX11's .769 (AR then .614): nothing here is made for them.
- **P6.** Without the new measure (same table, forest trained again), rings and curves together lose at least .03.

**Validation threshold, the same as EX11's:** left-out families at least .80, **and** at least .10 above HDBSCAN 1%, **and** no family below .60. For the goal: .85 on each collection.

**Pre-mortem.** *Looks good and is wrong:* the new measure was chosen after seeing rings and curves fail, so these two families no longer count as unseen; the new seed only guards against luck of the draw. The 32 sets were looked at in EX11's errors too. *Fails for a dull reason:* the measure is computed on at most 900 points of a set; one stray point joins two groups on path distance. *Hidden cost:* more answers means more chances for a wrong one to look good.

**What each outcome means.** Passed: this judge replaces dunn, the gate and the number rules; the whole system is run. Only rings still fail: compare with their ceiling (.80 in EX11) and say so. P6 fails: the gain, if any, comes from the new answers, not from the measure.

**Build and timing for number 14 (2026-12-23 07:05).** `code/ex/answers2.py`, `ex14.py`. Self-checks pass: path distance equals the slow way; the silhouette equals scikit-learn's; EX11's answers are all still there. One slow step in `answers.py` was replaced (measuring twice as fast; largest change in any measure on three sets: 0). Tried end to end on stand-ins (seed 7777, scale .01), no errors; with 2 training sets per family its scores say nothing. Laptop: 6 to 15 s per set, about 310 answers instead of 220. Estimate for 1,576 sets and eleven forests at Kaggle's speed: **2.5 to 4 hours.** To be sent only after number 13 is closed.

**Change before the run (2026-12-23 09:32), from EX13's verdict:** the trees of pieces are out; the new answers are single link only. Nothing else changed: same predictions, same threshold, same seed. Self-checks pass again; 7 sets were run through the final code without errors (seed 7777; their scores mean nothing, the forest had seen them). About 250 answers per set and 83 columns. Laptop: 2 to 14 s per set, 8 s on average, so about 3.5 processor-hours; with Kaggle's factor of 2 to 3 and four processors, plus eleven forests: **expected 2 to 3.5 hours.**

**Sent 2026-12-23 09:33** as `levels-dev-ex14`, seed 8801, scale 1.

**How it will be counted, fixed 2026-12-23 09:36, before any result** (`code/ex/recount14.py`): every choice looked up again in the table; the threshold as written; P3 compares each family with EX11's figure on *other* draws, so part of any change is luck of the draw; P6 on a small copy of the judge (a third of the training sets, 40 trees), without the three path columns.

**Result (2026-12-23 12:21).** Complete at about 12:08, 9,188 s (153 minutes; expected 2 to 3.5 hours), 1,576 sets, no errors. `recount14.py`: the same choice on all 1,576. Development data, one seed (8801).

| | Judge | EX11's judge | HDBSCAN 1% | Best answer with labels |
|---|---|---|---|---|
| Left-out families, 1,500 sets, mean AR | **.837** (.822 to .851) | .819, other draws | .632 | .951 |
| 32 development sets, mean AR | **.745** (.641 to .839), 12 solved | .747, 10 solved | .775, 14 solved | .964 |
| 9 real sets, plain accuracy / AR | **.742 / .599** | .769 / .614 | .557 / .345 | .838 / .704 |
| 35 empty sets, right | 35 | 35 | 5 | 35 |

Beside the real sets: one group .372 / 0; k-means with silhouette .703 / .536. Judge minus k-means with silhouette, plain accuracy: .039 (-.047 to .122), may be luck. By family: gauss .940, tails .931, dense .922, many .918, highdim .875, scene .870, boxes .838, warp .791, curves .698, **rings .592**.

*Yeast's plain accuracy (.321) is approximate:* the laptop copy lacks 5 rows, and the answer made again differs a little from Kaggle's (groups of 18, 19, 1,442 against 14, 22, 1,448). At most about .003 on the mean of nine. The AR here leaves out classes under 10 members; on all rows the mean is .598.

**Verdict: threshold not met, not adopted.** Left-out .837 (at least .80: yes), .205 above HDBSCAN (at least .10: yes), rings **.592, below .60: no.** It misses by .008; the threshold does not move.

**Predictions.** P1 held (.837). **P2 failed:** rings .592 (needed .62), curves .698 (needed .72). **P3 failed:** highdim .066 lower (-.124 to -.008); tails .013 lower. **P4 failed** (.745, below .78). P5 held, only just (.742, that is .027 lower). P6 held, only just: without the path measure rings and curves lose .031 (.008 to .057).

**Rings against their ceiling, as planned:** the best answer in the list averages only .750 on rings, so no judge gets above that with these answers.

**What improved, compared with EX11 on other draws:** many +.087 (.042 to .134); boxes +.082 (-.001 to .164). Rings +.013 and curves +.026 are within luck. **The families the measure was made for hardly moved.**

**Looked at after the result (`code/ex/after14.py`, not a prediction):** the path measure is not why highdim fell: small copies, three seeds, with it .820, without it .828 (difference -.007, -.020 to .005). The cause is not known.

**Errors by cause (`trace14.py`, written before the result), AR lost on the left-out sets:**
| Cause | EX11 sets | EX11 lost | EX14 sets | EX14 lost |
|---|---|---|---|---|
| One group instead of several | 71 | 48.8 | **89** | **62.0** |
| Several instead of one | 26 | 26.0 | 19 | 19.0 |
| Cut too fine | 208 | 66.5 | 160 | 53.1 |
| Cut too coarse | 132 | 41.4 | 85 | 20.9 |
| Right number, wrong shape | 10 | 2.4 | 11 | 2.8 |

- **"One group or several?" is the largest cause (81.0 of 157.8), so plan step 5 is on.** By far most of it is now one direction: the judge says "one group" too often (rings 28, boxes 21, highdim 16, curves 11).
- 32 sets: ring, ring_noisy, ring_outliers, target and atom are still cut into 11 to 29 pieces, while HDBSCAN solves all five.

## EX15: first ask "one group or several?", then judge
**Card:** [C35](component-research/C35-one-group-or-several.md). Component: number of groups + judge + gate, **round 3 of at most 3**. Plan written 2026-12-23 12:35, before its code existed.

**What changes against EX14:**
1. **Two questions.** A forest on measures of the whole set says "one" or "several". If several, a judge picks among the other answers; it is trained on sets with several groups only and never sees "one".
2. **One new measure for the first question:** the dip of the distances between all pairs of points.
3. **The cut-off is learned** from the training families only: each is left out in turn, and the cut-off with the best pay is taken. Pay: 1 for a one-group set called one, .8 for a set with several called several, 0 otherwise. *.8 is a fixed guess of what the judge earns on such sets, set now.*

**The comparison is on the same sets:** EX14's judge (one forest, with "one" among the answers) is trained and run beside it on the same fresh draws. Both with 200 trees instead of 400, to save time.

**Data, all new draws, seed 8901:** the ten families, 150 sets each, each left out in turn. **Two families nobody trains on,** 100 sets each: *frames* (outlines of polygons and stars, side by side or inside each other) and *solid* (3 features: bent tubes, plates, hollow balls). One look at the 32 sets and the nine real sets; 35 empty sets.

**Already seen:** EX14's table was used to find the cause and to choose the measures of the first question (30 of them, from `trace14c.py`). There, on EX14's draws, the order was good (AUC .97) and the cut-off bad. The ten families are therefore not blind; the two new ones are. *Solid* is of the same kind as some sets of the benchmark known to us (atom, chainlink); it is only tested on, never trained on.

**Predictions**
- **P1.** Left-out ten families: two steps minus EX14's judge between +.01 and +.03 mean AR, interval above 0.
- **P2.** "One" said wrongly falls by at least a third against EX14's judge on the same sets.
- **P3.** One-group sets split wrongly rise, but by no more than 20 of about 375.
- **P4.** Rings reach .60 (EX14: .592).
- **P5.** The two new families together: two steps at least as good as EX14's judge; both clearly lower than the ten families (mean AR under .75).
- **P6.** 32 sets and real sets: within .03 of EX14's judge, because this error is rare there.
- **P7.** The dip of distances is among the ten most used measures of the first question.

**Threshold for this step:** left-out ten families at least +.01 over EX14's judge on the same sets with the 95% interval above 0, **and** the two new families not lower, **and** at least 33 of 35 empty sets right, **and** no family more than .03 lower.
**Threshold for the component, unchanged:** left-out at least .80, at least .10 above HDBSCAN 1%, no family of the ten below .60.

**Pre-mortem.** *Looks good and is wrong:* the first question was designed on these ten families, so a gain there that is missing on the two new ones is fitting, not learning. *Fails for a dull reason:* the cut-off is learned from nine families and swings from one to the next; all .8 of the pay may be wrong for hard families. *Hidden cost:* a judge that never says "one" cannot repair a wrong "several".

**What each outcome means.** Both thresholds held: this replaces EX14's judge, and the component passes. Only the step held: keep it as the best version, park the component after three rounds with the reason. Not held: keep EX11's and EX14's figures, park the component. In every case the next work is real tables (plan steps 2 to 4).

**Build (2026-12-23 13:45).** `code/ex/ex15.py`, `worlds2.py` (the two new families), `recount15.py` (counting fixed before any result). Every kind of set runs without error (seed 7777). For speed the dip is taken on 4,000 evenly spaced quantiles of the distances between at most 900 points (.03 s against 1.2 s; on one round cloud .0003 against .0002). The first trial stood still for about 50 minutes with almost no processor time used, most likely because the laptop slept; started again. Not sent yet.

**Trial and timing (2026-12-23 13:50).** 49 stand-ins (seed 7777, 3 per family) from start to end without errors; the recount agrees on all. Its scores say nothing with so few training sets. Measuring takes about 3 s per set on Kaggle (EX14), so 1,776 sets need about 1.5 hours; 22 judges of 200 trees about 1.1 hours. **Expected 2.5 to 3.5 hours.**

**Sent 2026-12-23 13:50** as `levels-dev-ex15`, seed 8901, scale 1. Nothing was changed in the plan.

**Result (2026-12-23 16:27).** Complete at about 16:15 to 16:20, 8,686 s (145 minutes; expected 2.5 to 3.5 hours), 1,776 sets, no errors. `recount15.py`: the same choice on all 1,776. Development data, one seed (8901).

| | Two steps | EX14's judge, same sets | HDBSCAN 1% | Best answer with labels |
|---|---|---|---|---|
| Left-out families, 1,500 sets, mean AR | **.826** (.811 to .841) | **.852** (.837 to .865) | .615 | .951 |
| Two new families, 200 sets | .946 | .945 | .669 | .990 |
| 32 development sets, mean AR | .754 (.664 to .839), 11 solved | .740, 11 solved | .775 | .964 |
| 9 real sets, plain accuracy / AR | .727 / .535 | not computed / .608 | .557 / .345 | .838 / .704 |
| 35 empty sets, right | 35 | - | - | - |

Beside the real sets: one group .372 / 0; k-means with silhouette .703 / .536. Yeast's plain accuracy is approximate, as in EX14.

**Two steps minus EX14's judge, left-out families: -.025 (-.035 to -.016). It is worse.** Boxes -.140, curves -.082, highdim -.023; the other seven about equal.

**Verdict. Step threshold: not met** (left-out not higher; boxes .140 lower). **Component threshold:** as written, the two-step judge meets it (.826, .211 above HDBSCAN, lowest family rings .614). It is still not adopted, because the simpler judge beside it is better. That judge, EX14's, also meets all three on these draws (.852; .237 above; rings .615, 95% .552 to .677), but it missed on its own test by .008 (rings .592). The interval covers both, so **"rings above .60" is a matter of luck of the draw, and we do not call the component passed because of a second try.** By the plan (round 3 of 3): **component parked, EX14's judge is the base.** The plan did not foresee "component yes, step no"; this is the stricter reading, and the owner may change it.

**Predictions.** **P1 failed** (-.025, not +.01 to +.03). **P2 failed:** "one" said wrongly rose from 74 to 90 of 1,120. P3 held: one-group sets split wrongly 28 against 12 of 380, 16 more. P4 held, only just (rings .614), and the old judge has .615. P5 half: not lower on the new families (.946 against .945), but both far above .75, so frames and solid were much easier than expected. **P6 failed:** 32 sets +.014, real sets -.073 (-.200 to .010), breast cancer called one group. P7 held (dip of distances is number 9).

**Why (sums of AR on the left-out sets, after the result):**
| Sets | Number | Two steps minus old judge |
|---|---|---|
| truly one group | 380 | -16.0 |
| several, and only one of the two judges says "one" | 46 | -18.8 |
| several, both agree on that | 1,074 | -3.4 |

- **Nearly all the loss is the separate first question, in both directions.** It orders the sets well (AUC .972), but one cut-off does not fit a family it has not seen (boxes: 22 of 111 called one, 10 of 39 split). A wrong "one" cannot be repaired later.
- The judge that never sees "one" would get .840 on the sets with several groups if it were always asked, against .812 for the old judge. So "one" among the answers costs about .03 there; the gate costs more than it saves.

**Made-up data against the goal:** EX14's judge has .837 and .852 on two independent draws, together .845 (.835 to .855). That is **at the .85 mark within luck, not shown above it**.

## EX16: does practice on made-up tables carry over to a kind of table never seen?
**Card:** [C37](component-research/C37-practice-tables.md). Component: the judge's practice data. Plan drafted 2026-12-23 15:55, before EX15's result was seen; opened 16:28. The program was written before the plan (card, section 6).

**What changes:** only what the judge practises on. **Held:** the answers, the measures, the forest (EX14's judge, one forest, 200 trees), all settings. Three judges on the same sets:
- *shapes:* the ten shape families only (1,500 sets of EX15, read from its saved table);
- *both:* the same plus the other four kinds of table (600 sets);
- *same:* both kinds, but no more sets than *shapes* (90 per shape family and 600 tables).

**Data.** New: five kinds of made-up tables (`bent`, `overlap`, `long`, `skewed`, `steps`), 150 each, 4 to 40 features before extra columns, 1 to 12 groups, seed 8902; each kind left out in turn. Ranges were set without looking at any real or benchmark set. Every shape family is also left out in turn, with and without tables. One look at the 32 sets, the nine real sets, the 35 empty sets and EX15's two new shapes.

**Already seen:** EX15's shapes and their scores with *shapes* (.852). The tables of seed 8902 are fresh; seed 7777 was used to build the makers and for three looks (cards C33, C36).

**Predictions**
- **P1.** Unseen kinds of table, *both* minus *shapes*: between +.02 and +.08 mean AR, 95% interval above 0.
- **P2.** *same* keeps at least half of that gain: variety, not amount.
- **P3.** Left-out shapes: *both* within .01 of *shapes*.
- **P4.** `overlap` is the lowest kind of table for *shapes* and for *both*.
- **P5.** `long` gains least of the five, because none of the other four looks like it.
- **P6.** Nine real sets: mean AR rises by 0 to .05. 32 sets: within .02.

**Threshold (from "Plan after EX15", set 14:08):** over the five left-out kinds of table, *both* at least .02 above *shapes*, 95% interval above 0, **and** left-out shapes not more than .01 lower.

**Pre-mortem.** *Looks good and is wrong:* the five kinds share parts of one maker (cloud sizes, how far groups are apart, a quarter with one group), so "never seen" is only partly true and a gain may be our maker's habits. Only the nine real sets are an outside check, and nine sets show only large effects. *Fails for a dull reason:* 750 tables are few beside 1,500 shapes; reading EX15's output may fail (then the program stops in its first seconds). *Hidden cost:* the judge may split more on data without groups; the empty sets are watched.

**What each outcome means.** Passed: tables join the practice data for EX17 and later. Not passed: practice stays on shapes only, and the owner is told that the papers' gain did not repeat with our judge. In both cases EX17 (choosing) is next.

**Timing.** 5 s per table on the laptop, so about 40 minutes there; 32 judges at about 3 minutes (EX15: 55 minutes for 22 judges and the gates): **2 to 3 hours.**

**Sent 2026-12-23 16:28** as `levels-dev-ex16`, seed 8902, scale 1, reading the output of `levels-dev-ex15`. Nothing was changed in the plan.

**Result, fetched 2026-12-23 19:49** (complete after 194 min; 2,526 choices looked up again in the tables, 0 different, 0 errors). Mean AR:

| Left out | Sets | *shapes* | *both* | Difference (95%) | HDBSCAN | Best possible |
|---|---|---|---|---|---|---|
| bent | 150 | .742 | .828 | +.086 (+.049 to +.127) | .433 | .919 |
| overlap | 150 | .443 | .571 | +.128 (+.090 to +.170) | .197 | .793 |
| long | 150 | .603 | .564 | -.039 (-.088 to +.007) | .461 | .922 |
| skewed | 150 | .569 | .693 | +.124 (+.076 to +.173) | .361 | .862 |
| steps | 150 | .412 | .422 | +.009 (-.015 to +.031) | .253 | .866 |
| **all tables** | 750 | .554 | .615 | **+.061 (+.042 to +.080)** | .341 | .872 |
| **all shapes** | 1,500 | .853 | .840 | **-.012 (-.019 to -.005)** | .615 | .951 |
| 32 sets | 32 | .767 (12 solved) | .743 (11) | -.024 (-.066 to +.002) | .775 (14) | .964 |
| 9 real sets, AR | 9 | .597 | .610 | +.013 (-.013 to +.051) | .301 | .704 |
| empty | 35 | 1.000 | 1.000 | 0 | .143 | 1.000 |

**Verdict: NOT PASSED.** Tables gain well over .02, but left-out shapes lose .012 and only .01 was allowed. The threshold is not moved. As planned, practice stays on shapes only, and EX17 runs with `PRACTISE = False`.

| Prediction | |
|---|---|
| P1 tables +.02 to +.08 | **held** (+.061) |
| P2 *same* keeps at least half | **held** (+.062: variety, not amount) |
| P3 shapes within .01 | **failed** (-.012) |
| P4 `overlap` lowest for both | **failed** (`steps` is lowest, .412 and .422) |
| P5 `long` gains least | **held** (-.039) |
| P6 real sets AR 0 to +.05; 32 sets within .02 | first half held (+.013, interval touches 0), second **failed** (-.024) |

**Errors, by cause**
- **The loss on shapes is in two families:** `tails` -.073 (11 of 45 single groups now split, before 0) and `many` -.053. The other eight are between -.014 and +.015.
- **Practice on tables makes the judge split more easily.** Wrong "one group" on tables: 138 to 60 of 553. Single groups split: 44 to 57 of 197 tables, 10 to 24 of 380 shapes. Where groups overlap this helps; where one group has long tails it hurts.
- `long` and `steps`: 27 and 28 of 37 and 40 single groups are split. No practice set teaches these.

**What it says about the papers' claim:** practice on varied tables does carry over to unseen kinds of made-up table. It is not free, and on the nine real sets the gain is not shown.

**Also learned:** the same judge on the same practice sets had .740 on the 32 sets in EX15 and .767 here (.852 and .853 on the 1,500). Only rounding and order of the rows differ. So **.03 on the 32 sets is within the forest's luck**; differences of that size there mean nothing.

**Gap:** the answers for the nine real sets were not saved, so there is no plain accuracy for EX16. EX17 must save them.

## EX17: does the judge choose better when it also sees whether an answer comes back?
**Card:** [C36](component-research/C36-choosing-like-hbcl.md), 6b (measures), 6c (draft of this plan, 16:57), 6e (review). Component: the judge's measures. Plan opened 2026-12-23 20:05, after EX16's verdict.

**What changes:** seven more columns: `repeat`, `repeat least`, `rank repeat`, `fsil`, `rank fsil`, `best repeat`, `best fsil`. **Held:** sets, answers, forest (one, 200 trees), practice on the ten shape families only (EX16's verdict).

**Data.** No new sets: 1,500 shapes of EX15 (seed 8901) and 750 tables of EX16 (seed 8902), made again from their numbers. Each shape family is left out in turn; no kind of table is ever practised on. In the full run also the 32 sets, nine real sets (answers saved, for plain accuracy), 35 empty, 200 of two extra shapes.

**Two stages (the owner, 19:49: small first, both versions on the same sets, two notebooks at once)**
1. *Small test:* `levels-dev-ex17-a` (sets 0 to 29 of each of 15 kinds) and `levels-dev-ex17-b` (sets 30 to 59). 450 sets each, none shared. Each trains its own old and new judge on its own 270 or so shapes, so its scores are lower than usual; only the differences count.
2. *Full run,* scale 1.

**How the small test is read, fixed now:** both halves together (900 sets). Interval of new minus old wholly below 0: no full run, look for the cause. Anything else: full run. **It never counts as a pass.**

**Amended 20:26, before sending and before any result (the review agent's findings, card C36, 6e):**
- *The stop rule above was unsound and is replaced.* The agent added seven columns of pure noise: with small practice sets that alone gave -.018 (-.029 to -.007), so the rule could have stopped a good idea. The small test now has a **third judge, `blank`**: the same seven columns with their rows shuffled over the whole table, so they say nothing.
- **New rule:** both halves together, *new minus blank*. Interval wholly below 0: the measures mislead; no full run, look for the cause. Anything else: full run. *New minus old* is shown beside it. It still never counts as a pass.
- **Added 20:44, before sending (the agent's second pass):** one shuffle carries luck of its own (two empty draws differed by -.007, -.017 to +.002). If the rule says stop and the upper end is above -.01, it is repeated with another shuffle seed before it is believed.
- **Prediction for it:** new minus blank between 0 and +.07; blank minus old between -.03 and 0.
- `recount17.py` gives a verdict only for one finished run at scale 1 with 150 sets of each of the 15 kinds, and reads a small test only with both halves. The threshold of the full run is unchanged.

**Amendment 2, 21:13, both notebooks still running, no result seen; the owner's decision:** there is **no full run of this design**. The small test is read as planned (new minus blank, predictions of the small test), and what it says goes into a redesigned EX18 together with everything else learned (loop step 8b, card C38). P1 to P6 and the threshold belong to the full run and are therefore **not tested**; EX17 will be closed as "small test only, no pass or fail".

**Already seen:** all these sets with the old judge. For the new judge a trial of 60 sets on the laptop (sets 0 to 3 of each kind, 20:04): +.079 (-.003 to +.181) and +.022 (-.037 to +.101), two tiny judges; nothing was chosen from it. The same 60 sets with the third judge (20:31, after the amendment): new minus old +.033 (-.012 to +.087), new minus blank +.021 (-.013 to +.067); rings and curves lower (8 sets, -.048). Too few to mean anything; no prediction was changed.

**Predictions (full run)**
- **P1.** All 15 left-out kinds: new minus old between +.01 and +.04 mean AR, interval above 0.
- **P2.** Rings and curves gain most among the shapes, at least +.03 together.
- **P3.** Round kinds (gauss, many, dense, tails) within .01.
- **P4.** Tables gain at least as much as shapes.
- **P5.** At least 2 of the 5 ring sets among the 32 are solved, and the mean on the 32 sets rises.
- **P6.** `repeat` or `repeat least` is among the ten most used measures.
- **Small test:** the two halves together between -.01 and +.06.

**Threshold (from "Plan after EX15", step 3, set 14:08):** left-out AR at least +.02, 95% interval above 0, no kind more than .03 lower.

**Pre-mortem.** *Looks good and is wrong:* the sets were used in EX15 and EX16, though never to choose these measures; a pass must be shown once more on fresh sets. One forest seed: EX16 showed .03 of forest luck on the 32 sets, so P5 is weak evidence either way. *Fails for a dull reason:* very coarse answers repeat easily, so the judge may join too much; four rounds are few and noisy; "no kind more than .03 lower" can fail by luck with 150 sets per kind. *Hidden cost:* measuring takes about twice as long.

**What each outcome means.** Passed: the seven columns join the judge, then a second look on fresh sets. Not passed: they are left out; next are EX18 (new answers) and idea I59 (choose by expected agreement).

**Timing.** Laptop: 9 s per set and process, two at a time. Kaggle, 4 processes at about half that speed: small test **35 to 60 minutes** each; full run 4.5 to 6 h.

**Small test sent 2026-12-23 20:44** as `levels-dev-ex17-a` (block 0) and `levels-dev-ex17-b` (block 1), scale .2, reading the output of `levels-dev-ex15` and `levels-dev-ex16`. Expected 35 to 60 minutes each; the third judge adds a few minutes.

**Result, small test, fetched 2026-12-23 21:54** (both notebooks complete, 900 sets, 0 errors, 0 choices different in the recount, 0 of 207,020 remade answers changed; spectral 372, known). Mean AR on kinds never practised on:
| Sets | Old | Blank (shuffled) | New | New minus blank | New minus old |
|---|---|---|---|---|---|
| all 900 | .716 | .712 | .727 | **+.015 (+.004 to +.027)** | +.011 (+.001 to +.022) |
| 600 shapes | .819 | .811 | .822 | +.011 (-.003 to +.025) | +.003 (-.008 to +.015) |
| 300 tables | .508 | .513 | .536 | +.023 (+.004 to +.043) | +.028 (+.009 to +.050) |
| rings and curves, 120 | .551 | .549 | .526 | -.022 (-.068 to +.022) | -.025 (-.066 to +.015) |

Drawing whole kinds in place of sets: new minus old +.011 (-.000 to +.022). Solved: 444 to 460 of 900.

**Predictions of the small test: all three held.** New minus blank 0 to +.07: +.015. Blank minus old -.03 to 0: -.004. New minus old -.01 to +.06: +.011. P1 to P6 belong to the full run, which was dropped: not tested. As a sign only: P2 (rings and curves gain most) points the wrong way; P4 (tables gain at least as much as shapes) points the right way.

**Where the gain comes from (`look66.py`):** on tables, fewer wrong "one group" (27% to 24% of sets; loss .204 to .175). "Too many groups" does not move (loss .128 to .130 on tables, .071 to .069 on shapes). Half of the shape picks changed, most to an answer just as good.

**Verdict: small test only, no pass or fail.** By its rule the measures do not mislead. By the owner's decision they are carried into the redesigned EX18 as one part among several; the gain is about half of the +.02 once asked of a full run. EX17 is closed.

## EX18: the parts that helped, put together; which of them does the judge need?
**Card:** [C38](component-research/C38-one-new-plan.md), section 1 (what we learned), section 6 (parts and plan). Component: the judge, its measures and its practice sets. Plan opened 2026-12-23 22:45. The owner saw the plan at 22:21 and gave the go-ahead at 22:32 ("everything is your chooice").

### What we learned and what it changes
| We learned | From | Change in EX18 |
|---|---|---|
| The judge's choice is the biggest loss, and about 60% of it is the number of groups | look60, look61 | step C: the smallest number of round groups that could have made the data, as three columns |
| Practice on tables helps tables (+.061) and costs shapes (-.012) | EX16 | step D, together with EX17's columns; look67: tables +.110, shapes -.004 |
| Whether an answer comes back says something real, +.015 | EX17 | step B |
| Single long-tailed groups get split, .96 to .89 | look67 | step E: practice kinds `lone`, `thin`, `swarm`; test kind `drops` made in other ways |
| Learned guesses of the number do not carry over to new kinds | look63, look64 | C is computed from the data, not learned |
| No simple rule, no correction for noise, no agreement of answers beats the top score | look58, look62, look59 | none of them is in the plan |
| Asking "one group?" first makes it worse | EX15 | no gate |

### Plan of the small test
*Sets:* the 900 of EX17's small test (seeds 8901 and 8902, 60 of each of 15 kinds, measures saved) and 240 new ones (seed 8903: 60 `drops` for testing only, 60 each of `lone`, `thin`, `swarm` for practice only).
*Judges, all on the same sets, 100 trees, one seed, all rows, each set of weight one:* **A** 83 measures, practice on shapes; **B** A + EX17's seven columns; **C** B + step C; **Cs** C with each set given another set's number (control); **BD** B + practice on tables; **D** C + practice on tables; **E** D + the new practice kinds. BD is added to the plan of 22:21, so that step C can be dropped without losing the test of practice on tables.
*Left out:* tables one kind at a time, shapes in fixed pairs (gauss dense, many boxes, highdim curves, tails scene, rings warp). A judge never practises on the look-alikes of the kind it is tested on.
*Notebooks:* two that measure (`ex18m.py`), then two that judge (`ex18.py`). Timed on the laptop: 1.5 s for a known set, 13 s for a new one (76 sets), one tree on 207,000 rows 2.8 s. Expected 20 to 45 min for measuring, 40 to 80 min for judging.

*Predictions of the small test:*

| | Prediction |
|---|---|
| J1 | D minus A on tables +.07 to +.14 |
| J2 | C minus Cs above 0 on all sets with its interval; most on `many`, `gauss`, tables; nothing on rings and curves |
| J3 | D worse than A on `drops`; E brings back at least half of that |
| J4 | E minus A on shapes between -.01 and +.02 |
| J5 | "too many groups" costs less with C than with B |

*What goes on to the long run on fresh sets* (coded in `recount18.py` before the run): B and practice on tables unless their interval against A lies wholly below 0; C if J2 holds; E if better than D on `drops` and not more than .01 below D elsewhere. The small test never counts as a pass.
*Threshold of the long run, fixed now, against A:* tables at least +.04; shapes not below -.01; `drops` not below -.01; all sets together with their interval above 0.
*Pre-mortem:* the 900 sets were used three times, so gains look too good; six comparisons with one forest seed, luck of about .01; step C may teach trust in round groups on curves; 180 new practice sets may be too few to show E; practice kinds and test kind come from the same hand.
*Checks before sending:* both programs tried end to end on 76 real sets; the reader accepts a complete file and refuses a wrong pick, a missing set, a judge that saw a look-alike, an unfinished run and a small-scale run (`test18.py`).

**Measuring done, 23:04 and 23:14:** 1,140 sets (900 known, 240 new), no errors. **Judging sent 23:15** as `levels-dev-ex18-j0` and `-j1`.
*Seen while checking the files, before any judge was read:* step C alone finds the exact number on 53% of `gauss`, 33% of `many` (78% within a quarter), 58% of `overlap`; it finds too many on `tails` (48%), `rings` (63%), `drops` (57%) and `lone` (83%). It knows round groups only, as the pre-mortem says. The predictions stay as written.

### EX18, result of the small test (judging fetched 23:44 and 23:49; `results/ex18/recount.txt`)
Valid: 960 test sets, every pick looked up again, practice sets as planned. Mean AR, seven judges on the same sets:
| | A today | B + comes back | C + number rule | Cs shuffled | BD B + tables | D C + tables | E D + new kinds | best possible |
|---|---|---|---|---|---|---|---|---|
| Shapes, 600 | .829 | .829 | .835 | .829 | .831 | .826 | .816 | .951 |
| Tables, 300 | .536 | .565 | .583 | .561 | .637 | **.675** | .658 | .878 |
| Drops, 60 | .984 | .982 | .985 | .984 | .933 | .932 | .983 | .993 |
| All, 960 | .747 | .756 | .765 | .755 | .777 | **.785** | .777 | .931 |

Against A: D on tables **+.139 (+.109 to +.170)**, shapes -.003 (-.017 to +.011), drops -.052 (-.115 to -.003), all +.038 (+.025 to +.053). E on tables +.121, shapes -.013 (-.028 to +.001), drops -.001.
**Predictions:** J1 held (+.139). J2 held (+.010, +.002 to +.019). J3 held (-.052, E gets it back). **J4 failed** (E on shapes -.013). **J5 failed** ("too many groups" costs .087 with C, .084 with B).
**By the rule set before:** B, practice on tables and C go on; **E does not** (elsewhere -.013 against D). Small test, never a pass.

**Full review, errors by cause** (loss against the best answer in the list):
| | too many groups | too few | right number, wrong cut |
|---|---|---|---|
| Shapes: A, D | .060, .073 | .059, .050 | .003, .002 |
| Tables: A, D | .137, .140 | **.199, .056** | .006, .007 |

1. The whole gain on tables is fewer answers with **too few** groups. "Too many" has not moved in any judge.
2. With the right number of groups the cut is almost always right. **The number is the whole problem** (over 95% of the loss).
3. The harm sits in single groups with long tails: `tails` with one group, wrongly split 0 of 14 (A), 4 (D), 6 (E); `drops` with one group 0, 3, 0 of 27. Sets with several groups lose nothing there.
4. In 5 of D's 6 large losses on `tails`, step C had found too many groups as well (4 single groups counted as 2 to 8): it can only explain round groups, so it calls long tails extra groups. (E66)
5. E could not help `tails` in this test: `lone` is its look-alike and was left out, as the rule demands. On `drops`, where `lone` was allowed, E repaired all of it. 14 and 27 sets: small numbers.

**What this changes:** D as it stands would miss the long run's floor for `drops` (-.01), so it is **not** sent as it is. First the cause: step C must let a long-tailed group explain itself (idea I66, `look69.py`, card C38, section 8). Then one new plan.

**Verdict: small test only, no pass or fail.** Practice on tables and step C are carried on, the new practice kinds only as an option, and no judge goes to a long run before the harm to single long-tailed groups is repaired (EX19). EX18 is closed.

## EX19: does a number of groups that knows long tails repair what practice on tables broke?
**Card:** [C38](component-research/C38-one-new-plan.md), sections 8 and 9. Component: the judge's measures (number of groups). Plan written 2026-12-23 23:56; the owner leaves these choices to the session (2026-12-23 22:32).

### What we learned and what it changes
| We learned | From | Change in EX19 |
|---|---|---|
| Practice on tables + step C lifts unseen tables by .139 | EX18 | stays: judge D is the starting point |
| The harm sits in single long-tailed groups; step C calls their tails extra groups | EX18, E66 | a second number whose comparison groups keep their own radii |
| Own radii cut that mistake from 15 to 6 of 16 and find real groups as often, but call lopsided groups too few | look69 | both numbers are given, neither replaces the other |
| New practice kinds repair `drops`, cost .013 elsewhere | EX18 | tried once more, now beside a measure that can tell tails from groups (E2) |
| Right number means right cut (over 95% of the loss is the number) | EX18 | no work on better cuts now |
| Another border or stability measure adds nothing | look68, EX17 | none added |

### Plan of the small test
EX18's 1,140 sets and left-out rules. Judges: **D** as in EX18, **D2** = D + own-radii number (three columns), **D2s** = the same with another set's number, **E2** = D2 + practice on `lone`, `thin`, `swarm`. A and C are taken from EX18. One notebook, `ex19.py`; timed on 57 sets: 30 s of measuring on two processors; EX18 needed about 60 s per judge. Expected 55 to 80 min.

*Predictions:*
- **K1.** D2 splits at most half as many single long-tailed groups (`tails`, `drops`) as D (7 of 41 in EX18).
- **K2.** D2 minus D2s above 0 on all 960 sets, with its interval.
- **K3.** D2 minus A on tables at least +.10.
- **K4.** E2 minus A on `drops` at least -.01.

*Which judge goes to the long run* (coded in `recount19.py` before the run): D2 or E2, whichever keeps **all four floors** of EX18's long run against A (tables at least +.04; shapes and `drops` not below -.01; all with its interval above 0); if both, the higher mean on all sets. If neither, **C**, which kept all four in EX18 (+.046, +.006, +.001). Small test, never a pass.
*Pre-mortem:* the same 900 sets for the fifth time, so the choice among judges is flattered, and the fix was made after seeing these errors: only the long run on fresh sets counts. 41 single long-tailed groups are few. The forest may ignore three more columns.
*Checks before sending:* tried end to end on 57 sets; the reader takes a complete file and refuses a wrong pick, a missing set, a wrong practice kind, errors and a small scale.

### EX19, result (fetched 01:01, 2026-12-24; 59 min on Kaggle; `results/ex19/recount.txt`)
Valid: 960 test sets, every pick looked up again; D picks the same answers as in EX18 on all sets. Mean AR:
| | A | C | D | D2 = D + own radii | D2s, shuffled | E2 | best possible |
|---|---|---|---|---|---|---|---|
| Shapes, 600 | .829 | .835 | .826 | .812 | .817 | .818 | .951 |
| Tables, 300 | .536 | .583 | **.675** | .644 | .672 | .641 | .878 |
| Drops, 60 | .984 | .985 | .932 | .937 | .938 | .986 | .993 |
| All, 960 | .747 | .765 | **.785** | .768 | .779 | .773 | .931 |

D2 minus D on all -.018 (-.027 to -.009); D2 minus D2s -.012 (-.020 to -.004). Single long-tailed groups split, of 41: A 0, D 7, D2 8, D2s 8, E2 5.
**Predictions:** **K1 failed** (8 against 7). **K2 failed**, with the opposite sign. K3 held (+.108). K4 held (+.002).
**By the rule set before:** neither D2 nor E2 keeps all four floors, so the fallback **C** is named.

**Full review.**
1. The new number does harm, not nothing: the shuffled copy is better than the real one.
2. Cause: it says "one group" where there are several: on 43% of `skewed` sets with several groups, 93% of `rings`, 22% of `curves` (round number: 0%, 30%, 0%). Own radii can explain a lopsided or ring-shaped pair as one group. The judge follows: on `skewed` the loss by "too few" doubles (.095 to .193), 14 large losses against 1 gain. (E67)
3. look69 had warned: lopsided groups called too few, seen on 8 sets and written down, then passed on "both numbers are given". Eight sets were too few to stop it.
4. The long-tail harm of D is not repaired by a number. Practice kinds repair `drops` (E, E2), at a price elsewhere.

**What EX19 teaches, for the talk about EX20** (no plan yet, nothing decided):
| We learned | What it could change |
|---|---|
| A number that can explain almost anything as one group misleads the judge | a new measure must be tried on lopsided groups and rings before it goes in |
| A warning seen on 8 sets was real | a warning in a look gets its own check on about 40 sets of that kind before Kaggle |
| A measure can be worse than its shuffled copy | keep a shuffled control for every new block |
| The long-tail harm comes from practice on tables, not from a missing number | repair it by practice (E did on `drops`) or by a part that knows "one group"; the entropy ladder said one on 80 of 81 |
| "Too many groups" still has not moved | first candidate that rarely makes this mistake: the ladder (8 of 219) |

**Verdict: failed.** The own-radii number is dropped (idea I66). C is the fallback for a long run; D stays the best on average but harms single long-tailed groups. EX19 is closed. **EX20 is on hold at the owner's word (about 01:05).**

## EX20: judge D with category columns left out
**Card:** [C42](component-research/C42-category-columns.md), sections 6 and 7. Component: the scaling of the columns, before every method and measure. Plan written 2026-12-24 03:23. The owner lifted the hold for this line at about 01:56 and lets the loop go on.

### What we learned and what it changes
| We learned | From | Change in EX20 |
|---|---|---|
| 20% of D's loss is `steps`, and its cause is category columns, not rounding | trace18, look78 | repair of the scaling |
| Left out they cost least: `steps` .400 to .832 | look79 | W2 is fixed; tables without 0/1 columns stay as they are |
| The own-radii number harmed the judge | EX19 | not used |
| The guide gives the judge nothing | look77 | not used |
| Magnets fail on one-group sets; only two column measures passed | review F2, F8 | no new measures |
| One forest is not enough; the old rule let hair-thin gains pass; the base must be the best judge | review F1, F6, F7 | three forests, compared with **D itself**, with an interval |
| Practice on `cat-` tables is pointless once the columns are left out | look79 | dropped |

### Plan of the small test
*Judges:* **D** as in EX18 (practice on shapes and tables, 93 measures); **DW** = D with W2, in practice and test. *Sets:* EX18's 960 and look79's 60 `cat-` sets; left-out rules of EX18, a `cat-` kind is tested with its table kind and is never in the practice. Three forests, mean per set. Programs `ex20bm.py` (180 measurings, about 35 to 45 min), then `ex20b.py` halves 0 and 1 (33 forests each, about 35 to 50 min). A trial at scale .05 first.

*Predictions:*
- **P1.** DW minus D on all 1,020 sets at least +.03.
- **P2.** On `steps` at least +.30.
- **P3.** Shapes, the other four table kinds and `drops`: each within .01 of D.
- **P4.** One-group sets: DW not worse than D.

*Goes to the long run if* DW beats D on all sets with its interval above 0 and shapes, `drops` and one-group sets are not below -.01 (coded in `recount20b.py` before the run). Small test, never a pass.
*Pre-mortem:* most of P1 is known from look79, so EX20 mainly asks whether anything else breaks; `steps` with W2 also changes the practice of all other kinds; the share of `steps` and `cat-` sets here (12%) is our choice, so the size of P1 says nothing about real data; the 960 sets are used for the sixth time.

### EX20, result (read 04:54, 2026-12-24; `results/ex20/recount.txt`)
Valid: 1,020 sets, three forests each; D picks the same answers as in EX18 on all 960. Mean AR:
| | Sets | D | **DW** | DW minus D | Best possible (new scaling) |
|---|---|---|---|---|---|
| All | 1,020 | .763 | **.803** | +.039 (+.028 to +.052) | .931 |
| EX18's sets | 960 | .784 | **.809** | +.025 (+.015 to +.036) | .934 |
| Shapes | 600 | .825 | .826 | +.001 (-.006 to +.006) | .951 |
| Tables without `steps` | 240 | .740 | .730 | -.010 (-.023 to +.002) | .880 |
| `steps` | 60 | .400 | **.832** | +.432 (+.336 to +.532) | .920 |
| `cat-` tables | 60 | .434 | .699 | +.265 (+.160 to +.371) | .890 |
| `drops` | 60 | .933 | .941 | +.008 (-.010 to +.029) | .993 |
| One-group sets | 283 | .828 | .900 | +.072 (+.038 to +.106) | 1 |

Loss by "too many": D .110, DW **.076**; "too few" .048, .047. Forests differ by up to .011 (D) and .002 (DW).
**Predictions:** P1, P2, P4 held. **P3 failed**, just: the other tables fell by .010 (limit .01; interval holds 0).
**By the rule set before: DW goes to the long run.** Small test, never a pass.

**Full review.**
1. "Too many groups" has moved for the first time, and without a new measure: the false gaps are gone from the data.
2. What is left of DW's loss on the 960: `curves` 15%, `rings` 14%, `long` 12%, `skewed` 9%, `warp` and `overlap` 8% each; `steps` now 4%.
3. Single long-tailed groups are still worse than with judge A (`drops` .941 against .984): the price of practice on tables (EX18) is not repaired.
4. The small fall on the other tables may come from the changed `steps` sets in the practice, or be luck: not known.

**Verdict: small test only, no pass or fail.** DW replaces D as the working judge and goes to EX21. EX20 is closed.

## EX21: the long run, all three collections
**Card:** [C42](component-research/C42-category-columns.md), section 6; [C38](component-research/C38-one-new-plan.md) for judge D. Component: the whole system. Plan written 2026-12-24 04:55. Development, not a locked test: the 29 held-out sets are not touched.

### What we learned and what it changes
| We learned | From | Change in EX21 |
|---|---|---|
| Leaving category columns out repairs `steps` and harms no shape | EX20 | DW is the judge |
| More forests are needed; the opponent must be D itself | review F1, F6, F7 | three forests for D and DW; DW against D decides |
| Practice on tables harms single long-tailed groups; two repairs failed or cost elsewhere (EX18's E, EX19) | EX18 to EX20 | **not repaired here**, on purpose: D and DW were never measured on the 32 and the nine real sets, and that measurement decides what to repair next |
| The 960 sets are used up (six times) | EX15 to EX20 | 960 **fresh** sets, seed 8911 |

### Plan
*Judges:* **A** (EX14's, 83 measures, practice on shapes), **D**, **DW**. *Practice:* 150 sets of each of 15 kinds (EX20: 60), at most 120 answers of each set. *Test:* 60 fresh sets of each kind and of `drops`, each kind unseen; then once the 32 development, nine real and 35 empty sets, by judges that practised on all kinds. Programs `ex21m.py` (five parts, about 60 min), `ex21.py` (four quarters, about 105 min), `recount21.py`; all tried at scale .05.
*Thresholds, coded before the run:* (1) **DW against D** on fresh sets: all above 0 with its interval; shapes, `drops`, one-group sets not below -.01. (2) **DW against A**, fixed in EX18's log: tables at least +.04, shapes and `drops` not below -.01, all above 0 with its interval. The 32 and the real sets are reported, never part of a verdict.

*Predictions:*
- **U1.** DW minus D on all fresh sets between +.015 and +.040; threshold (1) is passed.
- **U2.** Threshold (2) **fails on `drops`** (EX20: .941 against A's .984) and holds on the rest.
- **U3.** Mean AR of DW on fresh sets between .79 and .83: below the goal of .85.
- **U4.** 32 development sets: DW between .74 and .80, below EX5's pool (.801).
- **U5.** Nine real sets, plain accuracy: DW between .74 and .80 (AR between .58 and .66), above k-means with silhouette (.703, AR .536), below the goal of .85.

*Pre-mortem:* the fresh sets come from the same makers, so they test luck, not our imagination; `steps` is one of 15 kinds by our choice and carries most of DW's gain; nine real sets are few and some have rare two-valued columns that are not categories (digits); the practice is cut to 120 answers a set, unlike EX20, so D here is not exactly D there; the 32 sets have been used about ten times.

### EX21, result (read 07:14, 2026-12-24; `results/ex21/recount.txt`)
Valid: 960 fresh sets, 32 development, 9 real, 35 empty; no errors. A one forest, D and DW three.
| Collection | A | D | **DW** | Goal | Best possible with today's answers |
|---|---|---|---|---|---|
| **Fresh made-up sets**, every kind unseen, mean AR (960) | .745 | .771 | **.802** | .85 | .923 |
| shapes (600) | .833 | .828 | .829 | | .944 |
| tables (300) | .520 | .627 | **.721** | | .865 |
| `drops` (60) | .988 | .919 | .926 | | .994 |
| one-group sets (258) | .884 | .864 | .903 | | 1 |
| **32 development sets**, mean AR | .775 | .777 | **.776** (9 to 12 solved) | .85 | .964 |
| **Nine real sets**, mean plain accuracy (mean AR) | .731 (.588) | .729 (.568) | **.733 (.592)** | .85 plain accuracy | .839 |

Real sets beside it: one group .372 (AR 0), k-means with silhouette .703 (.536). Empty sets with false groups: 0 of 35 for all three.
**Threshold (1), DW against D: PASS** (+.031, +.022 to +.042; no floor broken). **Threshold (2), DW against A, fixed in EX18's log: FAIL** on `drops` (-.062, -.123 to -.012); tables +.201, all +.057 (+.042 to +.072).
**Predictions:** U1, U2, U3, U4 held. **U5 failed**: real sets .733, predicted .74 to .80 (AR .592 inside its range).

**Full review.**
1. **The goal is not reached on any collection.** Best ever stays elsewhere for two of them: 32 sets .801 (EX5's pool), real sets .769 plain accuracy with AR .614 (EX11's judge). DW is the best on made-up tables only.
2. **What practice on tables and the column repair gave does not reach the 32 or the real sets.** The 32 have no category columns. Of the real sets three have two-valued columns: ecoli .688 to .774, yeast .316 to .318, digits .778 to .772 (D to DW).
3. **32 sets:** six sets hold 58% of the loss: `engytime` (says one group), `mk4`, `mk2`, `atom`, `ring`, `ring_noisy`. On most of them rings and thin shapes are cut into 10 to 50 pieces. "Too many" .119, "too few" .065.
4. **Real sets:** the loss to the best listed answer sits in iris (.29, picks 4 groups), cancer (.21, the three forests pick 36, 3 and 5 groups), yeast (.18). Even the perfect pick gives .839, so better answers are needed too.
5. **The forests disagree wildly on some sets** (`ring` 31, 33, 10; cancer 36, 3, 5). Each forest picks alone; their scores were never averaged before picking.
6. Fresh sets: `curves` and `long` 13% each, `rings` 11%, `overlap` and `warp` 9% of what is left. 66% of the sets reach .85.

**Added 2026-12-24 09:33 after the outside review:** without `steps` DW minus D is +.003 (-.002 to +.007), and on one-group sets -.004 (-.015 to +.007) instead of +.039 [reviewer's figures]. The gain on real sets is not shown.

**Verdict: passed against D, failed against A's floor for single long-tailed groups; the goal is missed on all three.** DW stays the working judge for tables. EX21 is closed.

## EX22: magnets against thin shapes in pieces, and forests that vote together
**Card:** [C39](component-research/C39-which-columns-matter.md), sections 10, 13, 19 and 20. Component: the judge (measures, and how forests are joined). Plan written 2026-12-24 07:17; the owner wants the loop to go on after EX20 without asking.

### What we learned and what it changes
| We learned | From | Change in EX22 |
|---|---|---|
| Rings and thin shapes in 5 to 50 pieces are the largest common fault of fresh and 32 sets | EX21 | the one measure that sees them, magnets, goes into the judge |
| Magnets alone fail on one-group sets (21 of 43) | review F2 | one-group sets are a floor of the rule; no claim before it holds |
| Forests with other seeds pick 31, 33 or 10 groups on the same set | EX21, E69 | three forests vote together before the pick; compared with single forests |
| Beating a shuffled copy is not enough | review F7 | DWM must beat DW itself **and** its shuffled copy |
| Closure, heat, the guide, own radii gave nothing or harm | look71, look74, look77, EX19 | not used |
| Practice on our tables does not reach real tables | EX21, E70 | not answered here: it needs other real tables, the owner's decision |
| Single long-tailed groups are worse than with A | EX18 to EX21 | not repaired here; `drops` stays a floor. Next after this |

### Plan of the small test
*Judges, 60 practice sets of each of 15 kinds, three forests:* **DW**; **DWM** = DW + `match`, `life`, `bond`; **DWMs** = the same columns dealt to other answers of the same set. Each picks by the mean score of its forests ("vote"); single forests' picks are kept for comparison. *Test:* EX21's 960 fresh sets (second use), kinds left out as before. The 32 and the real sets are not looked at. Programs `ex22m.py` (three parts, about 30 to 50 min), `ex22.py` (two halves, about 30 to 45 min), `recount22.py`. A trial at scale .05 first.

*Predictions:*
- **V1.** Voting together is +.003 to +.015 above the mean single forest (DW, all sets).
- **V2.** DWM minus DW on `rings` and `curves` at least +.05.
- **V3.** One-group sets: DWM not below -.01.
- **V4.** All sets: +.005 to +.020.
- **V5.** Tables within .01.

*Magnets go on if* DWM beats DW and its shuffled copy on all sets, both with intervals above 0, and shapes, tables, `drops` and one-group sets are not below -.01. *Voting is adopted if* its gain has an interval above 0. Coded in `recount22.py` before the run. Small test, never a pass.
*Pre-mortem:* `life` came from the same 9 ring and curve sets three times; `match` may only repeat agreement with single link and HDBSCAN; 100 steps of the magnet are noisy; three columns among 96 may be ignored; practice is 60 sets of a kind, EX21 had 150, so DW here is weaker than there.

**Amendment 2026-12-24 08:14, before any result:** the first measuring run failed in two of three parts; no judge ran and no score was seen. Cause: a worker kept the seed of the fresh sets for the practice kinds `lone`, `thin`, `swarm`, which DW does not use. All 26 errors are of these three kinds; the kinds in use take their seed anew for each set. Repaired (`ex22m.py` sets the seed for every job and leaves the unused kinds out) and sent again. The small trial had not shown it. Plan, predictions and rule are unchanged.

### EX22, result (read 09:27, 2026-12-24; `results/ex22/recount.txt`)
Valid: 960 sets, second measuring run without errors, no answer changed when made again. Mean AR, forests voting together:
| | Sets | DW | DWM, magnets as columns | DWMs, shuffled | DWM minus DW |
|---|---|---|---|---|---|
| All | 960 | .796 | .794 | .792 | -.002 (-.011 to +.006) |
| Shapes | 600 | .826 | .830 | .823 | +.004 (-.006 to +.014) |
| `rings`, `curves` | 120 | .580 | .605 | .584 | +.024 (-.004 to +.055) |
| Tables | 300 | .712 | .703 | .705 | -.009 (-.022 to +.004) |
| `drops` | 60 | .918 | .888 | .905 | **-.030** (-.098 to +.036) |
| One-group sets | 258 | .884 | .888 | .880 | +.004 (-.019 to +.027) |

Voting together against the mean single forest: +.002 (.000 to +.005). Loss by "too many" .081 and .078, "too few" .040 and .046.
**Predictions:** V3 and V5 held. **V1, V2, V4 failed.** By the rule: **magnets stay out; voting is not shown to help.**

**Full review.** (1) On thin shapes the direction is right and half the size expected; the interval holds 0. (2) What is won there is lost on `boxes` (.93 to .88), `drops` and `long`: as columns the magnets reach every kind of data, also where they know nothing. (3) The fear about one-group sets did not come true inside the judge. (4) `life` followed AR at +.92 on nine sets of rings and curves in look72 and gives .024 here: a strong correlation on few sets promised far too much, as with own radii (look69, EX19) and the guide (look76, look77). (5) Three votes do not cure the unsteady picks; the wild cases are few.

**Verdict: failed.** EX22 is closed. The same signal in the suggestion form is EX23 (card [C43](component-research/C43-suggest-not-force.md), the owner's idea); its plan waits for the outside review now running.

## EX23: suggest or force? The same signals after an unchanged judge, or inside it
**Card:** [C43](component-research/C43-suggest-not-force.md), section 7. Component: how a signal is joined with the judge. The owner's idea, from HBCL (about 09:07). Plan written 2026-12-24 09:33, after EX22's review and the [outside review](review-2026-12-24-ex23.md).

### What we learned and what it changes
| We learned | From | Change in EX23 |
|---|---|---|
| Magnets as columns help a little on thin shapes and disturb elsewhere | EX22 | the judge never sees the signals; they may only raise afterwards |
| The guide as columns pulled the judge into its own mistake | look77 | same |
| The first suggestion formula pushed the wrong way (AUC .177) | review R1 | lift against chance, learned on practice kinds |
| Strengths up to .32 were chosen in the trial | trial, R6 | push at most .10, gain above its standard error |
| Correlations on few sets promised too much three times | EX19, look77, EX22 | no claim from the check of 853 sets; the test decides |
| Form alone moves little; new information more | HBCL | expectation kept small |
| Floors on 60 sets fail by luck | review R8 | harm rule with intervals |

### Plan
*Arms, all with the same practice rows (60 sets of each of 15 kinds) and three forests:* **DW**; suggestions **SM** (magnets), **SL** (ladder), **SA** (the best choice among both); columns **CM**, **CL**, **CA** with the same signals; control **SAz**: SA fed with the signals of other sets, five draws. *Test:* EX21's 960 fresh sets (third use), kinds left out. Programs `ex23m.py` (three parts, about 25 to 40 min; the ladder's answers), `ex23.py` (two halves, about 45 to 70 min), `recount23.py`. The 32 and the real sets are not looked at. The owner's SVD idea is **not** in this test (R10).

*Predictions:*
- **X1.** SA minus DW between +.002 and +.015 on all sets.
- **X2.** SA minus CA above 0: suggesting is not worse than forcing.
- **X3.** Magnets suggested: `rings` and `curves` at least +.02 above DW.
- **X4.** Neither one-group nor several-group sets below -.005.
- **X5.** Fewer than 15% of the choices are turned.

*The guided judge goes on if* SA beats DW and SAz on all sets, both with intervals above 0, no part (shapes, tables, `drops`, one-group, several-group sets) has its interval wholly below 0, and one-group and several-group sets are not below -.01. *Suggest or force* is answered only if the interval of SA minus CA excludes 0. Coded in `recount23.py`.
*Power (reviewer's estimate on EX22's differences):* a true gain of +.005 is found 43% of the time, +.010 84%. "Not shown" will not mean "no effect".
*Pre-mortem:* a push of .10 may be too small or still too large, the judge's leads were never measured before; the lift learned on 14 kinds may not fit the 15th; the ladder often says "one" wrongly; magnets lean to the good answer on only about half of the lost rings and curves; three uses of the same 960 sets; many small choices in the practice.

**Note 2026-12-24 09:35:** measuring (the ladder's answers, no scores) and a small trial went out at 09:34; the owner wants to discuss first. The judging is on hold. If the plan changes in that talk, the change is dated here before any judge runs.

### EX23, plan changed with the owner (2026-12-24 09:46), before any judge ran. This version counts
The owner asked for a better way for each part (09:37), saw the proposals and agreed (*"yes go on ex23 on kaggle document everything and pre registration"*). Seen so far: two trials at scale .05, used for the mechanics only. Card C43, sections 8 and 9.

**What changes**
| Part | Before | Now | Why |
|---|---|---|---|
| Limit of a push | .10 for every answer | **share x doubt**: doubt = how much the judge's trees disagree about this answer against the first choice; share .25, .5 or 1, chosen on practice kinds | never force: where the trees agree no hint can turn the choice; disagreement was the better sign under a shift (2603.09947) |
| Number of groups | ladder, magnets | **votes:** eigengap, HDBSCAN (one group allowed), BIC, ladder; each alone, and their mean | new information; HBCL's class votes; 2612.30845. Our X90 speaks against the eigengap, so its lift must be learned |
| Lift of "one group" | isotonic curve | a curve with two numbers, silent if it points the wrong way | one case per set only |

*Arms:* **DW**; suggestions **SM** (magnets), **SL** (ladder), **SV** (votes), **SA** (the best choice among all); columns **CM**, **CV**, **CA** with the same signals; control **SAz** (SA fed with other sets' signals, five draws). Sets, practice, forests as before. Programs `ex23m.py` (sent 09:34), `ex23v.py` (new, three parts, about 15 to 30 min), `ex23.py` (two halves, about 60 to 90 min), `recount23.py`; a trial of `ex23.py` at scale .05 first.

*Predictions (X1 to X5 unchanged, X6 new):*
- **X1.** SA minus DW between +.002 and +.015 on all sets.
- **X2.** SA minus CA above 0.
- **X3.** Magnets suggested: `rings` and `curves` at least +.02 above DW.
- **X4.** Neither one-group nor several-group sets below -.005.
- **X5.** Fewer than 15% of the choices are turned.
- **X6.** Votes suggested are at least as good as magnets and as the ladder.

*Rule, unchanged:* the guided judge goes on if SA beats DW and SAz on all sets, both with intervals above 0, no part (shapes, tables, `drops`, one-group, several-group sets) has its interval wholly below 0, and one-group and several-group sets are not below -.01. "Suggest or force" is answered only if the interval of SA minus CA excludes 0.
*Pre-mortem, added:* the spread of single trees may be large everywhere, then the limit hardly limits; more choices in the practice (up to 13 hints x 5 strengths x 3 shares) invite luck, held back only by the standard-error rule; the four votes are not independent; HDBSCAN and the ladder already speak through answers in the list; the 960 sets are used for the third time. *Power:* a true +.005 is found about 43% of the time, +.010 about 84% (reviewer's estimate for the simpler design).

### EX23, result (read 10:52, 2026-12-24; `results/ex23/recount.txt`, `check23.txt`)
Valid: 960 sets, no errors. Mean AR:
| | Sets | DW | Magnets suggested | **Ladder suggested** | Votes suggested | **SA, best choice among all** | SA with other sets' signals | Same signals as columns (CA) |
|---|---|---|---|---|---|---|---|---|
| All | 960 | .788 | .789 | **.806** | .794 | .794 | .781 | .791 |
| Shapes | 600 | .818 | .822 | .835 | .826 | .822 | .811 | .814 |
| `rings`, `curves` | 120 | .585 | .585 | .614 | .591 | .587 | .576 | .570 |
| Tables | 300 | .709 | .705 | .717 | .709 | .708 | .697 | .710 |
| `drops` | 60 | .888 | .888 | .955 | .906 | .955 | .897 | .954 |
| One-group sets | 258 | .880 | .884 | .919 | .899 | .903 | .862 | .880 |

SA minus DW +.006 (-.002 to +.014); minus the control +.014 (+.006 to +.021); minus columns +.004 (-.006 to +.014). Choices turned: 113 of 960, 55 better, 38 worse.
**Predictions:** X1, X2, X4, X5 held (X2 only as a sign: its interval holds 0). **X3 failed** (.000 on rings and curves). **X6 failed** (the ladder beats the votes).
**By the rule: the guided judge (SA) is not shown to help. "Suggest or force" is not decided.** No part is harmed.

**Seen beside the rule: the ladder alone.** +.017 (+.009 to +.026) over DW, "too many" .083 to .061, 63 of 92 turned choices better, 17 worse. It was a planned arm but not the deciding one, so this is a lead, not a result. Checks made afterwards:
| Check | Ladder minus judge |
|---|---|
| 99% interval, for looking at four arms | +.007 to +.028 |
| drawing kinds as well as sets | +.004 to +.034 |
| without `drops`; sets with several groups | +.014 (+.007 to +.022); +.010 (+.002 to +.017) |
| against EX22's DW (same design, other rows drawn) | +.010 (+.001 to +.019) |
| against EX21's DW (150 practice sets a kind, EX23 has 60) | **+.004 (-.003 to +.012)** |

**Full review.**
1. **DW itself moved .802, .796, .788 over three runs on the same sets.** Which practice rows are drawn matters as much as the effects we look for. DW was at its lowest here, so the ladder's +.017 is probably too rosy.
2. The judge is nearly undecided almost always: its lead over the second answer is .010 at the median, while its trees disagree by .21. So "push by doubt" hardly limited anything (as the pre-mortem feared).
3. Offering more hints made it worse: SA chose among 16 and lost .011 (+.005 to +.018) to the ladder alone. The practice kinds cannot tell good hints from lucky ones that finely. HBCL's turn 24 found the same.
4. Votes: right number on 30% (eigengap), 44% (HDBSCAN), 30% (BIC), **55% (ladder)**; judge DW 47%. The ladder names the number better than the judge does, above all "one group" (91%). HDBSCAN is right on 100% of one-group sets and 23% of the others.
5. Magnets suggested do nothing: practice gave them no or little strength. With EX22 that closes them for this judge.
6. The ladder as **columns** was not tested alone: that arm was dropped in the change of 09:47. So we do not know whether suggesting is what helps, or the ladder itself.

**Verdict: failed by its rule.** EX23 is closed. The lead for the next talk with the owner: the entropy ladder as the only hint, to be confirmed on fresh sets.

## EX24: is the entropy ladder worth it as the only hint?
**Card:** [C43](component-research/C43-suggest-not-force.md), section 10; the ladder: [C40](component-research/C40-entropy-ladder.md). Component: how a signal is joined with the judge. Plan written 2026-12-24 11:29, before any run; the owner saw the proposal at 10:53 and agreed about 11:27 (*"yes to both, build ex24 and document everything"*). Development, not a locked test: the 29 held-out sets are not touched.

### What we learned and what it changes
| We learned | From | Change in EX24 |
|---|---|---|
| The ladder alone gave +.017, but it was not the deciding arm | EX23 | it is the only hint and decides |
| Choosing among 16 hints picks luck | EX23 | nothing is chosen but the strength |
| The judge moves by .014 with the practice rows drawn; over a better trained judge the ladder gave only +.004 | EX21 to EX23, E72 | full practice, four draws, every arm on all four |
| The 960 sets were used three times | EX21 to EX23 | 960 **new** sets, seed 8912 |
| "Suggest or force" is open; the ladder as columns was left out | EX23 | arm CL |
| Doubt hardly limits, the judge is nearly always undecided | EX23 | kept as it is, nothing claimed for it |
| Magnets, votes of eigengap and BIC, more seeds of the same rows | EX22, EX23 | left out |
| The control with other sets' signals was beaten clearly | EX23 | left out; the opponent is DW itself (review F7) |
| Practice on our tables does not reach real tables | EX21, E70 | not answered here: card C44, ClusBench, next |

### Plan
*Arms:* **DW** (judge of EX21); **SL** = DW, then the ladder's answer as a suggestion; **CL** = DW with the ladder as three columns. *Practice:* 150 sets of each of 15 kinds, 120 answers of a set, drawn four times; each draw has its own forest, folds and strength, picks alone, and a set's score is the mean over draws. *Test:* 960 new sets (60 of each kind and of `drops`), every kind unseen. Then once the 32 development, nine real and 35 empty sets (second reading of DW there; reported, never part of the verdict).
*Runs:* `ex24m.py` parts 0 to 2 (new sets, about 60 to 75 min), 3 and 4 (ladder for old sets, about 30 to 50 min); `ex24.py` quarters 0 to 3 (72 forests each, about 110 to 150 min). Trials at scale .05 first; scores of the 32 and real sets are not looked at in a trial.

*Predictions:*
- **Y1.** SL minus DW between +.004 and +.014 on all new sets.
- **Y2.** Above 0 in each of the four draws.
- **Y3.** One-group sets at least +.010.
- **Y4.** Sets with several groups not below -.003.
- **Y5.** SL not below CL.
- *Reported only:* 32 sets: SL within .02 of DW. Real sets: SL within .02 of DW in plain accuracy; no gain expected, since E70 is not touched.

*Rule, coded in `recount24.py`:* **pass** if SL minus DW has its interval above 0 on all new sets, at least three of four draws are above 0, no part (shapes, tables, `drops`, one-group, several-group sets) has its interval wholly below 0, and one-group and several-group sets are not below -.01. "Suggest or force" is answered only if the interval of SL minus CL excludes 0.
*Power, own estimate from EX23's differences (spread .13 a set, less after averaging four draws):* a true +.010 is found about 80 to 90% of the time, +.005 about 30 to 40%. "Not shown" will not mean "no effect".
*Pre-mortem:* a better trained judge may leave the ladder nothing to add (+.004 over EX21's DW); the four draws share the same practice sets, so they show luck of the drawing, not of the sets; the new sets come from the same makers; the ladder says "one" too often (67 of 219 sets with several groups in look75), which hurts where practice shows it least; on the 32 sets rings in pieces may call for more, not less, joining.

### Result (2026-12-24 14:43; `results/ex24/kaggle-ex24-0.json` to `-3.json`, `recount24.txt`)
Valid: 960 new sets, 2,250 practice sets, four draws, no errors. Judging took 79 to 87 min a part.

| | DW | SL, suggested | CL, columns | Best listed | SL minus DW |
|---|---|---|---|---|---|
| 960 new sets | .829 | **.836** | .825 | .933 | **+.007 (+.001 to +.013)** |
| shapes (600) | .851 | .864 | .844 | .952 | +.013 (+.005 to +.021) |
| tables (300) | .757 | .751 | .759 | .883 | -.006 (-.017 to +.003) |
| `drops` (60) | .975 | .985 | .965 | .993 | +.010 (+.001 to +.028) |
| one group (269) | .935 | .952 | .908 | 1.000 | +.017 (+.002 to +.033) |
| several groups (691) | .788 | .791 | .792 | .907 | +.003 (-.003 to +.009) |

*By draw:* +.009, +.008, +.003, +.007. *Suggested minus columns:* +.011 (+.003 to +.020).
*Reported, not deciding:* 32 development sets .771, **.796**, .779 (solved 10.8, 12.8, 16.0 on average over draws; SL minus DW +.024, -.001 to +.056). Nine real sets, plain accuracy .735, **.737**, .712 (AR .592, .589, .562); one group .372, k-means with silhouette .703 (AR .536). 35 empty sets: no false groups in any arm.
*Predictions:* Y1 to Y5 all held; both reported ones too (32 sets within .02 was missed upwards: +.024).

### Full review
- **What the hint does:** it changed 301 of 3,840 picks, 187 better and 90 worse. Loss from too many groups .057 to .046, from too few .042 to .046. The pick is steadier over draws (.017 against .023).
- **Where it helps and harms:** ladder's number right (540 sets) +.020; wrong (420 sets) -.010. The largest harm: 180 sets with several groups where the ladder says "one", -.025 (E73).
- **Columns** changed 1,827 picks, 718 better and 646 worse: no gain on average, and worse on one-group sets (-.027). On the 32 sets columns solve more rings (16.0 solved) but lose `parabolic` and `chameleon` sets.
- **Limits of the claim:** the gain is small. If the kinds are drawn anew as well, the interval is -.003 to +.018, so it is shown for these 16 kinds, not for any kind. No gain on tables or real sets. The strength chosen was the highest offered (.16) in 34 of 44 choices, so a stronger push is untested; it is not raised after the result.
- **.829 against .802 in EX21 is not progress of the judge:** the sets are others (new draws, and `drops` in the mean).
- **Distance to the goal (.85):** made-up .836, 32 sets .796, real .737.

**Verdict: passed.** The ladder as a suggestion joins the system: working judge = DW with the ladder's suggestion (SL). "Suggest or force" is answered for this signal: suggesting is better. EX24 is closed.

## EX25: how good is our judge on life-like tables? (a check, nothing is trained on them)
**Card:** [C44](component-research/C44-practice-on-real-tables.md), sections 2, 4 and 5. Component: the judge's practice data (E70). Plan written 2026-12-24 14:52, before any table was read; the owner had the plan at 11:35 and 14:45 and said at 14:49 *"i said start the loop dude"*. Development; the 29 held-out sets are not touched.

### What we learned and what it changes
| We learned | From | Change in EX25 |
|---|---|---|
| Hints give +.007 on made-up sets and nothing on tables or real sets | EX24 | no new hint; the practice data is looked at |
| The judge is only .03 above k-means with silhouette on nine real sets | EX21, EX24 | the same comparison on 54 tables instead of nine |
| Nine sets are too few to tell causes apart | EX21 | losses are split: answers (best listed) or choice (best minus judge) |
| The perfect pick on the real sets is only .839 plain accuracy | EX21 | the ceiling is measured first, before any practice is changed |
| ClusBench holds all nine of our sets and relatives | C44 | 27 names blocked before download |
| Tests must stay clean for later | rules 3, 9 | half B closed; only half A opened |

### Plan
54 tables (`_original`, sample 1, 1,000 rows, at most 100 columns). Judge of EX24 unchanged (DW, and SL with the ladder), practice on our 15 made-up kinds, four draws. Beside it k-means with silhouette (k 2 to 20), HDBSCAN 1%, best listed answer, one group.
*Runs:* `ex25m.py` parts 0, 1 (internet; about 25 to 50 min), `ex25.py` (about 30 to 40 min). Trials first.

*Predictions:*
- **Z1.** SL minus k-means with silhouette between -.03 and +.05 AR.
- **Z2.** Best listed answer between .35 and .60 on average.
- **Z3.** Best listed minus SL at least .10.
- **Z4.** The judge hopes for at least .10 more than it gets.

*Rule, coded in `recount25.py`:* interval of SL minus k-means over tables above 0 = **above**; below 0 = **below**; else **level**. Not above, and best minus SL at least .10: practice on half A is the next step (EX26, tested on half B). Best listed under .40, or less than .10 above SL: the answers are the limit. Tables over 100 columns are left out and named; more than 5% failed tables = not valid.
*Power:* 54 tables with a spread of about .15 to .20 find a difference of about .06 to .08; "level" will not mean "equal".
*Pre-mortem:* classes may not be groups, so all methods may score low and the best listed answer may be good by luck among 200; the copies are smoother than reality; many tables have two overlapping classes, where "one group" is a fair answer that scores 0; category columns become numbers in the copies; 1,000 rows may hold few of a rare class.

### Result (2026-12-24 15:29; `results/ex25/kaggle-ex25-0.json`, `recount25.txt`)
Valid: 47 of 54 tables, no failures; seven left out for over 100 columns (named in the file).

| 47 tables | SL (with the ladder) | DW | k-means + silhouette | HDBSCAN 1% | Best listed |
|---|---|---|---|---|---|
| Mean AR | .171 | .185 | .155 | .100 | .450 |
| Plain accuracy | .548 | .543 | .518 | | one group .570 |

SL minus k-means +.016 (-.024 to +.063): **level**. SL minus DW **-.014 (-.029 to -.003): the ladder harms here.** SL minus HDBSCAN +.071 (+.017 to +.128). The judge hoped for .562 and got .171. Predictions Z1 to Z4 all held.

### Full review
- The loss is mostly in the choice: best listed .450 against .171. But the best of about 200 answers is found with the labels, so part of that gap is luck and no judge can win all of it.
- By best listed answer (a split made with the labels, reported only): .5 or more (21 tables) SL .333, k-means .253; under .5 (26 tables) SL is below k-means.
- In plain accuracy no method reaches "everything in one group" (.570): classes of these tables are often not visible groups.
- **Limits EX24:** the ladder helped by +.007 on made-up kinds and harms on life-like tables. It should not be used on tables without a new test.
- The judge's own score is not to be trusted on tables (.562 hoped, .171 got).

**Verdict: level with k-means with silhouette.** By the fixed rule the next step would be practice on half A (EX26, tested on half B). **Not started: the owner stopped the loop about 15:20.** EX25 is closed.

## EX26: is our system better than Sociality's own method on news?
**Card:** [C45](component-research/C45-news-as-groups.md). Component: groupings, measures and practice, all for news. Plan written 2026-12-24 15:59, before any run of our system on these articles. The owner asked for the test and allowed numbers of the articles (no headlines, links or names) on a private Kaggle notebook. The rebuild loop stays stopped; this is one test. (EX25's rule named "EX26" for practice on ClusBench; that was not started and has no number now.)

### What we learned and what it changes
| We learned | From | Change in EX26 |
|---|---|---|
| A judge is good only at what it practised on | EX21, EX25 (E70, E74) | practice on labelled news, not on made-up shapes |
| The unchanged system stops at 47 to 75 groups | code, C45 | groupings down to single articles; the unchanged system is run beside it |
| The ladder harms outside made-up data | EX25 | left out |
| A simple baseline must stand beside every part | rule 4 | plain tuning on the same groupings and practice |
| 012: whole window, average link, four clues | main project | its clues are used; 012 and the live method are the opponents |
| We built 100 experiments before the real test | the owner's review, 2026-12-24 | the real test comes first and only once |

### Plan
*Test:* the 379 articles of the main project's final test. **Third use of 264 of them, second of the rest: not a clean test.** *Practice and tuning:* the 555 articles only (012 was also tuned there).
*Arms:* JUDGE (news version, one grouping from the mean prediction of five forests), TUNED (best single recipe on the practice parts), UNCHANGED (the lab's system as it is), live app, 012, side experiment, BEST (chosen with the labels, a ceiling).
*Checked before the run:* our numbers give the main project's scores back exactly: live .518, 012 .612, side .671; on the 555 .573, .658, .718.

*Predictions:*
- **N1.** JUDGE F1 between .58 and .70.
- **N2.** JUDGE above the live app, interval above 0.
- **N3.** JUDGE against 012: not shown either way.
- **N4.** JUDGE minus TUNED between -.04 and +.04: the judge adds little.
- **N5.** UNCHANGED at most .34, probably under .25.

*Rule, coded in `code/news_local/recount26.py`:* events drawn again 5,000 times; "better" only if the interval of the difference is above 0. The main project's marks (P .80, R .50) are reported.
*Power:* 158 true pairs; the range of one F1 is about .25 wide, so only large differences show.
*Pre-mortem:* the 555 are two days of news from one state: practice parts are near copies of each other; the 379 were easier to split than the 555 for the live method (P .88 against .64), so a cut learned there may be too strict or too loose; AI labels; no story here lasts longer than two days, so nothing is learned about the 72 hour limit.

### Outside review and changes (2026-12-24 16:04, before any run)
One reviewer, read-only. No path was found by which the 379 labels reach the judge, the tuned control or the groupings; the two files hold no words, links or names.

| # | Finding | Decision |
|---|---|---|
| 1 | UNCHANGED practised on 2,430 sets, not EX24's 2,250; the reader would have called the whole run not valid | real, repaired: EX24's 15 kinds, number checked before training |
| 2 | The second push is larger than needed | real, repaired: own folder `code/news_same`; laptop programs in `code/news_local` are not sent |
| 3 | Known scores might not hold after rounding | already checked after rounding; now a fixed check (`check26.py`), which caught a too coarse rounding of the times |
| 4 | "Better than 012" could come from the main project's own side recipe, which is in our list | real: side is in the verdict |
| 5 | Practice parts could cut an event in two | real, repaired: the main project's own `stories()` |
| 6 | The aim is F1, the marks ask for precision .80 | real: aim stays F1, the marks are **description only**; one grouping is judged (mean of five forests), not five |
| 7 | The judge learns how hard a part is | real, repaired: aim is F1 minus the part's mean; the 20 halves are description only |
| 8 | Our list was written knowing the scores of 012 and side on the 379 | true, cannot be undone; stated here |
| 9 | Equal groupings counted many times; UNCHANGED sees headline and excerpt only | repaired; stated here |

**Rule, final:** "our system adds something for news" only if JUDGE is above **both** TUNED and side with intervals above 0. "Better than the live app" and "better than 012" are reported with their own intervals. "Not shown" is the likely answer against 012 with 158 true pairs, and then the simpler method is the one to use (rule 4). Predictions N1 to N5 unchanged.

**Second pass of the reviewer (2026-12-24 16:09): the programs to be sent are clean.** Two repairs on the laptop side: the reader now stops before it shows any score when a run is not valid; this log is put right.
**Trials (sent 16:05, done 16:07):** two small ones on the real articles, scale .05, no errors. Their output is on the laptop. The session read the timing lines, and that the small trial judge of the unchanged system named "one group" twice; no score was read, and the two result files were not opened. Full run expected: news up to about 90 min, unchanged about 10 to 30 min.

### Result (2026-12-24 17:25; `results/ex26/kaggle-ex26.json`, `kaggle-ex26s.json`, `recount26.txt`)
Valid. 379 articles, 290 events, 158 true pairs.

| Method | Precision | Recall | F1 (range) | Groups |
|---|---|---|---|---|
| live app | .879 | .367 | .518 (.38 to .66) | 333 |
| 012 | .881 | .468 | .612 (.48 to .74) | 317 |
| side recipe (headline + text, 48 h, cut .24) | .782 | .589 | .671 (.54 to .79) | 298 |
| **JUDGE, news version** | .754 | .620 | **.681 (.55 to .79)** | 291 |
| TUNED, no judge | .736 | .601 | .662 (.54 to .78) | 288 |
| UNCHANGED system | .002 | 1.000 | .004 | 1 |
| BEST listed, with the labels | .797 | .696 | .743 | 289 |

JUDGE minus live **+.163 (+.062 to +.273)**; minus 012 +.069 (-.032 to +.162); minus side +.009 (-.029 to +.044); minus TUNED +.019 (-.030 to +.069). TUNED minus live +.144 (+.049 to +.244). Predictions N1 to N5 all held.

### Full review
- **Better than the live app, clearly.** Better than 012, side or plain tuning: **not shown**. The judge chose headline and text, average link, fading over 96 hours, cut .24: nearly the main project's own side recipe (48 hours).
- So the gain over the live app comes from grouping the whole window with headline and text at a looser cut, not from our judge. By rule 4 the simple recipe is the one to use.
- The gain has a price: precision .754 against .879 of the live app: about one joined pair in four is wrong. The mark of .80 is not met.
- The unchanged system puts all articles in one group in all four draws. Its best listed answer reaches .071: it cannot do this task.
- Inside the 555 (halves, description only): judge .678, tuned .611, above in 16 of 20. A hint that the judge may help when practice is small; not shown on the 379.
- Best listed is .743: even a perfect choice stays there. More than that needs better clues, not a better choice.
- Limits: not a clean test, two days of news, AI labels, 158 true pairs.

**Verdict: better than the live app; our system adds nothing shown over the main project's own simple recipe.** EX26 is closed.

## EX27: the clean test on fresh news, one fixed recipe against the live app
**Card:** [C45](component-research/C45-news-as-groups.md), sections 5 and 6. Component: grouping of news. Plan written 2026-12-24 18:44, before any method was scored on the fresh articles. The owner asked for the news loop and a higher score; the fresh set was labelled for this.

### What we learned and what it changes
| We learned | From | Change in EX27 |
|---|---|---|
| Choosing among many settings costs .04 to .06; one fixed recipe has no such loss | outside review, look80, look81 (E78) | **one recipe, no menu:** letters of headline and excerpt, whole window, average link, 48 hours, cut .24 |
| The "precision .80" rule tuned on practice fails outside | look81, review 3 | no tuning; precision is reported beside F1 |
| "28 of 40 halves" is not a test | review 4 | one paired redraw of events, bar on its lower end |
| The event definition differs between the label sets | review 1 | rule written down (`fresh_labels2.py`), labels corrected before scoring; a second reading is reported |
| Four systems in one test invite picking the winner | review 9 | one deciding comparison; the others describe |
| New articles have no text | E77 | FROZEN needs none; TEXT is described, with pages read on the cloud server for papers that allow it |
| Facts and our judge add nothing shown | EX26, look80 | left out |

### Labels
563 articles, 2026-12-22 12:00 to 12-24 07:13 UTC. Version 2: 420 events, **276 true pairs** (version 1: 423, 267), fingerprint ad69e3d8a9bd3c1b. Changed after the review by reading: 166 split off; 181 to 73; 427 to 329; 304 to 303; 223 to 15; 252 to 315. *Wide* reading: each long Assembly debate one event, 350 pairs. AI labels, one quick pass and one review; the owner has not checked them.

### Plan
*Arms:* **FROZEN**; **LIVE** (the app's method, cut .38, one by one, 72 hours). *Described only:* TEXT (headline and article text), 012. *Runs:* one, seconds long (`ex27.py`), after the pages are read. The small trial uses made-up numbers.

*Predictions:*
- **Q1.** FROZEN minus LIVE between +.04 and +.13 F1, interval above 0.
- **Q2.** LIVE F1 between .48 and .62.
- **Q3.** FROZEN precision between .68 and .82: it will probably miss .80.
- **Q4.** TEXT minus FROZEN between -.02 and +.05.

*Rule, coded in `code/news_local/recount27.py`:* **better** if the 95% interval of FROZEN minus LIVE (events drawn again 5,000 times) lies above 0, strict labels. Precision of .80 is a separate line. Nothing is chosen because of this result, and the set is then used up for these recipes.
*Power:* the paired error was about .033 on the 555: a true +.07 is found about half of the time, +.10 mostly.
*Pre-mortem:* .24 was chosen with hindsight on the 555, whose labels join wider stories, so it may join too much here; a few large events carry most pairs; labels by AI, by the same hand that built the recipe; two days, one state.

### Result (2026-12-24 19:18, run once; `results/ex27/kaggle-ex27.json`, `recount27.txt`)
Valid. 563 fresh articles, 336 with text (the reader's line "with text 563" counts wrongly; it changes nothing else).

| Strict labels, 276 true pairs | Precision | Recall | F1 (range) | B-Cubed |
|---|---|---|---|---|
| LIVE | .680 | .301 | .417 (.31 to .53) | .889 |
| **FROZEN** (headline and excerpt) | .652 | .583 | **.616 (.48 to .75)** | .904 |
| TEXT (with article text) | .712 | .565 | .630 (.51 to .75) | .915 |
| 012 | .825 | .428 | .563 (.42 to .71) | .914 |

**FROZEN minus LIVE +.199 (+.110 to +.280).** Wide labels +.204, first labels +.198. Described: TEXT minus LIVE +.213 (+.139 to +.285), 012 minus LIVE +.146 (+.065 to +.231), TEXT minus FROZEN +.015 (-.049 to +.080).
*Predictions:* Q1 the interval held, but the gain is larger than the +.04 to +.13 expected; Q2 missed (LIVE .417, expected .48 to .62); Q3 missed (precision .652, expected .68 to .82); Q4 held.

### Full review (`code/news_local/after27.py`)
- **Not carried by a few events:** without the five largest LIVE .462, FROZEN .630, TEXT .649.
- **Why the live app is so low:** it finds 30% of the true pairs. Many fresh events are told in different words; reading one by one with a cut of .38 leaves them apart.
- **Precision is not good enough for readers:** about one joined pair in three is wrong (.652), with text .712; only 012 passes .80. Half of TEXT's 63 wrong pairs lie in five groups, and many are near things: statewide roll and Hyderabad roll, two steps of one tunnel project, preparations and the opening of one fair.
- **What is missed (TEXT, 120 pairs in 32 events):** the same fact in other numbers and words ("68 lakh", "67.91 lakh", "2.7 crore", "20.1%"), different sides of one debate, tributes to one death. Words do not meet there; meaning would.
- **Text helps little on average** (+.015, not shown), with better precision.
- Limits: AI labels by the hand that built the recipe, one outside AI review, two days, one state; the set is now used and becomes development data.

**Verdict: better than the live app.** EX27 is closed. This is the first clean gain on fresh news.

## EX28: the news recipe on news it never saw (Gun Violence Corpus), once
**Card:** [C50](component-research/C50-does-the-recipe-travel.md), section EX28: plan, bar, predictions and pre-mortem, written 2026-12-24 21:23, before any method ran on the corpus. The owner allowed the download and the test on 2026-12-24 ("yea go on download that and test it").
### What we learned and what it changes
| We learned | From | Change in EX28 |
|---|---|---|
| The recipe beats the app on fresh news from the same state | EX27 | unchanged on another country and another labelling |
| HLGD was not clean, and the date alone was as good on its test part | look86, outside review | a corpus never used; same day and no time are part of the bar |
| 2D shapes cannot answer this | outside review | same kind of data: many tiny groups |

### Plan
*Predictions:*
- **V1.** RECIPE F1 between .35 and .65, above LIVE.
- **V2.** Its best cut, seen with the labels, between .18 and .32.
- **V3.** First or second among the methods not told the number of groups.

*Bar, coded in `recount28.py`:* 95% interval of RECIPE minus LIVE above 0 over redrawn incidents, and F1 above SAME DAY and NO TIME. One run.
*Pre-mortem:* one topic, so all articles share words (shooting, police) and joins across incidents are likely; rarity is learned on that one topic; reports days later are cut off by the fading.
*Trial:* 60 made-up articles, complete.

### Result (2026-12-24 21:25; valid, one run; `results/ex28/`, `recount28.txt`)
**BAR: NOT PASSED.** 510 articles, 241 incidents, 348 true pairs.
| | Precision | Recall | F1 (95%) | RECIPE minus it |
|---|---|---|---|---|
| k-means, silhouette | .591 | .549 | .569 (.50 to .64) | -.070 (-.151 to +.011) |
| HDBSCAN | .520 | .621 | .566 (.49 to .65) | -.067 (-.155 to +.016) |
| NO TIME | .525 | .612 | .565 (.48 to .65) | -.066 (-.161 to +.027) |
| average link, silhouette | .450 | .621 | .522 (.43 to .61) | -.023 (-.127 to +.078) |
| Louvain | .924 | .348 | .505 (.43 to .58) | -.006 (-.025 to +.012) |
| **RECIPE** | .967 | .336 | **.499 (.42 to .57)** | |
| **LIVE** | .983 | .330 | **.495 (.42 to .57)** | **+.004 (-.053 to +.064)** |
| SAME DAY | .329 | .316 | .323 | +.176 (+.103 to +.244) |
| told the number: k-means; average link | | | .541; .521 | |
| FULL, whole body (described) | 1.000 | .486 | .654 (.59 to .71) | -.155 (-.209 to -.107) |

*Predictions:* V1 half held (.499 is in the range; above LIVE is not shown). V2 failed: the best cut is .08, the lowest tried (F1 .681). V3 failed: sixth of nine not told the number.

### Full review
- **Time:** 148 of the 348 true pairs are two or more days apart; the recipe finds **none** of them (`after28.py`). At 48 hours of fading, two days cost 63% of the score. In our news almost all reports of an event come within a day.
- **Cut:** .24 is too strict on this corpus. All articles are about shootings, so shared words count little there and scores are low. Neither .24 nor 48 hours travels.
- **Article text:** the whole body finds 108 of 110 same-day pairs, with no wrong join at all. Third time that text helps (EX27, look85), and the first time clearly.
- Between the recipe and the other methods no difference is shown; HDBSCAN and k-means with silhouette have no setting learned on our news, and that is their advantage here.
- HLGD (look86) looked good and was not clean; this is the test that counts.

**Verdict: the recipe does not generalise with its numbers. It stays a recipe for Sociality's own news.** The corpus is now used: development data from here on.

## EX30: equal weights against the recipe and the live app on news of all subjects, once
**Card:** [C64](component-research/C64-clean-test-all-news.md) (the set), [C66](component-research/C66-adjust-the-space.md) (the candidate). Plan, bar, predictions and pre-mortem written 2026-12-25 02:49, before any method ran on the set.
### What we learned and what it changes
| We learned | From | Change in EX30 |
|---|---|---|
| Every learned rule loses to a plain mean on sets it has not seen | look80, look102, look103 | the candidate has nothing learned but one cut |
| The archive's growth moves the rarities and the score | look100 | everything is counted on the 19,330 articles before the test window |
| One large event can decide the score | look97, C64 | both numbers must pass: all pairs, and without the largest event |
| .720 was the best of many | audit | one candidate only, named before |
| Old sets hold one state's news | the owner | every English article of five hours, all papers, all subjects |

### Plan
*Frozen:* EQUAL = mean of letters, words, first sentences, and text where both have it; 48 hours; average link; cut .22 (from the four used sets). RECIPE = letters, 48 hours, .24, as in EX27. LIVE = the app's own function, .38, 72 hours. LEAD described. Code `Abstractor/code/groups/ex30.py`, numbers by `code/news_local/ex30_prepare.py`, reader `code/news_local/recount30.py`.
*Frozen files together* (ex30, look102, look103, groups_prepare, ex30_prepare, recount30, labels): fingerprint **fba839e4095e942a**.
*Data:* 1,324 articles, 1,089 events, 683 true pairs, AI labels 5621acf41deb74cc (a few articles may fall out in cleaning).
*Predictions:*
- **V1.** RECIPE .64 to .70, EQUAL .68 to .74.
- **V2.** EQUAL above LIVE by .10 or more.
- **V3.** Without the largest event all methods lose .02 to .08.
- .75 or more: 10%. .80: under 3%.

*Bar, coded in `recount30.py`:* **Claim 1** EQUAL minus RECIPE, **claim 2** EQUAL minus LIVE; each passes if its 97.5% interval lies above 0 **both** on all pairs **and** without the largest event, events drawn again 2,000 times. One run. *My chances: claim 1 30%, claim 2 90%.*
*Pre-mortem:* the match of 24 reports may be found or lost whole; text is missing for the three papers that refuse (about a third of the set); five hours hold no late reports; the labels follow words in headlines as every method here does; EQUAL's cut was chosen on sets of one state for the greater part.

### Result (2026-12-25 03:27; valid, one run; `results/ex30/recount30.txt`)
**CLAIM 1 NOT PASSED. CLAIM 2 NOT PASSED.** 1,323 articles (one fell out in cleaning), 1,088 events, 683 true pairs. Fingerprint checked before the run.
| | Precision | Recall | F1 (95%) | without the cricket match: P, R, F1 (95%) | B-cubed |
|---|---|---|---|---|---|
| **EQUAL** | .699 | .709 | **.704 (.61 to .76)** | .601, .767, **.674** (.58 to .76) | .934 |
| LEAD (described) | .689 | .663 | .676 (.61 to .77) | .622, .808, .703 (.62 to .78) | .938 |
| RECIPE | .654 | .501 | .567 (.47 to .70) | .604, .678, .639 (.55 to .72) | .924 |
| **LIVE** | **.851** | .369 | .515 (.39 to .70) | **.823**, .501, .623 (.50 to .72) | **.940** |

| 97.5% intervals | all pairs | without the match |
|---|---|---|
| Claim 1: EQUAL minus RECIPE | +.137 (-.028 to +.266) | +.035 (-.049 to +.118) |
| Claim 2: EQUAL minus LIVE | +.189 (-.029 to +.351) | +.051 (-.059 to +.174) |
| RECIPE minus LIVE (described) | +.052 (-.045 to +.103) | +.016 (-.056 to +.090) |

*Predictions:* V1: EQUAL right (.704), RECIPE below its range (.567). V2: right in size (+.189), **but not shown, where I had given 90%.** V3: **wrong in sign:** without the match RECIPE and LIVE rise, only EQUAL falls.

### Full review (`results/ex30/after30.txt`, exploratory)
- **The match decides:** 276 of 683 pairs. EQUAL keeps 19 of its 24 reports together, RECIPE breaks it in two, LIVE in many. The lead over all pairs is mostly this one event, as feared; the second number was set for exactly that.
- **Without it the live app is nearly as good on news of all subjects** (.623 against .674, not shown). Its strength is precision, .82 against .60. The clear lead of EX27 (.417 to .616) was on one state's news over two days.
- **What EQUAL joins wrongly:** 208 pairs in 95 groups. The large ones are all **one story, several events:** Akhilesh and Rahul on "gaddar", MNS and BJP in Mumbai, Hasina's return, the truce and its analyses, the GST bills and the statements around them. The small ones are **one kind of news:** two drug arrests, two championships, two law firms.
- **What it misses:** the reports of the match told as records and catches; the truce (23 of 45); the AI paper (18 of 21) and the online safety paper (17 of 28), told by every paper in other words.
- Text was known for 754 of 1,323 articles.
- The best cut seen with labels gives .717; the cut is not the problem.
- *Power:* the test was too weak for the claims. With 5 hours of news and one large event the uncertainty was +-.15, without the match +-.09.

**Verdict: no system is shown to be better than the live app on news of all subjects. On this measure we stand near .70, or .67 without the match.** The set is used from here on.

## EX32, attention on 32 subjects of public news (2026-12-25 10:37)
*The plan below was fixed in card C73 before the run; copied here afterwards.*
### What we learned and what it changes
| We learned | Change |
|---|---|
| look110: attention +.016 for 7 subjects, on the edge | 32 subjects of equal size, 5 times more queries |
| all neighbours alike did better than attention | named rival |
| in look108 the best number was a control | the controls stay in every table |

*Predictions:* bar passed 70%; growth shown 45%; attention better than all neighbours alike 35%.
*Pre-mortem:* some subjects are columns of a paper, not concepts; one paper only, so style is shared; the word table lacks newer names.

### Result
Card [C73](component-research/C73-both-on-public-news.md). One real run, `levels-dev-ex32`, 9,500 queries against 26,368 headlines. **Bar not passed:** attention .420, none .426, wrong neighbours .429, rare words only .451; growth with the number of subjects not shown. Recount the same. Lesson: a rule-based step towards the neighbours makes the words of a headline alike; the gain on our own news was chance or came from unequal subject sizes. Limits: the word *fire* and many plurals were damaged in every arm.

**Verdict: not passed.** A rule-based attention on a word table helps neither subjects nor events; closed.

## EX33, our frozen system on news sorted by people: Tokyo Olympics (2026-12-25 11:24)
Card [C76](component-research/C76-olympics-news.md), plan and bar written before the run. One run, `levels-dev-ex33`.
### What we learned and what it changes
| We learned | Change |
|---|---|
| our labels are narrower than the owner's rule | labels by other people |
| EX28 and EX30: nothing shown | larger set, many small events of one kind |
| .340 published here with a network | also run on all languages, the same task |

*Predictions:* English EQUAL .30 to .50, LIVE .20 to .40, bar 60%; all languages .15 to .30, above .340 15%.
*Pre-mortem:* titles alone; one sport on one day looks alike; long events are cut by the fading.

### Result
**BAR PASSED.**
| English, 4,009 articles, 729 events | F1 | P | R | without the largest event | B-cubed | clean cards | events whole |
|---|---|---|---|---|---|---|---|
| **EQUAL, ours, frozen** | **.448** | .817 | .308 | .559 | .762 | 76% | 63% |
| recipe | .423 | .823 | .285 | .528 | .753 | 77% | 62% |
| EQUAL, cut .27 | .392 | .854 | .254 | .499 | .745 | 81% | 59% |
| **live app's way** | **.372** | .590 | .272 | .448 | .723 | 79% | 58% |
| no time | .364 | .453 | .305 | .432 | .676 | 49% | 64% |
| same day | .162 | .093 | .648 | .115 | .185 | 2% | 57% |

EQUAL minus LIVE **+.076 (+.017 to +.162)**, without the largest event **+.111 (+.055 to +.179)**. Best cut seen with the labels .08: .553.

| All nine languages, 10,940 articles: the published task | F1 pairs | B-cubed |
|---|---|---|
| WAC, network of 278 million numbers, titles and body, settings chosen on this data | **.340** | .587 |
| **ours, titles only, nothing chosen here** | **.204** | **.574** |
| MSC, titles and body, settings chosen on this data | .156 | .511 |
| ours, best cut seen with the labels (as theirs) | .355 (cut .08) | |

1. **First proof on labels by people that our system is better than the live app's way.** Two earlier clean tests were not passed (EX28, EX30).
2. It is careful: P .82, R .31. It leaves long events in pieces: ten events hold 76% of all true pairs; clean cards 76%.
3. Fading in time matters here: without it .364.
4. In the published task ours stands second of three with titles only. With the cut chosen on the data, as theirs was, it would be level (.355, .340); that number is described, not a result.
5. The lower absolute score (.448 against .723 on our used sets) comes from the data: titles only, one theme, large events.

*Limits:* one theme; titles only; the first sorting was made by a program and corrected by people; the live way is the app's rule run on these titles, not the app itself; B-cubed and F1 rank the same here. The number of the largest events weighs heavily, therefore both lines of the bar.
*Predictions:* EQUAL .30 to .50 right; LIVE .20 to .40 right; bar passed 60% right; all languages .15 to .30 right; above .340 no.

**Verdict: passed.** On news sorted by people the frozen equal mean is better than the live app's way.

## EX34, the last test: our model on the Miranda news stream (2026-12-25 12:00)
Card [C77](component-research/C77-last-test-miranda.md), plan and bars written before the trial. One real run, `levels-dev-ex34`.
### What we learned and what it changes
| We learned | Change |
|---|---|
| EX33 passed on many small events | large stories with whole texts |
| the trial of EX31 wanted lower cuts | a second claim with settings from the first half, for both systems |

*Predictions:* FROZEN .20 to .50; TUNED .55 to .85; LIVE TUNED .45 to .75; A 50%, B 60%; .941 2%.
*Pre-mortem:* one huge story decides; the cut of the first half does not carry over.

### Result
| Test part: 8,065 articles, 360 stories | F1 | P | R | without the largest story | B-cubed | clean cards | stories whole |
|---|---|---|---|---|---|---|---|
| **LIVE, the app's way as it is** | **.534** | .507 | .565 | .582 | .695 | 90% | 15% |
| FROZEN, ours as it is | .512 | .528 | .497 | .566 | .687 | 90% | 20% |
| **TUNED, ours, settings from the first half** | **.505** | .344 | .953 | .570 | **.856** | 87% | **54%** |
| LIVE TUNED | .480 | .326 | .909 | .536 | .830 | 89% | 37% |
| recipe | .497 | .530 | .468 | .550 | .658 | 90% | 17% |

**A, as they are: -.022 (-.085 to +.036), NOT PASSED.** **B, both adjusted: +.026 (+.003 to +.082), without the largest story +.034 (+.003 to +.092), PASSED,** narrowly. Best cut seen with the labels .14: .572.

1. **On large stories our system as it is has no advantage over the live app's way.** Adjusted on the same news it is a little better.
2. Adjusting did not carry over: .808 on the first half, .505 on the second, with 95% of the true pairs found and only 34% of the joined pairs right. Most of the wrong pairs lie in very few giant groups of stories joined to each other (`results/ex34/look.txt`); 87% of the groups are clean.
3. By B-cubed, which counts articles and not pairs, the adjusted system has .856. The two measures disagree here as they did in the trial.
4. The published .941 is far away. It was reached with weights and a new-story rule taught on their training part, and on another cut of the data; no exact ranking.

*Limits:* stories of weeks, not events of a day; news of 2014; a copy of the data by other authors; the live way is the rule run on these articles, not the app.
*Predictions:* FROZEN .20 to .50 just over; TUNED .55 to .85 **wrong (.505)**; LIVE TUNED .45 to .75 right; A 50% not passed; B 60% passed; .941 no.

**Verdict: A not passed, B passed narrowly.** Our system is no better than the live way on large stories as it is; its advantage lies with events of a day.

## EX35, one machine and many translators (2026-12-25 12:54)
Card [C78](component-research/C78-one-machine-many-translators.md), plan and marks written before the run. One run, `levels-dev-ex35`, after a check that the data loads.
### What we learned and what it changes
| We learned | Change |
|---|---|
| fixed numbers of news did not travel (EX28, EX34) | no number that depends on the kind of data |
| an equal mean of cosines is one dot product in a joined space | a translator makes every item one point |
| one kind of luck does not fit all data | the translator names counted or measured |

*Predictions:* G1 80%, G2 70%, G3 25%.
*Pre-mortem:* small groups in news end too coarse (it was the reverse: too fine); one seed.

### Result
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

**Verdict: G1 and G2 passed, G3 not passed.** One pipeline for five kinds of data; choosing the wanted level stays open.

*Added to EX35:* **Withdrawn 2026-12-25 13:27:** G2 does not hold for news, code and animals; the empty data came from the same faulty shuffle (card C80). With the repaired machine it holds (EX37: 1 of 100 empty sets).

## EX36, the ladder: how hard can it get (2026-12-25 13:27)
Card [C79](component-research/C79-the-ladder.md), plan in the friends' folder (`../Abstractor/tests-new/PLAN.md`), written before the run.
### What we learned and what it changes
| We learned | Change |
|---|---|
| EX35 had no known difficulty | six steps, 40 sets each |

*Predictions* (climbed, numbers and words): nothing 95, 90; easy 100, 95; medium 95, 85; hard 75, 50; very hard 5, 0; not a tree 0, 0%.
*Pre-mortem:* made-up texts are cleaner than real ones; the luck test may stop before small groups.

### Result
Numbers: 40, 40, 14, 0, 0, 0 of 40. Words: 38, 40, 40, 1, 0, 0 of 40.

**Verdict: medium.** Words pass medium, numbers pass easy; on hard the upper levels are found and the finest is lost.

## EX37, luck dealt from the raw pieces (2026-12-25 13:27)
Card [C80](component-research/C80-honest-luck.md), marks fixed before the run.
### What we learned and what it changes
| We learned | Change |
|---|---|
| letters of one word come together; shuffled columns do not | raw words, names, traits are dealt |

*Predictions:* old invents nearly always, new 0 to 10%; M1 85%, M2 65%, M3 90%.
*Pre-mortem:* small groups get lost.

### Result
Empty sets of news, code, animals with invented levels: old 59 of 60, new 1 of 60; pictures and movement 0 of 40 in both. Known groups: news .758, code .586, pictures .845, movement .825, animals .932 (old .799, .633, .845, .825, .947).

**Verdict: all three marks passed.** The repaired machine replaces the old one.

## EX38, a less strict luck test (2026-12-25 14:38)
Card [C81](component-research/C81-less-strict-luck.md), four marks fixed before the run; the practice before it had not reached its own rule, which is told there.
### What we learned and what it changes
| We learned | Change |
|---|---|
| in numbers the tree holds small groups and the test drops them | look at the first 1, 2, 3 cuts, also along the 2 and 3 strongest directions |

*Predictions:* N1 90%, N2 95%, N3 80%, N4 60%.
*Pre-mortem:* real pictures are no bell curves.

### Result
Numbers, medium 24 to 39 of 40; smallest groups on hard +.268 (+.242 to +.295), very hard +.087 (+.067 to +.109); invented in 5 of 120 shapes and 2 of 100 empty sets. Real data: pieces much more in movement (25 to 84%), pictures (41 to 69%) and animals (29 to 45%).

**Verdict: N1 to N3 passed, N4 not passed. The old test stays.**

## EX40, looking ahead: levels by prediction (planned 2026-12-27 12:28, not sent)
Card [C92](component-research/C92-look-ahead.md): sources, method, arms and proposed marks. Loop: [LOOP-PREDICT](LOOP-PREDICT.md). Code: `code/predict/` (`predict.py`, `ex40.py`, `read40.py`) with `code/recladder2/`. Development seed 8401.
### What we learned and what it changes
| We learned | Change |
|---|---|
| looking for slow directions makes clusters even in random walks (Schultze 2021) | luck copies keep the memory of the series and lose only the groups |
| one distance ahead is fragile (IVAC 2020) | directions from 1, 2, 4 and 8 steps together |
| the entropy ladder melts everything (C40) | every direction gets spread 1 first |
| simple means often won (look103, look107) | a moving average with the same climb and luck is the rival |

*Predictions:* A1 60%, A2 40%, A3 35%; details P1 to P6 in the card.
*Pre-mortem:* made-up states jump, real ones slide; anything not bell-shaped may pass as a group; few slow changes in a series; the wrap of the copies in random walks.
*Marks:* A1 to A3 agreed by the owner 2026-12-27 12:32, before any run. *State:* self-checks passed on the laptop; no experiment has run.
### Trial (2026-12-27 12:35; 2 sets of each kind, 110 s; `results/ex40try/read40.txt`). No verdict: too few sets
| | AHEAD | ONCE (Abstractor) | PLAIN (new luck only) | SMOOTH |
|---|---|---|---|---|
| fit of the fast states, seven kinds, mean gain of AHEAD over it | | -.234 | -.228 | +.005 |
| both levels found, of 14 | 4 | 12 | 11 | 0 |
| empty sets with invented groups, of 8 | 4 | 5 | **0** | 2 |

The full run would take about 37 minutes.
**What the trial shows about the plan (causes marked * are my reading, not tested)**
1. **The data are too easy.** Abstractor alone reaches .96 on six of seven kinds, so there is almost nothing to gain and A3 can hardly be passed. My mistake in the plan: I chose the distances so that single steps can be told apart, and forgot that Abstractor then needs no time.
2. **AHEAD invents in plain noise** (32 groups in one of two sets). *One direction beat the shuffled copies by chance. After a first false split each half is no longer a bell, so the next splits look real too.
3. **AHEAD cuts wrong at far distances** (`x8`, set 1: fit .52 where Abstractor has 1.00). *Far ahead there are few changes, so chance directions look slow, and the climb splits there first and cannot take it back.
4. **`drift`: nothing found** in both sets. The meaningless slow columns take over, the known weak spot of JEPA (Sobal 2022).
5. **A good sign that was not the question: PLAIN**, Abstractor's way with the luck that keeps memory, invented nothing in 8 empty sets and found almost as much (11 of 14). Abstractor itself invented in 5 of 8 of these time series: its luck test does not know that neighbouring steps are alike. Two sets a kind, so a lead only.

*Advice of the session (LAB-RULES 13G):* do not send the full run of a plan with known faults; learn from it and write one new plan. The owner decides.

**Verdict: NOT PASSED, dropped by the owner after the trial (2026-12-27 12:40).** The full run was never sent, so A1 to A3 were not measured; it counts as a miss. Seen in the trial only (22 sets): AHEAD .23 behind Abstractor on the fast states.

## EX41, a luck test that keeps the memory of a series (planned 2026-12-27 12:40, not sent)
Card [C93](component-research/C93-luck-with-memory.md): sources, kinds, arms, proposed marks B1 to B3. Code: `code/memluck/` (`ex41.py`, `read41.py`) with `code/predict/` and `code/recladder2/`. Development seed 8402.
### What we learned and what it changes
| We learned | Change |
|---|---|
| EX40's data were too easy for any gain | three distances: easy, medium, hard |
| many new parts at once hid the good one | one change only, the luck; no looking ahead |
| a false first split went on and on in noise | the number of invented groups is counted |
| copies fail when a series ends at another height than it began (Schreiber 1999) | own kind `trend`; own kind `bursts` for what is not bell-shaped |

*Predictions:* B1 60%, B2 50%, B3 85%, all three 30%; P1 to P6 in the card.
*Pre-mortem:* the empty kinds are bell-shaped by making, so B1 is not a hard test; real data are rarely so; 19 copies are few.
*Marks:* B1 to B3 agreed by the owner 2026-12-27 12:40, before any run. *State:* trial sent; the full run is asked for again.

### Trial of EX41 (2026-12-27 12:42; 2 sets of each kind, 72 s; `results/ex41try/read41.txt`). No verdict: too few sets
| | ONCE (Abstractor) | BELL | WAVES (candidate) | STEP (rival) |
|---|---|---|---|---|
| invented groups, four deciding kinds, of 8 sets | 6 | 6 | **0** | **0** |
| the same, `trend` and `bursts`, of 4 | 2 | 3 | 0 | 1 |
| fit of the fast states, six kinds | .77 | .79 | .80 | .80 |

1. It runs; the full run would take about 24 minutes.
2. The data are hard enough now: fast states .98 on `easy`, about .6 on `hard`.
3. Abstractor invents in both sets of `memory`, `walk` and `wave`.
4. **A gap in our marks, seen now:** the fit does not punish needless pieces. The true tree has 16 groups; WAVES made 112 and 38 in the two sets of `hard2` and 40 in one of `medium2`, Abstractor 4 to 14. Part of its better fit may be paid with too many pieces. The marks stay as they are. The reader now also prints the number of groups (true: 16), described only; **this must be settled before anything goes into the library.**
5. P4 (invents in `trend`) looks wrong so far.

### Result of EX41 (sent 12:45, read 2026-12-27 13:12; 480 sets, seed 8402, 26 min; `results/ex41/read41.txt`; counted again with other code: the same)
Sets of 40 without groups in which groups were invented:
| | ONCE (Abstractor) | BELL | WAVES (candidate) | STEP (rival) |
|---|---|---|---|---|
| `white` | 0 | 0 | 3 | 0 |
| `memory` | 17 | 17 | **5** | 1 |
| `walk` | **40** | 40 | **20** | 7 |
| `wave` | **39** | 37 | 2 | 28 |
| `trend` (described) | 37 | 33 | 1 | 9 |
| `bursts` (described) | 0 | 10 | 4 | 2 |

| Mark | Result |
|---|---|
| **B1** at most 4 of 40 in each of the four kinds | **NOT PASSED** (`memory` 5, `walk` 20) |
| **B2** little is lost | **PASSED**, +.003 (-.006 to +.011) |
| **B3** it is needed | **PASSED**, three kinds: 17, 40, 39 |

**So the luck with memory is not adopted.** STEP does not hold either (`walk` 7, `wave` 28).
**What is now known for sure (on these data): Abstractor must not be used on time series as it is.** It invents groups in nearly every random walk, wave and trend.

*Reading; causes marked * are not tested*
1. `walk`: *the copies join the end of the series to its beginning; a walk ends elsewhere than it began (Schreiber 1999). It was in the pre-mortem.
2. `wave`: STEP knows only the step before and cannot copy a rhythm.
3. The two fail in different places: both together invent in 4 of 40 walks, 2 waves, 1 `memory`, 0 `white`. *Seen afterwards, so a lead only, never a pass.*
4. **A false first split runs away:** in `white` two sets got 298 and 310 groups. *After a false cut the halves are no longer bells, so everything after looks real. The same as in EX40.
5. **Too many pieces:** on `hard` 63 and on `hard2` 73 groups where 16 are true, Abstractor 7. The gain in fit there (.63 against .54) is partly paid with pieces.
6. The trial (0 of 8) looked much better than the truth. Two sets a kind show only that a program runs.

*Predictions:* P1 `white` right, `wave` right, `memory` 5 (said 0 to 4) and `walk` 20 (said 0 to 8) wrong; B1 60%: no. P2 B2 50%: passed. P3 85%: right. P4 wrong for `trend` (1) and `bursts` (4). P5 wrong: STEP is worse on `trend`. P6 right.

**Verdict: NOT PASSED** (B1 failed; B2 and B3 passed). The luck with memory is not adopted.

## EX42, two forces in one equation (planned 2026-12-27 13:18, not sent)
Card [C96](component-research/C96-two-forces-one-equation.md): equation, arms, marks E1 to E4 agreed by the owner before any code. Code: `code/twoforces/` (`twoforces.py`, `ex42.py`, `read42.py`) with `code/memluck/`, `code/predict/`, `code/recladder2/`. Development seed 8403; data makers of EX41, unchanged.
### What we learned and what it changes
| We learned | Change |
|---|---|
| copies with memory still let 20 of 40 walks pass (EX41) | no copies; the ties a cut tears apart are counted |
| too many pieces were not in the marks (EX41) | mark E4 |
| the present step alone was too little (EX40) | two past steps |
| a trial with two sets a kind misled us (EX41) | the trial is read for faults and time only |

*Predictions:* E1 50%, E2 45%, E3 75%, E4 60%, all four 15 to 20%; the rest in the card.
*Pre-mortem:* the tree picks the best of many cuts; few items in a part; the tree itself knows no ties; a ratio of two small numbers.
*Choices made in the code, before any run:* the spread is measured along the line between the two middles; the price holds ½ d log₂ n for the place of the new part, as in C95; a step counts only if its past steps lie in the same box; with fewer than 10 such steps (two past steps) or 8 (one) nothing is cut.
*State:* the code gives the hand sums of the cards (2.0 with one force, 3.0 with both, .73 for a bell). No experiment has run.

### Trial of EX42 (2026-12-27 13:21; 2 sets of each kind, 24 s; `results/ex42try/read42.txt`). No verdict: too few sets
| | ONCE (Abstractor) | ONE | **TWO** |
|---|---|---|---|
| invented, four deciding kinds, of 8 | 5 | 2 | **0** |
| invented, `trend` and `bursts`, of 4 | 2 | 2 | **0** |
| real groups: fit of the fast states against Abstractor | | -.28 | **-.34** |
| cuts at all in data with groups, of 12 | 12 | 9 | **8** |

1. It runs; the full run would take about 8 minutes.
2. **It is far too strict.** It invents nothing, and it misses most real groups. E2 has almost no chance. E3 is in doubt too: ONE invents in walks only.
3. **A fault of the plan** (*cause not tested*): a cut is judged alone. The first cut parts one slow group from **two others that stay together**; that second part is loose, so the cut looks poor, though the cuts below it are good. My hand sums had only two groups, so they could not show it.
4. The price for the place of the new part (½ d log₂ n, about 100 bits here) weighs heavily when boxes seldom change.
5. Two of my sums do not carry over: one side gave a wave .6 and a rise .7 here, not 1.2 and 1.0. The tree cuts in 20 columns, not along the best line.
6. **A pattern, seen afterwards:** the height of the first cut under TWO is **.05 to .36 in all 12 empty sets and .47 to 2.03 in all 12 sets with groups.** No overlap. The order of the heights may be right while the line at 1 is wrong. *This is no result:* 24 sets, and after EX41 no good news is read from a trial. Lowering the line to fit these sets would be cheating; a new line must come from the equation or from other data.

**Advice of the session:** do not send the full run of a plan with a known fault (LAB-RULES 13G). It then counts as the third miss in a row: stop and talk (rule 8). The owner decides.

*First thought for that talk, not a plan:* judge a cut together with everything below it: a box stays whole only if **no way of dividing it further** makes the description shorter.

**Correction (2026-12-27 13:59):** point 3 above was a guess and is mostly wrong; cause found by formula: stray names (card C97, section 1).
**Verdict: NOT PASSED, dropped after the trial (2026-12-27 13:59).** The full run was never sent, E1 to E4 were not measured; it counts as a miss, the third in a row. The owner heard the reasons and decided to go on ("do the research and continue the implementation").

## EX43, the ladder both ways (planned 2026-12-27 13:59, not sent)
Card [C97](component-research/C97-the-ladder-both-ways.md): formulas, sources, arms, proposed marks F1 to F4. Code: `code/bothways/` (`bothways.py`, `ex43.py`, `read43.py`) with `code/twoforces/`, `code/memluck/`, `code/predict/`, `code/recladder2/`. Development seed 8404.
### What we learned and what it changes
| We learned | Change |
|---|---|
| 1% stray names halve the height (formula) | stray items are pulled back, the price of a change comes from the bits |
| three parts at once stand higher than the first cut (formula) | a box is judged by its best division into 2 to 9 parts |
| nothing invented in 12 empty sets (EX42, trial) | the line stays at 1 |
| my reason for the miss was a guess | sums first |

*Predictions:* F1 60%, F2 40%, F3 75%, F4 90%, all four 25%.
*Pre-mortem:* pulling back makes tidy blocks out of smooth walks; little data inside a slow state; the start is still Ward.
*Choices made in the code, before any run:* five rounds at most; parts under 6 items go to the nearest other part; the smallest number of parts that pays is taken; a division is judged only with at least 3 (past steps x directions + parts) steps in a row; boxes under 12 items are not divided.
*State:* self-check on one made series: 5% stray names .29, pulled back 3.18.
*2026-12-27 14:05:* the owner said "Yes, send trial": marks F1 to F4 are set as in card C97, before any run. Trial: `levels-dev-ex43-try`, scale .05 (2 sets a kind), seed 8404, read for faults and time only.
*2026-12-27 14:07, trial read (24 sets, 29 s; `results/ex43try/`), no verdict:* all 24 sets and four arms came back, no missing numbers. BOTH and HOLD run in 2 s a set at most. Full run: about 10 minutes. Seen, and only a clue with 2 sets a kind: BOTH invents in none of `white`, `memory`, `walk`, `wave` (ONCE: 0, 0, 2, 2), and in 1 of 2 `bursts` (not in a mark); fit BOTH minus ONCE -.022 (-.065 to +.021), BOTH minus TWO +.259 (+.201 to +.316); groups 4 to 15, never above 16. Too few groups on `hard` and `hard2` (4). Nothing in code or marks is changed after this look.
### Result of EX43 (full run read 2026-12-27 14:19; 480 sets, seed 8404, 599 s; `results/ex43/`)
| Mark | Needed | Got | |
|---|---|---|---|
| F1 | at most 4 of 40 in each of four kinds | **0, 0, 0, 0** (Abstractor: noise 0, slow signals 14, walks 40, waves 39) | **passed** |
| F2 | lower end of BOTH minus ONCE above -.03 | -.027 (**-.036** to -.017) | **NOT PASSED** |
| F3 | at most 24 groups | 9.0 | passed. *Corrected 14:30:* a tree of two-way cuts has 16 true boxes, but BOTH may cut in three at once and then has **12** (3 slow + 9 fast). So 9.0 stands against 12 to 16, not 16. F3 allowed 24, the verdict is the same |
| F4 | BOTH above TWO | +.267 (+.253 to +.281) | passed |

**Verdict: not passed (F2 missed), and nothing goes into the library.** Recounted with other code: the same.
Beside the marks: `trend` 0 of 40 (Abstractor 37), `bursts` 1 of 40 (Abstractor 0). Slow states fit better than Abstractor: +.028 (+.024 to +.032). Fast states, BOTH minus ONCE by kind: medium -.001, hard +.021, easy -.020, easy2 -.038, hard2 -.039, **medium2 -.086**. HOLD alone is .052 below BOTH, so judging by the best division matters too. Time: 755 s against 1393 s of processor time.
*Predictions:* F1 60% came, F2 40% did not, F3 75% and F4 90% came.
*What we learned:* counting integration stops invented groups in time data (0 of 160 in the four kinds; by the rule of three the true rate is under about 2%). The loss sits in the lower level, most where slow states are short (`...2`). *Cause not known.* A lead by rough sum: inside one slow state (400 items, 20 columns, 3 parts) the cost for the place is about 173 of 378 bits, 46% of the boundary cost.
### look43: where are the small groups lost? (planned 2026-12-27 14:30, owner: "Yes, find out")
A look with the labels on the 480 sets of EX43 (seed 8404); no marks, no claim. `code/bothways/look43.py`. Every true slow box is opened with true names, true names pulled back, Ward at the true number, the same pulled back, and `divide()` as in EX43.
| If ... | then the loss is in |
|---|---|
| true names stand below 1 | the equation (names or place too dear, or too little gain) |
| true above 1, Ward pulled back below | the search: a poor start |
| true above 1, true pulled back below | the pulling back |
| all above 1, but fewer parts than true | taking the smallest number that pays |

*Guess before the run:* the equation 45%, the start 35%, the smallest number 15%, pulling back 5%.
*look43, read 2026-12-27 14:25 (`results/look43/`: `read.txt`, `read_b.txt`, `read_c.txt`):* of 720 true slow boxes 315 stand below 1 **even with the true names** (225 of them in `hard`, `hard2`); 1 is lost by the start, 0 by pulling back; 351 are first cut into two instead of three. The place cost (about 173 of 390 bits) is too high: every part paid for the size of the whole box. Paying by its own size (1710.07954) opens .91 instead of .57 of the boxes in `medium2`, and no walk passes 1 (highest .88). An empirical-Bayes price lets 40 of 40 walks in and is dropped. Seen on the sets of EX43, so a clue only.

## EX44, the price of a place (planned 2026-12-27 14:28, not sent)
Card [C99](component-research/C99-the-price-of-a-place.md): formula, sources, arms ONCE, BOTH, OWN, proposed marks G1 to G4, predictions and pre-mortem. Seed 8405. Code: `code/bothways/ex44.py`, `read44.py`; one switch `own` in `bothways.py`. Self-checks pass; the arm BOTH gives the same groups as in EX43 on three replayed sets. Marks wait for the owner.

### What we learned and what it changes
| We learned | Change |
|---|---|
| even the true small groups stood below 1 (look43) | the place of a part is paid by its own size |
| Ward's start and the pulling back lose 1 of 720 boxes | both stay as they are; I137, I139, I140 wait |
| the place cost alone keeps walks out | it is lowered by a derived formula, never dropped |
| 16 true boxes was the wrong count | G3 is 18, stricter than F3 |

*Predictions:* G1 75%, G2 80%, G3 90%, G4 90%, all four 55%.
*Pre-mortem:* a walk may pass 1 (.88 was the highest, smaller boxes not looked at); uneven parts pay less than assumed; `hard` stays weak; repair found on the same makers of data.
*14:29:* the owner said "Yes, send trial": marks G1 to G4 are set as in card C99, before any run. Trial `levels-dev-ex44-try`, scale .05, seed 8405, for faults and time only.
*Trial read 14:30 (24 sets, 41 s; `results/ex44try/`), no verdict:* no faults, no missing numbers; the full run would take about 14 minutes. Seen, only a clue with 2 sets a kind: OWN invents in 0 of 10 sets of the five deciding kinds (Abstractor 7) and in 1 of 2 `bursts`; fast fit OWN minus ONCE +.043 (+.021 to +.064), minus BOTH +.040 (+.008 to +.073); highest first cut of a walk .84. Nothing in code or marks is changed after this look.

### Result of EX44 (full run read 2026-12-27 14:44; 480 sets, seed 8405, 752 s; `results/ex44/`; counted again with other code: the same)
| Mark | Needed | Got | |
|---|---|---|---|
| G1 | at most 4 of 40 in each of five kinds | **0, 0, 0, 0, 0** (Abstractor: noise 0, slow signals 15, walks 40, waves 40, rises 40) | **passed** |
| G2 | lower end of OWN minus ONCE above -.03 | **+.054** (+.045 to +.064) | **passed** |
| G3 | at most 18 boxes | 11.2 (never above 16) | **passed** |
| G4 | OWN above BOTH | +.073 (+.062 to +.084) | **passed** |

**Verdict: passed, all four marks.** The first pass of LOOP-PREDICT. Development data from one family of makers; nothing goes into the library without a test on another kind of data and the owner's yes.
Beside the marks: **`bursts` 9 of 40 invented** (BOTH 2, Abstractor 0): the cheaper place made this worse. Bursts are no bells; the equation assumes bells. Highest first cut: walks .84, rises .82. Slow states +.035 (+.031 to +.039). Fast states against Abstractor by kind: easy +.009, medium +.043, hard +.125, easy2 +.007 (interval touches 0), medium2 +.057, hard2 +.085. Boxes on `hard` and `hard2` 6 to 7 where 12 would be perfect. Processor time 801 s against 1415 s.
*Predictions:* all four came (55%).

## EX45, real movement (planned 2026-12-27 14:48, not sent)
Card [C100](component-research/C100-real-movement.md): data, table, arms ONCE, OWN, KNOWN, BIC, proposed marks R1 to R4. Code: `code/bothways/ex45.py`, `read45.py`; the ladder itself is not changed. Seed 8406. PAMAP2 and MHEALTH are downloaded by Kaggle itself, only after the owner's yes.
### What we learned and what it changes
| We learned | Change |
|---|---|
| EX44 passed on one family of made-up data | recordings of 18 people, nothing re-tuned |
| real people cannot be drawn afresh | the two trial people are left out of the verdict |
| Abstractor finds nothing when one direction holds most of the spread (self-check) | R4 is measured against a rival that is told the true number |

*Predictions:* R1 90%, R2 40%, R3 40%, R4 35%, all four 10%.
*Pre-mortem:* one activity is not one bell and may be cut, which the labels call wrong; many boxes make R2 easy for Abstractor; sitting and standing look alike; 16 people give wide intervals; columns of one body move together.
*State:* self-checks pass on made-up recordings (gaps, windows, labels, all arms). The real files have not been read. Marks wait for the owner.
*14:49:* the owner said "Yes, send trial", asked about the four marks and the download of both data sets by Kaggle: R1 to R4 are set as in card C100. Trial `levels-dev-ex45-try`: person 1 of each set, for faults and time only.
*Trial read 14:51 (2 people, 2 copies, 49 s with the download; `results/ex45try/`), no verdict; these two people are left out of the full run:* both files load, 1,882 and 1,612 rows, 12 activities each, no faults. Full run: a few minutes. Seen, only a clue from two people: OWN fit .78 and .75 (Abstractor .76, .56), agreement .67 and .56 (KNOWN .71, .57; Abstractor .61, .31), 11 and 15 boxes, nothing invented in 2 copies. **The textbook rival BIC agrees better (.99 and .59)** but stands at its limit of 30 groups and finds 19 and 25 groups in the copies without states. First cuts at 1.16 and 1.12, close to the line. Nothing in code or marks is changed after this look.

### Result of EX45 (sent 14:51, read 2026-12-27 14:56; 16 people, 80 copies, seed 8406, 286 s; `results/ex45/`; counted again with other code: the same)
| Mark | Needed | Got | |
|---|---|---|---|
| R1 | at most 8 of 80 copies | **0** (Abstractor 8, BIC 80) | **passed** |
| R2 | fit, lower end of OWN minus ONCE above -.03 | **+.170** (+.089 to +.253); better for 14 of 16 people | **passed** |
| R3 | at most 40 boxes | 14.9 | **passed** |
| R4 | agreement, lower end of OWN minus KNOWN above -.05 | -.065 (**-.140** to -.003) | **NOT PASSED** |

**Verdict: not passed (R4 missed), 3 of 4 marks.** Nothing goes into the library.
| Agreement with the activities (ARI) | Abstractor | OWN | KNOWN (told the number) | BIC |
|---|---|---|---|---|
| MHEALTH, 9 people | .44 | .65 | .77 | .95 |
| PAMAP2, 7 people | .35 | .58 | .57 | .64 |
| all | .40 | .62 | .68 | **.81** |
| groups made in copies without states | 8 of 80 | **0 of 80** | - | 80 of 80, 23 groups each |

*Predictions:* R1 to R3 came, R4 (35%) did not.
*Where it misses, seen afterwards, clues only:* (1) for 5 of 16 people it makes 7 to 10 boxes and stops too early; there it is .18 behind KNOWN, for the other 11 .01. (2) First cuts of people 1.02 to 1.21, of copies at most .43: a wide gap, yet people stand close to the line. (3) BIC is far better at naming. It lets **every group have its own spread**; ours gives all parts one common spread. Lying is tight, running is wide. This is the first suspect, not a proven cause. BIC also stands near its limit of 30 groups and cannot say "nothing here".
Published ARI on PAMAP2 (about .33) is not comparable: other windows and columns, and "other" is not scored here.

## EX46, every part its own spread (planned 2026-12-27 15:00, not sent)
Card [C101](component-research/C101-own-spread.md): formula, price, arms ONCE, OWN, GAIN, WIDE, proposed marks S1 to S4. Code: `code/bothways/ex46.py`, `read46.py`; two switches in `bothways.py`. Seed 8407, made-up data only.
### What we learned and what it changes
| We learned | Change |
|---|---|
| one wide part hides a tight one (.28 instead of .82 bits, formula) | one number a part: how tight it is |
| a mixture that takes columns as independent believes in 3.65 bits where 1 is the limit (formula, 5 columns together) | the common shape of all columns stays in |
| the 16 people of EX45 are seen | made-up data first; new people only after a pass |

*Predictions:* S1 65%, S2 80%, S3 75%, S4 85%, all four 40%.
*Pre-mortem:* blocks of a walk may look tight by chance; Ward cuts the wide part; states that differ only in spread stay unseen; passing on data made to have this fault says nothing about people.
*State:* self-checks pass; the arm OWN gives the groups of EX44 on three replayed sets. One made-up unequal series, self-check only: fit .88 (OWN), .95 (GAIN), .97 (WIDE). Marks wait for the owner.
*15:00:* the owner said "Yes, send trial": marks S1 to S4 are set as in card C101, before any run. Trial `levels-dev-ex46-try`, scale .05, seed 8407, for faults and time only.
*Trial read 15:02 (30 sets, 63 s; `results/ex46try/`), no verdict:* no faults, no missing numbers; the full run would take about 21 minutes. Seen, only a clue with 2 sets a kind: WIDE invents in 0 of 10 sets of the five deciding kinds, in 2 of 2 `bursts` (OWN 1); unequal kinds +.049 against OWN (+.026 to +.072), equal kinds no change; the pulling back does most of it (GAIN alone +.013). **A possible cost, no mark covers it:** slow states of `wide1` and `wide2` fit .96 and .94 with WIDE, 1.00 and .99 with OWN. Nothing in code or marks is changed after this look.

### Result of EX46 (sent 15:05, read 2026-12-27 15:31; 600 sets, seed 8407, 1496 s; `results/ex46/`; counted again with other code: the same)
| Mark | Needed | Got | |
|---|---|---|---|
| S1 | at most 4 of 40 in each of five kinds | **0, 0, 0, 0, 0** (Abstractor 127 of 200) | **passed** |
| S2 | unequal kinds: WIDE above OWN | +.058 (+.048 to +.068) | **passed** |
| S3 | equal kinds: not lower than OWN by more than .02 | -.001 (-.004 to +.002) | **passed** |
| S4 | at most 18 boxes | 12.3 | **passed** |

**Verdict: passed, all four marks.** Made-up data that were built to have this fault; nothing goes into the library.
**Two costs beside the marks:**
1. **The big groups fit worse on unequal data:** slow states WIDE minus OWN -.049 (-.060 to -.038); in 17 of 40 sets of `wide2` and 12 of 40 of `wide1` they fall under .9 (OWN 0 and 1). On equal data no change. It comes from the pulling back: GAIN alone costs nothing there (.000) and still gains +.025 below. *Cause not known.*
2. **`bursts` 25 of 40 invented** (GAIN 30, OWN 6, Abstractor 0), as expected.
Highest first cut of a walk .90, of a rise .87: closer to the line than before.
*Predictions:* all four came (40%).
*The waiter on the laptop broke off once because the internet was gone; the run itself was not touched.*

## EX47, the two forces on news, inside a copy of Sociality's grouping step (planned 2026-12-27 15:17, marks set 15:33)
Card [C102](component-research/C102-two-forces-on-news.md): what is swapped, the equation for words, arms LIVE, BITS, BITS-W, marks N1 to N4. Code: `code/newsbits/`; `events_live.py` is the app's file, unchanged. Seed 8408 (only for dealing words). Tokyo Olympics news, English titles, sorted by people; Kaggle downloads it, as in EX33.
### What we learned and what it changes
| We learned | Change |
|---|---|
| with thousands of word columns a bell-shaped group can never pay for its place (formula) | words are yes or no, own habits for every box |
| a model where words repeat inside a headline joined everything (self-check) | the same |
| the live cut .22 was chosen with labels | the settings are those that make the archive shortest, no labels |

*Predictions:* N1 25%, N2 25%, N3 30%, N4 75%, all four 8%.
*Pre-mortem:* words come in company and are counted as separate news; one theme, one sport on one day; short titles; large events change their words.
*15:33:* the owner said "Yes, run it", asked about the four marks and the run. No trial on the real data; the program ran through on made-up titles.

### Result of EX47 (read 2026-12-27 15:34; 4,009 headlines, 729 events, 36 s; `results/ex47/`; counted again with plain counters: the same)
| Mark | Needed | Got | |
|---|---|---|---|
| N1 | F1 above LIVE, whole interval | -.115 (-.161 to -.068) | **NOT PASSED** |
| N2 | the same without the largest event | -.117 (-.168 to -.061) | **NOT PASSED** |
| N3 | precision at least .80 | **.904** | **passed** |
| N4 | words dealt out: one whole or at most 5% | one whole, 3 of 3 | **passed** |

**Verdict: not passed, 2 of 4 marks.** Sociality keeps its own decision; the live app was never touched.
| | precision | recall | F1 | B-cubed | boxes without a wrong article | words dealt out: articles in invented events |
|---|---|---|---|---|---|---|
| LIVE | .814 | .308 | **.447** | **.761** | 76% | 22% to 23% |
| BITS | **.904** | .204 | .333 | .731 | **87%** | **0%, one whole** |
| BITS-W, no times | .918 | .190 | .315 | .719 | 89% | - |

LIVE gives .447 where EX33 had .448: the copy works like the app's way there.
*What it means:* the equation is **too careful**. It cuts large events: of the pairs of events with 30 and more articles it finds 11% (LIVE 22%), of events with 2 or 3 articles 80% (LIVE 83%).
*Is it only a stricter cut?* Nearly. The live tree cut at .36 gives precision .886, recall .209, F1 .338 (seen with the labels, described only). So the decision in bits is about as good as a cut at .36, **no better**; but it found its place without labels.
*Clues, not causes:* the gap in time stands at 12 hours, the smallest value offered; large events change their words from day to day, and each box holds one set of habits; words in company are counted as separate news.
*Predictions:* N4 came; N1 and N2 (25%) did not; N3 (30%) came.
### look46: why do the big groups lose? (planned 2026-12-27 15:37, owner: "Time data first")
A look with the labels on sets of EX46 (seed 8407); no marks. `code/bothways/look46.py`. Top of the ladder, 2 to 9 parts, names pulled back with a common or with own spreads: bits saved, share of the slow states torn, and who is misplaced (tight, middle, wide states).
*Guess before the run:* at the top a part that still holds several states looks wide, so items of wide states are drawn into the widest part, whichever slow state they belong to (65%). Then the common way should save more bits at the top than the own way, and "take the shorter of the two" would repair it (50%).
*look46, read 2026-12-27 15:43 (`results/look46/read.txt`):* the guess came. With own spreads the misplaced items are almost only those of wide states (3,921 of 4,412 in `wide1`, 3,589 of 3,827 in `wide2`): high up a part holds several states, looks wide and draws them in. The common way saves more bits there (376 against 296, 514 against 371). Taking the shorter of the two tears no set by more than a tenth (own way: 6 and 8 of 40), and divides no walk (highest .92). Seen sets, a clue only.

## EX48, the shorter of two ways (planned 2026-12-27 15:45, not sent)
Card [C103](component-research/C103-the-shorter-of-two.md): cause, repair, arms ONCE, OWN, WIDE, BEST, proposed marks T1 to T4. Code: `code/bothways/ex48.py`, `read48.py`; one more choice in `bothways.py`. Seed 8409. Checked against [survey 15](survey-15-why-big-groups-break.md): the plan stays.
### What we learned and what it changes
| We learned | Change |
|---|---|
| a mixture of groups looks like one wide group | own spreads must earn their place at every cut: both ways are tried, the shorter description wins |
| the marks of EX46 did not watch the big groups | T2 does |

*Predictions:* T1 90%, T2 80%, T3 90%, T4 90%, all four 65%.
*Pre-mortem:* two tries give luck one more chance (highest walk .92); a wrong way may be shorter by chance in small boxes; the first number of parts that pays is still taken.
*State:* self-checks pass; the arms OWN and WIDE give the groups of EX46 on replayed sets. One made-up unequal series, self-check only: big groups .000 against OWN (WIDE -.095), small ones +.037. Marks wait for the owner.
*15:52:* the owner said "Yes, send trial": marks T1 to T4 are set as in card C103, before any run. Trial `levels-dev-ex48-try`, scale .05, seed 8409, for faults and time only.
*Trial read 15:55 (30 sets, 83 s; `results/ex48try/`), no verdict:* no faults, no missing numbers; the full run would take about 28 minutes. Seen, only a clue with 2 sets a kind: BEST invents in 0 of 10 sets of the five deciding kinds, 1 of 2 `bursts`; unequal kinds: big groups -.001 against OWN (WIDE -.023), small ones +.029 (+.009 to +.049; WIDE +.039, so a part of its gain is given back); equal kinds .000. Highest first cut .79. BEST takes twice the time of OWN. Nothing in code or marks is changed after this look.

### Result of EX48 (sent 15:55, read 2026-12-27 16:23; 600 sets, seed 8409, 1533 s; `results/ex48/`; counted again with other code: the same)
| Mark | Needed | Got | |
|---|---|---|---|
| T1 | at most 4 of 40 in each of five kinds | **0, 0, 0, 0, 0** (Abstractor 128 of 200) | **passed** |
| T2 | big groups, unequal kinds: not lower than OWN by more than .01 | +.001 (-.002 to +.003) | **passed** |
| T3 | small groups, unequal kinds: above OWN | +.052 (+.043 to +.061) | **passed** |
| T4 | equal kinds: neither lower by more than .02 | big .000, small -.001 (-.002 to .000) | **passed** |

**Verdict: passed, all four marks.** The loss of the big groups in EX46 (-.046 again here for WIDE) is gone, the gain for the small ones stays. Made-up data; not in the library.
Beside the marks: **`bursts` 36 of 40 invented** (OWN 5, Abstractor 0): the clearest weakness, and growing with every step of this repair. Highest first cut of a walk .89, of a rise .87. Twice the time of OWN.
*Predictions:* all four came (65%).

## EX49, the first moment after a gap (planned 2026-12-27 16:33, not sent)
Card [C106](component-research/C106-the-first-moment-after-a-gap.md): the blind spot by calculation, the repair, arms ONCE, BEST, ENTRY, proposed marks W1 to W4. Code: `code/bothways/ex49.py`, `read49.py`; one switch `entry` in `bothways.py`. Seed 8412, made-up data.
### What we learned and what it changes
| We learned | Change |
|---|---|
| two plain states that never follow each other stay glued (.89), because the first moment after a gap was not counted | it is counted (1.30) |
| found while building the test on new people | that test becomes EX50 and waits ([C105](component-research/C105-new-people-and-the-real-rival.md)); no plan with a known fault is sent (13G) |

*Predictions:* W1 75%, W2 60%, W3 90%, W4 85%, all four 35%.
*Pre-mortem:* visits of a drifting state sit at different heights and may look like groups; the spread at first moments comes from all items; close states may stay glued all the same.
*State:* self-checks pass; without the switch the ladder gives the groups of EX48 on four replayed sets. EX50 is written and its checks pass too; the marks of EX50 (V1 to V4) wait until EX49 is read.
*16:35:* the owner said "Yes, send trial": marks W1 to W4 are set as in card C106, before any run. Trial `levels-dev-ex49-try`, scale .05, seed 8412, for faults and time only.
*Trial read 16:38 (38 sets, 98 s; `results/ex49try/`), no verdict:* no faults, no missing numbers; the full run would take about 33 minutes. Seen, only a clue with 2 sets a kind: nothing invented in the five kinds and in `drift`; **on the three `once` kinds the repair changes nothing at all (.000, BEST already 1.00, .94, .94)**; older kinds +.003 (-.005 to +.011). **A fault of the plan:** the `once` data do not contain the trouble they were made for, so W2 can hardly be reached. The marks do not move.
*17:03:* the owner closes the session; no full run. By calculation, for states 6 spreads apart, the first moments add little, and only for short visits (10 to 40 steps: .36 to .47, .60 to .65). **For states very far apart they do matter:** in the plain example of card C106 (60 steps a visit) .89 against 1.30. The `once` data held no such case, so the blind spot is real and stays open; what is not shown is that it matters often.
**Verdict: dropped after its trial, counts as not passed.** The ladder of EX48 stays; the blind spot is named in the library's README.

## EX51, pull stray articles back (planned 2026-12-27 17:24, marks set 17:26, not sent)
Card [C107](component-research/C107-pull-stray-articles-back.md): causes, step, arms LIVE, PULL, ALONE, LOOSE, PERFECT, marks Q1 to Q5, what building it changed. Seed 8414. Olympics news, known to us: a development result. No trial on the real data.
*Predictions:* Q1 35%, Q2 45%, Q3 45%, Q4 55%, Q5 75%, all five 15%.
### What we learned and what it changes
| We learned | Change |
|---|---|
| a perfect second look at near misses gains little (17% to 12%) | not near stories are joined, stray articles are moved |
| 29% of the torn articles sit in a wrong story; average linkage never takes a join back | articles may leave and go home |
| EX47: fining every word left out is too careful | the gain asks only about the words that are there |
| look85, 1607.05142: names alone do not help | all words, weighed by how rare they are |
| look102: a judge taught with labels lost | nothing is taught; L is fitted without labels |

*Pre-mortem:* true partners that share no rare word; athletes shared by several events pull wrongly; large stories attract; an event that sits whole in a wrong story has no home.

### Result of EX51 (sent 17:35, read 17:44; 4,009 headlines, 729 events, 5 minutes; `results/ex51/`)
| Mark | Needed | Got | |
|---|---|---|---|
| Q1 | torn events of 2 to 5: at most 20% | 24.8% (LIVE 23.8%) | **NOT PASSED** |
| Q2 | F1 above LIVE, whole interval | +.004 (-.003 to +.014) | **NOT PASSED** |
| Q3 | B-cubed above LOOSE, whole interval | .000 (-.004 to +.004) | **NOT PASSED** |
| Q4 | mixed stories at most 25% | 24.0% | **passed** |
| Q5 | moved by luck at most 5% | 0.5% | **passed** |

**Verdict: not passed, 2 of 5 marks.** The app keeps its way; it was never touched.
*Why (`why.txt`, labels used):* **single articles that found a story: 20 right, 24 wrong.** The gain in bits of a few headline words cannot tell the own event from a like one. Of 784 articles that do not sit with their event 44 were repaired, 74 others were spoiled, 52 of them by leaving a right story to stand alone.
*PERFECT* reaches .980: nearly every stray shares at least one word with its home. The word is there; which word counts, the headline does not say.
*Also:* 92% of all missing pairs belong to events of 20 and more articles, 1% to events of 2 to 5. F1 over pairs hardly sees small events; Q1 does.
*Predictions:* Q4 (55%) and Q5 (75%) came; Q1 (35%), Q2 and Q3 (45%) did not. Pre-mortem point 2, like events pull wrongly, fits.

## EX52, more than the headline (planned 2026-12-27 18:01, marks set 18:22, not sent)
Card [C108](component-research/C108-more-than-the-headline.md): the gap, sets, arms HEAD, OPEN, SOME, DEALT, SAME, ALSO, FULL, marks R1 to R5. Seed 8415. Gun Violence Corpus and the news stream, both known to us: a development result.
### What we learned and what it changes
| We learned | Change |
|---|---|
| EX51: headline words join 20 right, 24 wrong | more input, not another rule on headlines |
| look100: openings help, labels by an AI | the same question on news sorted by people |
| our archive will never have all openings | SOME: 60% have one, a mark of its own |
| a looser line alone changes F1 | SAME: headlines with as many stories |

*Predictions:* R1 65%, R2 65%, R3 65%, R4 55%, R5 60%, all five 25%.
*Pre-mortem:* reports days apart fade away whatever the text; articles with and without openings look less alike; one agency text in different reports; .22 too strict for longer text.

### Result of EX52 (sent 18:25, done 18:27, read 18:46; 510 and 8,065 articles, 111 s; `results/ex52/`)
| Mark | Needed | Got | |
|---|---|---|---|
| R1 | gun news, F1 of OPEN above HEAD and SAME | lower ends -.004 and -.021 | **NOT PASSED** |
| R2 | torn events at most .80 of HEAD | .98 (74.5% against 76.0%) | **NOT PASSED** |
| R3 | precision at most .05 lower | +.031, +.079 | **passed** |
| R4 | stream, B-cubed above HEAD | +.025 (+.014 to +.035) | **passed** |
| R5 | SOME not worse, lower end above -.02 | -.019, -.006, -.000, -.002 | **passed,** the first one narrowly |

**Verdict: not passed, 3 of 5 marks.** An opening in **one** of the three comparisons, as the app is built, helps a little at most.
**Described, no mark: ALSO, the opening in all three comparisons:**
| | gun news | stream |
|---|---|---|
| F1 HEAD, OPEN, **ALSO**, FULL | .429, .462, **.571**, .653 | .369, .400, **.508**, .553 |
| ALSO minus HEAD | +.142 (+.079 to +.205) | +.140 (+.060 to +.221) |
| ALSO minus SAME | +.119 (+.057 to +.180) | +.117 (+.040 to +.202) |
| torn events of 2 to 5 | 76% to 66.5% | 89% to 79% (28 events or fewer) |
| precision | .899 to .966 | .731 to .813 |
| pairs of one day found | 59% to 85% | 34% to 53% |

Found on the data itself, after the marks: **a lead, not a result.** It must hold on stories not looked at.
*Time (`why.txt`):* of true pairs three and more days apart no way finds any; in the gun news they are 30% of all pairs. No text mends that: there the 48 hours are the wall.
*Predictions:* R3, R4 and R5 came; R1 and R2 (65% each) did not. *Pre-mortem:* reports days apart: right.
