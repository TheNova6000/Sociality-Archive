# C38. The judge rebuilt from everything learned (plan for EX18)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-23 after the owner's remark that the feedback loop was broken: results were written down, but the next experiment stayed as listed. **This card collects every learning since EX14 and says what each one changes.** Not a plan yet: it waits for EX17's small test, look59 and look63.

## 1. What we learned, and what it changes
| Learned | From | Changes in the system |
|---|---|---|
| A separate cut-off for "one group or several" does not carry over to unseen kinds (.826 against .852) | EX15 | no gate; everything stays in the judge |
| Practice on tables helps unseen tables (+.061) but costs shapes (-.012): single groups with long tails get split (`tails` -.073), and `many` -.053 | EX16, failed | **repair, do not drop:** tables stay in practice, together with new single groups with tails and skew, and sets with many groups. Leaving out `tails` must also leave out its new look-alikes |
| Leaving out rings, curves and warp together: rings .334; rings alone .620 (judges of different size) | look61 | more kinds of thin shapes in practice |
| The wrong number of groups explains about 60% of what the judge loses; an answer with the right number was in the list each time | look60, look61 | the judge must see the whole list and the number of groups in it, not one answer at a time |
| No simple rule beats the judge; plain agreement has too many groups on 81% of sets, one vote per kind of method 32% | look58 | no rule replaces the judge |
| Correcting scores for their noise changes nothing (tables: 0 to +.005; rings, gauss, tails: worse) although spread and error go together (r .4 to .6) | look62; Coey and Hung 2210.03905 | dropped |
| Whether an answer comes back when the data is drawn again: +.015 against shuffled columns (+.004 to +.027), all 900 sets; tables +.023; fewer wrong "one group"; "too many groups" unchanged; rings and curves not helped | EX17 small test | **in**, as one part; the plan needs something else against too many groups |
| Expected agreement weighted by the judge: no form of eight gains; main form -.007 (-.023 to +.008), best +.002 | look59, 423 fresh sets | dropped; the top score stays the way to pick |
| A second judge that sees the scores of all answers and guesses the number: **no gain**. Rings, gauss, tails (450 sets) -.018 (-.036 to -.002), with the guess -.013 (-.031 to +.006); tables (750 sets) -.003 (-.011 to +.004), with the guess -.002 (-.009 to +.005). Keeping only answers near the guessed number: tables +.021 (-.001 to +.043), but shapes -.137. The guessed number is right no more often than today's pick (tables 31% against 33%, shapes 32% against 51%) | look63, one forest seed, small judges | **dropped in this form:** the first judge's own scores hold no new information about the number. A guess of the number needs **new measures** (order of merges in the trees, Zalay 2020) or better practice data |
| Zalay's order of merges, with a forest: **does not carry over to our sets.** Number right for kinds never seen: order alone 15% (tables) and 13% (rings, gauss, tails); all measures together 36% and 27%; today's pick 33% and 51%. Given to the judge: tables -.014 (-.026 to -.003), shapes +.002 (-.007 to +.011) | look64, 2,250 sets made again from their seeds, small judges, one forest seed. Not a copy of the paper: a forest in place of its network, a coarser picture (15 by 15), and shapes beside round groups | **dropped (I62).** Second guess of the number that fails as an extra column (look63, look64). A guess learned on known kinds is wrong on new kinds; the next try must **test each answer against data drawn from it** (I63, I64), which needs no learning |
| Smallest number of groups that could have made the data, untrained | look65, 160 sets | as a rule on its own: no (not shown better than BIC). As **a measure for the judge**: candidate for EX18's small test, with a shuffled control, on fresh sets (hint on tables: rule .589 and .639, judge .564 and .445) |
| New kinds of answers raise the best possible AR by at most .005 | look53, look54 | not now |

## 2. Papers read for this (2026-12-23 21:08 to 21:12)
| Source | What it says | For us | Read |
|---|---|---|---|
| Zalay 2020, PLoS ONE 0227788, number of groups learned from merge trees | a small network, trained only on 3,800 made-up Gaussian sets, reads the order of merges in a tree (complete or Ward) as a picture and gives the number. Best on image and text sets against gap, silhouette and others; iris, wine, glass, spam right "within rounding" by its author. Merge **distances** alone did not carry over, merge **order** did | supports learning the number from the whole tree on made-up data; the order of merges is a new measure we do not have | [passages] |
| Cluster-PFN, arXiv 2510.24318 | trained on made-up data, right number on 64% (2 columns, easy) against 42% for BIC; weaker on real gene data, perhaps because the practice data did not fit | learning the number beats formulas **on data like the practice data** | [passages] |
| O'Prior, arXiv 2605.18971, which made-up data to practise on | variety of mechanisms gives the largest gain (F1 .556 to .615), then strong realism such as long tails and skew (.614); all together is not better than the best single | supports more kinds of practice data, and long tails among them; classification, no significance tests | [passages] |
| HAWKS, arXiv 2102.06940 | evolves sets on which one method beats another | later: make practice sets where our judge fails. Only Gaussian groups as published | [passages] |
| Coey and Hung, arXiv 2210.03905 | pulling scores to the middle changes a choice only if some are noisier than others | tested in look62: no gain | [passages] |
| Meta-learning to cluster, arXiv 1910.14134 | learned on made-up data: iris error .09 against .19; with the number not told only .53 against .54 | weak support | [passages] |

| **Hennig & Coretto, adequacy, arXiv 2009.00921** | for each number of groups: draw new data from the fitted answer, group it again, and ask whether the real groups look worse than the drawn ones. **Take the smallest number that passes** (30 to 100 draws each). Mean AR on made-up data with one far point .967 against .632 for BIC in mclust; with long tails .833 against .654; not always best, too few groups on mixed shapes | a new kind of measure: "could this answer have produced this data?". It punishes too few groups, and "smallest that passes" stops too many, which is our largest loss. Costly; built for round groups with noise, lopsided groups can be called noise. The authors say they kept data sets where it works well | [passages, by a reading tool] |
| **Hennig & Lin 2015, arXiv 1502.02574** | compares an index at each number of groups with data that has **no groups but the same skewed columns and the same correlations** | the luck model of v1.3 (copula) already does the drawing part; new for us: use it on the whole curve, against splitting one skewed group (EX16's `tails` failure) | [passages, by a reading tool] |
| PoAC, arXiv 2409.16218 | the design closest to ours: a random forest predicts AR from measures, trained on 6,130 made-up sets. Made-up test sets .70 (ML2DAC .67, not a clear difference); **22 real sets .22** (ML2DAC up to .27). Measures of the data beside the indexes: .57 to .70 | same wall as ours: good on made-up data, weak on real data. Measures of the whole set matter. Never "one group" | [passages, by a reading tool] |
| Explaining AutoClustering, arXiv 2602.18348 | in 22 such systems a few measures do nearly all the work; 10 of 39 keep most of it (error of the forest .0735 to .0825) | fewer measures may do; speaks against adding many columns, like EX17's blank test | [passages, by a reading tool] |
| ClustRecNet, arXiv 2509.25289 | 34,000 made-up sets, a network picks the method; the number of groups is told, or taken from silhouette; real sets AR .23 | the number is left unsolved there too | [passages, by a reading tool] |

**What this adds up to (session's reading, 21:34).** Published systems of our kind reach about .22 to .27 AR on their real sets (other sets than ours, so not a comparison of scores). None found solves the number of groups on real data. Two ideas are new for us: *smallest number that passes* (adequacy), and comparing the whole curve with *one skewed group*.

*Not found:* a learned judge for clusterings that scores the list as a whole; searched by web search only (Firecrawl was not connected).

## 3. Plan
**Overview (details and predictions: section 6). Draft, 21:55. Not opened; waits for look59, then goes to the owner before anything runs.**

*One question:* which repairs, added one at a time, make the judge choose better on kinds it never saw?

| Step | Judge gets | Repairs which loss |
|---|---|---|
| A | today's judge (83 measures, practice on shapes) | the one to beat |
| B | A + EX17's seven columns | wrong "one group" on tables |
| C | B + "smallest number of groups that could have made the data" (*round* of look65): the number, and how far each answer is from it | too many groups; wrong number on tables |
| D | C + practice on made-up tables | tables (EX16: +.061) |
| E | D + new practice kinds: **single groups with long or lopsided tails**, thin shapes, many small groups | the harm EX16 did (tails, many), rings and curves |

- **Control:** C also with its new columns shuffled. (B has had its control in EX17.)
- **Sets:** fresh seed for testing. When a kind is left out, its look-alikes among the new kinds are left out too (`tails` with the new long-tailed singles; rings and curves with the new thin shapes).
- **Small test first,** all steps on the same sets; only steps that help go into one long run.
- **Threshold,** to be fixed in the log before the run; proposal: tables at least +.04, shapes not worse than -.01, interval of the whole above 0, all against A.
- **To settle before opening:** cost of *round* (about 2 to 5 s per set on the laptop, 12 groups at most; `many` needs more), and how to make the new practice kinds without copying the kinds we test on.

## 4. Quick look at adequacy (`look65.py`, idea I63), written 21:36 before the run
**Not the same as EX8 / C24:** that judge tested splits on the neighbour graph and never drew data. Here each number of groups is tested against data drawn from its own answer and fitted again.

**Cheap form.** Gaussian groups only. For k = 1, 2, ...: how much does one more group improve the fit, on the real data and on 10 drawn sets? Stop at the first k where the real gain is within mean + 2 sd of the drawn ones. *round* draws Gaussian groups; *skew* keeps each group's lean and tails (Tukey's g and h, always one hump). Own simplification: gain from k to k + 1 (as in arXiv 2309.08468, seen as a search summary) in place of Hennig and Coretto's shape measure. At most 500 points, 8 directions, 12 groups.

**Data:** 10 sets each of bent, overlap, long, skewed, steps (EX16) and gauss, tails, many (EX15); all used before. No rings or curves: Gaussian groups cannot make them.

| | Prediction |
|---|---|
| G1 | *skew* has the number right more often than BIC with the same fits, all 80 sets |
| G2 | *skew* finds fewer groups than *round* on `tails` and `skewed` |
| G3 | mean AR of *skew* minus BIC at least +.03 |
| G4 | *skew* is worst on `many` (stops too early) |

**Go on** (as a column for the judge, with a shuffled control) only if G1 and G3 hold. **Pre-mortem:** 10 draws make a rough bar; a test at every k stops early when groups overlap (too few groups); keeping the lean of a wrongly joined group hides that it is two; Gaussian fits start from one place only.

**Result, 21:38 (80 sets):** number right: round 38%, skew 35%, BIC 31%. Mean AR: round .582, skew .445, BIC .594 (best number .850). Skew minus BIC -.148 (-.265 to -.023), round minus BIC -.011 (-.105 to +.084). G1 held (barely), G2 held, **G3 failed, G4 failed** (`tails` .24 is worse than `many` .32). **Not carried on in this form.**
**Cause:** it stops too early. Skew finds too few groups on 62% of the sets; `many` 2.1 groups in place of 22. With many groups, *one* more hardly helps, so the first question is already answered "enough". That is our own simplification, not the paper's (which asks whether the groups look wrong at all). On `skewed` skew is ahead (.63 against .43).

**One repair, written 21:38 before its run:** at each k also ask whether **twice** as many groups (k to 2k) improve the fit more than in drawn data; go on if either does. Sets 10 to 19 of each kind, not used in this look so far.
| | Prediction |
|---|---|
| G5 | too few groups on fewer sets than before, for both |
| G6 | *round* minus BIC at least +.03 AR, interval above 0 |
| G7 | *skew* on `skewed` stays above BIC |

Go on only if G6 holds for *round* or *skew*. No third try of this form.

**Result, 21:42 (80 other sets):** number right: round 42%, skew 38%, BIC 40%. Mean AR: round .701, skew .546, BIC .654. **G5 held** (too few groups: round 31%, skew 54%; other sets than before, so a rough comparison). **G6 failed:** round minus BIC +.047 (-.027 to +.122), interval holds 0; skew -.108. **G7** .53 against .52 on ten sets: says nothing. **By the rule set before, the rule on its own is not carried on, and there is no third try.** *Skew* is dropped: keeping the lean of wrongly joined groups hides that they are several, as feared in the pre-mortem.

**Asked after the result, so a hint and not a finding (`look65b.py`):** the same sets under our own judge (practised on shapes, not on that kind).
| Sets | Rule *round* | Our judge | Difference | The better of the two, picked with labels |
|---|---|---|---|---|
| tables, first try, 50 | .589 | .564 | +.025 (-.113 to +.157) | .744 |
| tables, repaired, 50 | .639 | .445 | +.194 (+.083 to +.298) | .692 |
| shapes (gauss, tails, many), first, 30 | .571 | .943 | -.372 (-.500 to -.250) | .944 |
| shapes, repaired, 30 | .804 | .955 | -.151 (-.237 to -.083) | .960 |

The rule needs no practice, and on tables it errs on other sets than the judge does. Comparing with BIC was the wrong bar to set: what matters is what it adds **to the judge**. That must be tested as a new question on fresh sets. The two rows of tables differ much (+.025, +.194): 50 sets are few.

## 5. Quick look at steps B and D together (`look67.py`), written 21:56 before the run
EX17's 900 saved sets, small judges, nothing sent. A = today's judge; B = A + EX17's columns; D0 = A + practice on tables; D = both.
| | Prediction |
|---|---|
| H1 | D is at least +.05 over A on unseen tables |
| H2 | D0 harms unseen shapes (below A), as in EX16 |
| H3 | D harms shapes less than D0 does |
| H4 | the share of single groups that are split is higher with D0 than with A, on shapes |

If H3 fails, step E (new practice kinds) has to carry the repair alone. **Pre-mortem:** 60 trees on half of the rows, two shapes left out at a time, one forest seed: small differences mean nothing.

**Result, read 22:10** (900 sets seen before, small judges, one forest seed; logs in `results/ex/look67/`):
| Judge | Tables (300) | Against A | Shapes (600) | Against A | Single groups split, shapes |
|---|---|---|---|---|---|
| A, today | .524 | | .819 | | 7% |
| B, + EX17's columns | .572 | +.048 (+.028 to +.071) | .824 | +.005 (-.006 to +.016) | 5% |
| D0, + tables in practice | .627 | +.103 (+.074 to +.134) | .810 | -.009 (-.023 to +.005) | 10% |
| **D, both** | **.634** | **+.110 (+.073 to +.145)** | .815 | -.004 (-.019 to +.011) | 10% |

- **H1 held** (+.110, more than the +.05 asked). **H2:** below A as predicted, but the interval holds 0. **H3:** smaller harm with D (-.004 against -.009), not shown (D minus D0 +.005, -.008 to +.018). **H4 held** (10% against 7%, few sets).
- **Most of the gain on tables comes from practice on tables;** EX17's columns add little on top of it (+.007, -.017 to +.030). On their own they do help.
- **The harm left is where EX16 had it:** `tails` .96 to .89. That is what step E's `lone` sets are for. Single groups among tables are also split more often (17% to 26%).
- Best possible on tables .878, on shapes .951: the way is still long.

**Step E's practice kinds are written** (`worlds4.py`: lone, thin, swarm; self-check passes, groups can be told apart: AR .99 for a classifier told the labels). The kinds they resemble are not tested by a judge that practised on them: `tails` and `skewed` with lone; `rings`, `curves`, `scene` with thin; `many` with swarm. **Open problem:** then the harm on `tails` cannot be measured with `lone` in practice. Way out: a new test kind with single groups of another making, written before the run.

## 6. Parts ready, and the plan of the small test (written 22:20; shown to the owner before anything is sent)
**Parts.**
- *Test kind for single long-tailed groups:* `worlds5.py`, `drops`, five humps made in other ways than `lone`; self-check: never more than one hump on an axis. For testing only.
- *Step C:* `adequate.py`, *round* in its repaired form, up to 42 groups. Timing, 28 sets under the guard: .1 to 45 s, 9 s on average, at most 165 MB. Found against true: many 20/19, 29/30, 35/31, 42/45; gauss 8/8, 5/6, 3/5, 1/1; overlap 5/7, 1/2, 4/4, 2/2; **rings and scenes wrong** (11/3, 17/4, 29/5), as expected: it knows round groups only. The judge has to learn when to trust it. 4 sets per kind: a look, no figure to quote.

**Small test, two notebooks.** 900 known sets (EX17's; their 90 measures are saved) + 60 new `drops` for testing + 3 x 60 new practice sets (lone, thin, swarm). Judges A, B, C, C shuffled, D, E on the same sets; 100 trees each. Left out: tables one kind at a time, shapes two at a time, each with its look-alikes among the new kinds. Notebook 1 tests shapes, notebook 2 tables and drops. Expected 1 1/2 to 2 1/2 h, **to be timed before sending**.

| | Prediction |
|---|---|
| J1 | D minus A on tables +.07 to +.14 |
| J2 | C minus C shuffled above 0 on all sets together, most on `many`, `gauss`, tables; nothing on rings and curves |
| J3 | D is worse than A on `drops` (splits single groups); E brings back at least half of that |
| J4 | E minus A on shapes between -.01 and +.02 |
| J5 | "too many groups" costs less with C than with B |

**What goes on to the long run on fresh sets:** B and D unless they turn out harmful (interval against A below 0 on all sets); C if J2 holds; E if it is better than D on `drops` and not more than .01 below D elsewhere. **Threshold of the long run** (proposal, may be changed by the owner before it is sent): tables at least +.04, shapes not below -.01, `drops` not below -.01, all sets together above 0 with their interval, all against A.

**Pre-mortem.** The 900 sets have been used three times: gains look too good, hence fresh sets in the long run. Six judges, one forest seed: luck of about .01. C may make the judge trust round groups on curves. E's practice sets make up only 180 of about 1,000: a null result may mean "too few". Practice kinds were made by the same hand as the test kinds.

**Nothing is waiting any more (22:21):** look59 is read, no gain, not part of the plan.

## 7. Look at idea I65: how much of the data stands above a group's border (plan written 2026-12-23 22:44, before the run; `code/ex/look68.py`; explains, claims nothing)
| Source | What it adds | Read |
|---|---|---|
| Wang and Hu, arXiv 2609.01958, *Merging Modal Clusters via Significance Assessment* | A group's significance = mean over the data of log(density / density cut off at the group's border); n times it is a likelihood ratio. Joins the least significant group first. Three rings ARI 1.000 (DBSCAN .723), wireless .922 (k-means .816), olive oil 1.000. **No rule for where to stop**; needs a density, weak in many dimensions | [passages] |
| TabClustPFN, arXiv 2601.21656, table 7 | Practice on one kind of made-up data gives .227 or .341 on real sets, on both .385 | [passages] |
| TabK, arXiv 2611.28335 | Leaving one of five kinds out of practice raises the error in the number of groups from 1.04 to 1.70 to 3.56 | [passages] |

*For us:* our border measure (`dip`) compares heights only; this one also counts how many points stand above the border, so a needless cut through one hump gets a weight near 0. The two other papers support steps D and E.
*Design:* the 900 known sets, judges BD, S (BD + four columns: smallest weight, smallest and middle weight per point, share of groups below 5) and N (the four columns shuffled inside each set). Left out as in EX18. 100 trees.
- **W1.** S minus N above 0 on all sets, with its interval.
- **W2.** "Too many groups" costs less with S than with BD and N.
- **W3.** Single groups are split less often with S than with N.
- **W4.** No gain on rings (density in thin shapes is hard to estimate).

**Result, fetched 2026-12-23 23:45** (900 sets, no errors, all answers made again): S minus N **.000 (-.007 to +.007)**; S minus BD -.004 (-.011 to +.003); shapes -.007 (-.015 to +.002), tables +.002 (-.011 to +.015), against BD. Loss by too many groups .098 for all three; single groups split 13%, 13%, 14%.
**W1, W2, W3 failed. W4 held** (no gain on rings). The measure works on a simple example (6.97 for a true cut, 0 for a needless one) but tells the judge nothing it did not already have. **I65 is dropped.** With EX17's columns this is the second border or stability measure that leaves "too many groups" where it was: another measure of the same answers is not the way.

*Goes on if* W1 holds: as one more column block in the next plan, not in EX18's running test. *Pre-mortem:* the forest may already read it from `dip_min` and `small`; density from 10 neighbours is noisy above about 10 features; the sets are used for the fourth time. A trial on 75 sets with 10 trees was run for timing only and is not counted.

## 8. Look at idea I66: let a long-tailed group explain itself (plan written 2026-12-23 23:51, before the run; `code/ex/look69.py`)
*Cause (EX18, E66):* step C draws comparison data from round groups with thin tails. A single long-tailed group never looks like that, so step C says "more groups".
*Change:* draw each comparison group with **its own radii**: take the distances of its points from the centre (after making it round), draw from those distances, and give each a random direction. Tails stay as long as they are; two humps side by side do not survive a random direction, so real groups should still be found. The idea is the elliptical family of distributions; look65's "skew" draws kept the tails axis by axis, this keeps them jointly.
*Data:* 12 sets each of `tails`, `drops`, `lone`, `gauss`, `many`, `overlap`, `long`, `skewed` (first sets of the known data, at most 1,500 rows). Two ways side by side: round (EX18's) and own radii.
- **V1.** Single groups (`tails`, `drops`, `lone`) called more than one: at least halved.
- **V2.** `gauss`, `many`, `overlap` with several groups: share within a quarter of the true number falls by no more than .10.

**Result, 2026-12-23 23:54** (96 sets, a look):
| | round (EX18) | own radii |
|---|---|---|
| Single groups of `tails`, `drops`, `lone` called more than one | 15 of 16 | **6 of 16** |
| `gauss`, `many`, `overlap` with several groups, within a quarter of the true number | 15 of 25 | 15 of 25 |
| `skewed`, several groups, within a quarter | 2 of 8 | 0 of 8 |

**V1 and V2 held.** Weak side: lopsided groups (`skewed`) are now called too few. The two numbers are wrong in different places, so both are given to the judge instead of replacing one by the other: "round says 5, own radii say 1" is itself a sign of long tails.
*Papers:* Hennig and Coretto 2009.00921 (parametric bootstrap for the number of groups, robust to long tails through a noise part and a measure of one-humped, elliptical groups) and Garcia-Escudero, Hennig and Riani 2309.08468 (bootstrap of k against k + 1 with trimming) are the nearest [abstracts and passages]. Nobody found who resamples a group's own radii for this.

*Goes on if* both hold: then its columns replace step C's in the next plan. *Pre-mortem:* own radii may swallow real groups (too few), above all when groups overlap; bent or lopsided groups are not round either way.

## 9. The one new plan after EX18: EX19 (written 2026-12-23 23:56)
Table "What we learned and what it changes", predictions and rules: log, `## EX19`. In short: D of EX18 + a second number of groups that knows long tails (D2), with and without the new practice kinds (E2), against its shuffled control (D2s), on the same 960 test sets; the winner of four floors goes to one long run on fresh sets, then to the 32 development sets and nine real sets.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX17 | Seven columns on repeatability, small test | +.015 against shuffled columns | part B of the plan |
| look67 | Steps B and D together, small judges | tables +.110, shapes -.004 (-.019 to +.011); `tails` still harmed (.96 to .89) | D is the core of EX18; E must repair `tails` |
| EX19 | Own-radii number in judge D | -.018 (-.027 to -.009), worse than shuffled | dropped; calls lopsided groups and rings one group |
| EX20 | Judge D with category columns left out (card C42) | .784 to .809 on the same 960 sets | DW replaces D |
| EX21 | Judge D on all three collections | fresh .771, 32 sets .777, real .729 plain accuracy (AR .568): no better than A outside tables | practice on tables does not carry over to real tables |
