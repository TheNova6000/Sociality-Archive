# A10-real-levels: On real data with known nested labels, which levels does the data keep, and does our rule pick them?

Started 2026-12-21. **State: in development on the frog data; superseded in practice by loop 5 (2026-12-22).** The frog species sit below the detection limit (E19, loop 3 R3), so real-data work moved to the 9-set panel and fresh sets in the [loop-5 log](../../docs/experiment-log-loop5.md). Not locked; no pass mark agreed. Plan: [PREREGISTRATION.md](PREREGISTRATION.md).

## Development log
Program: `code/a10/frogs.py`, run on Kaggle (private notebook `levels-dev-a10`). Kaggle downloads the data itself, as the owner suggested.

**Round 1, first look.**
- The labels are truly nested: 60 recordings in 10 species, 8 genera, 4 families. Each species has 3 to 11 recordings.
- **Is the label in the measurements at all?** For each syllable we took the most similar syllable from a *different* recording. It shares the family 91% of the time, the genus 86%, the species 86%. Averaged over groups, so that big species do not dominate: 84%, 75%, 73%. (From the run's log.) So the sounds do carry these labels, though not perfectly.
- **The A09 rule found no level at all**, in any of three arrangements: one point per recording (60), 68 syllables per species (680), all syllables (7,195). The luck check alone and the cutoff alone also found none. Source: `results/a10/kaggle-dev-frogs-5000.json`.
- Best agreement (adjusted Rand index) of any cut, from 2 to about 100 boxes. "Chance" is the best of 20 shuffles inside the level above.

| | Family | Genus | Species | Species, chance |
|---|---:|---:|---:|---:|
| One point per recording | 0.24 | 0.38 | 0.51 | 0.34 |
| 68 per species | 0.23 | 0.41 | 0.53 | 0.40 |
| All syllables (one species is 48% of the data, so read with care) | 0.52 | 0.59 | 0.80 | 0.46 |

**Round 2, branch by branch** (`code/a10/boxes.py`, `results/a10/kaggle-dev-boxes-5000.json`). A box is kept if it lasts longer, before being joined to something else, than the longest-lasting box in luck data.
- Species do exist as branches: the best branch overlaps each species by 0.60 to 0.68 on average, against roughly 0.1 to 0.25 by chance.
- Kept boxes: 3, 10 and 2 in the three arrangements, where the flat rule kept none.
- **What the kept boxes are.** With 68 per species, 6 of the 10 match a single *recording* better than a species, and 4 match a species better. With all syllables, both kept boxes are one recording (overlap 0.98).

**Round 3, is the branch rule safe?** (`code/a10/check_boxes.py`, made-up data, seeds 6000+, small run)

| Data | True boxes found | Kept boxes that are real |
|---|---:|---:|
| Easy | 280 of 450 (62%) | 280 of 280 |
| Unequal sizes | 230 of 389 (59%) | 230 of 230 |
| Gap 4 | 192 of 435 (44%) | 192 of 192 |

Empty data: some box kept in 10 of 96 sets (10%), all on long flat, skewed, ring and curve shapes. That is above the 5% we want, and it misses too much, so the rule is **not ready**.

**Round 4, design written before the run** ([survey 8](../../docs/survey-8-single-boxes.md)). Program `code/a10/splits.py`, made-up data, seeds 7000+. At every node, starting from the top, new luck data is made *from the items under that node* (as Kimes et al. 2017). Three luck models: Gaussian, flat, one-peak. Three measures: share of spread explained, how long it lasts, empty space between the halves. A box is a half of a split that passed. Optional extra rule: it must last at least a fixed amount, to remove in-between pairs.
- G1: testing inside each branch finds more true boxes than our old rule (62% on easy data).
- G2: Kimes' test as published keeps many in-between pairs that are not real boxes, and the "lasts long enough" rule removes most of them.
- G3: one-peak luck data lowers false boxes on skewed data but not on rings and curves.
- G4: the empty-space measure is the only one of the three that is safe on rings and curves.
- The best design is then checked once more on fresh development seeds before anything is locked.

**Round 4, result** (1,000 made-up data sets: 640 empty, 360 with boxes; `results/a10/kaggle-dev-splits-700*.json`, tables in `log-compare-splits-dev.txt` and `log-gap-size-dev.txt`). Boxes had to last at least 0.7 in log height. "Wide 3" means the empty space between the halves is at least 3 times the usual distance to a nearest neighbour.

| Rule | Found, easy | Unequal | Gap 4 | Kept boxes that are real | Empty sets with a false box |
|---|---:|---:|---:|---:|---:|
| Kimes 2017 as published (no lasting rule) | 93% | 88% | 85% | 82% | 35.6% |
| Kimes + lasting | 93% | 88% | 85% | 97% | 30.5% |
| Wide 3 + lasting, no luck check | 100% | 99% | 80% | 97% | 4.7% |
| **Kimes + wide 3 + lasting** | 93% | 88% | 73% | 98% | **1.6%** |

- G1 **held**: 93% against 62% for our old rule. (Same kind of data, different sets; boxes over half the data are now counted too.)
- G2 **held**: without the lasting rule 18% of kept boxes were in-between pairs; with it, 3%.
- G3 **partly failed**: one-peak luck data did help on skewed data for the empty-space measure (45 to 18 of 80), but it also helped somewhat on rings and curves.
- G4 **failed**: the empty-space measure was not safe on rings (42 of 80) or curves (33 of 80). It became safe only when it also had to be *big*.
- Same lesson as A09: "unlikely by luck" and "big enough" fail on different shapes. Kimes fails on rings and curves, size alone on skewed data (17 of 40 in 2 features).
- A mistake of ours: the first "size only" line ignored the size. Fixed; the figures above are after the fix.
- The number 3 was chosen on this data, so these figures are optimistic.

**Round 5, fresh check, written before the run.** Rule fixed now: Kimes at 5%, wide 3, lasting 0.7. Seeds 7100 to 7103, 120, 240 and 500 points, and four new empty shapes (lognormal, core and halo, spiral, cross).
- C1: with 240 points, at most 5% false on the old shapes, and at least 85% found on easy data.
- C2: "wide 3" does **not** carry over: with 500 points nearest neighbours are closer, so more boxes are found and more false ones appear; with 120 points fewer are found.
- C3: the spiral is the worst new shape.

**Round 5, result** (rule unchanged from the plan; `results/a10/kaggle-dev-splits-710*.json`, `log-found-by-size-dev.txt`).

| Points | Found, easy | Unequal | Gap 4 | Kept boxes that are real | Empty sets with a false box |
|---|---:|---:|---:|---:|---:|
| 120 | 70% | 72% | 56% | 97% | 6.2% of 240 |
| 240 | 92% | 91% | 71% | 98% | 2.9% of 240 |
| 500 | 97 to 100% | 95 to 96% | 76 to 79% | 98% | 1.6% of 192 |

- C1 **held**: 240 points, old shapes: 5 of 160 false (3.1%), 92% found.
- C2 **half failed**: more points did find more boxes, but gave *fewer* false ones, not more. "Wide 3" was safer with more points than we expected.
- C3 **held** at 120 and 240 points: the spiral is worst (11 of 20 and 7 of 20). In 2 features a sampled spiral has real holes along the curve. Not solved.
- **What decides success is the size of the box, not of the data.** Easy boxes with 20 or more items: found 94 to 100% at every size. With 5 to 9 items: 125 of 367 (34%).
- **Where the rule can be trusted (development figures):** about 240 points or more, boxes of 10 items or more, not spiral-like data.

**Round 6, nested collection, design written before the run** (`code/a10/nested.py`, seeds 8000 and 8001). Groups made of units, each unit inside one group, 10 items per unit, 24 or 48 units. The spread inside a unit is 0.1, 0.3 or 1 of the spread between units. "Units only" sets have no groups at all. Four ways, all with the round 5 rule: use the items as they are; the same but keep only boxes holding 3 or more whole units; subtract each unit's mean; one point per unit.
- N1: with items as they are, crisp units (0.1) are reported as boxes in nearly every "units only" set.
- N2: subtracting the unit mean finds no group at all.
- N3: keeping only boxes with 3 or more units still gives false boxes in more than 5% of "units only" sets, because the items make a lucky clump of units look certain.
- N4: one point per unit stays at 5% or below, but finds fewer groups with 24 units than with 48.

**Round 6, result** (360 data sets, `results/a10/kaggle-dev-nested-800*.json`, `log-nested-dev.txt`). All three spreads inside a unit are joined here.

| Way | Groups found, 24 units | 48 units | False box when there are no groups |
|---|---:|---:|---:|
| Items as they are | 284 of 313 (91%) | 268 of 314 (85%) | 25 of 180 (all 25 with crisp units, 25 of 60) |
| Only boxes with 3 or more whole units | 284 of 313 (91%) | 268 of 314 (85%) | 9 of 180 (all with crisp units, 9 of 60) |
| Unit mean subtracted | **0 of 313** | **0 of 314** | 0 of 180 |
| One point per unit | 114 of 313 (36%) | 215 of 314 (68%) | 0 of 180 |

- N1 **failed**: crisp units gave false boxes in 25 of 60 sets, not nearly all.
- N2 **held**: subtracting the unit mean removed every group.
- N3 **held only for crisp units** (9 of 60); with more spread there were none.
- N4 **held**. When groups do exist, one point per unit still kept a box that is not a group in 6 of 180 sets.
- No way is both safe and complete. So boxes get a kind: **confirmed** (3 or more whole units, and one point per unit shows it too), **possible** (3 or more whole units, items only), **collection** (fewer than 3 units).
- One run crashed because 5 groups did not fit in 2 features. The program now draws again; one data set was affected.

**Round 7, frogs again, design written before the run** (`code/a10/frogs2.py`, seed 5100, 12 repeats). Same rule, at most 12 syllables per recording drawn at random each time.
- R1: the items give more boxes than the old rule, and at least a third are "collection".
- R2: few or no boxes are "confirmed", because 60 recordings in 10 species leaves most species under 10 points.
- R3: "possible" and "confirmed" boxes overlap a species, genus or family by 0.8 or more in at least half the cases.

**Round 7, result** (`results/a10/kaggle-dev-frogs2-5100.json`): **no box of any kind in all 12 repeats**, neither from the items nor from one point per recording. R1 **failed**. R2 held, but only because nothing was found. R3 cannot be judged. A first run had crashed: inside one branch a feature had a single value for every item. Fixed, and results on ordinary data are unchanged.

**Round 7b, diagnosis** (`code/a10/frogs_why.py`): record every branch with each check, without stopping early. Suspects, written before looking: (a) the "wide 3" check, because it uses the single closest pair, so one odd item can bridge two real groups; (b) stopping at the top, because one failed split hides everything below it.

**Round 7b, result** (`results/a10/kaggle-dev-frogs-why-5200.json`, 4 repeats). Both suspects were right.
- One species (number 2, all 11 of its recordings) is a perfect branch in all 4 repeats (overlap 1.00). It lasts 0.67 to 1.30. The split above it passes Kimes in 3 of 4.
- "Wide 3" blocks it: the narrowest gap there is only 1.4 to 1.8. The same check fails at the very top in all 4 repeats (1.4 to 1.7), so nothing below was ever tried.
- Two other species (4 and 6) also appear as perfect branches in some repeats, but often last too short or fail Kimes.
- Many features make this check stricter: see `results/a10/log-gap-by-features-dev.txt` for the made-up data by number of features.

**Round 8, a width that adapts, design written before the run.** Relative differences between random distances shrink like 1/sqrt(d), so the needed gap becomes **1 + sqrt(8/d)**: 3.0 for 2 features, 2.3 for 5, 1.9 for 10, 1.6 for 22. Made-up data with 2, 5, 10 and 22 features, 240 points, 12 empty shapes. Everything else as in round 5. Compared:
- d = number of features; or d = the number of directions the branch really uses ("used directions": (sum of variances)^2 / sum of squared variances). A thin ring in 10 features uses only 2.
- fixed widths 1.5, 2 and 3.
- *stop* (a split that is too narrow ends the walk) or *go on* (its halves are not boxes, but we keep looking below while Kimes passes).
- **Choosing:** seeds 7200 and 7201. The rule with the most true boxes found, among those with at most 5% false for **every** number of features, wins. **Confirming:** seeds 7300 and 7301, not opened until the choice is written here.
- W1: no fixed width keeps false boxes at 5% or below in 2 features and also finds 85% of close boxes (gap 4) in 10.
- W2: used directions beats number of features on rings, curves and spirals in many features.
- W3: "go on" finds more true boxes but at least doubles the false ones.
- W4 (frogs, after the choice): the species that is a perfect branch is found in at least half the repeats. We will not tune to it.

**Round 8, choice** (1,320 data sets, seeds 7200 and 7201, `results/a10/log-adapt-choosing.txt`). Written on 2026-12-22, before the confirming seeds were opened.

| Width, *stop* | True boxes found | Close boxes (gap 4) with 2 / 5 / 10 / 22 features | Worst false rate | Allowed |
|---|---:|---|---:|---|
| Fixed 1.5 | 88.7% | 70 / 81 / 92 / 97% | 29.2% | no |
| Fixed 2 | 88.6% | 68 / 81 / 92 / 97% | 19.2% | no |
| Fixed 3 | 83.9% | 66 / 73 / 70 / 74% | 5.0% | yes |
| **1 + sqrt(8 / features)** | **88.2%** | 66 / 79 / 92 / 97% | 5.0% | **yes, chosen** |
| 1 + sqrt(8 / used directions) | 82.2% | 64 / 67 / 66 / 70% | 4.2% | yes |

- W1 **held**. W2 **failed**: used directions removed no more rings or curves in many features (there were none left) and lost many true boxes. Real boxes also squeeze the data into few directions, so it became too strict.
- W3 **held**: going on added 5 true boxes of 4,331 and raised false sets from 18 to 50 of 960. So we stop.
- The worst case is 2 features at exactly 5.0%, mostly spirals. There is no safety margin there.
- **Fixed from here: Kimes at 5%, width 1 + sqrt(8/features), lasting 0.7, stop.**

**Round 8, confirming** (1,320 new data sets, seeds 7300 and 7301, opened after the choice; `results/a10/log-adapt-confirming.txt`).

| Features | Easy | Unequal | Gap 4 | Kept boxes that are real | Empty sets with a false box |
|---:|---:|---:|---:|---:|---:|
| 2 | 82% | 81% | 72% | 97% | **21 of 240 (8.8%)** |
| 5 | 96% | 89% | 83% | 99% | 3 of 240 (1.3%) |
| 10 | 94% | 90% | 94% | 99% | 2 of 240 (0.8%) |
| 22 | 97% | 91% | 93% | 99% | 0 of 240 |

- **With 5 or more features the rule is confirmed:** 5 of 720 false (0.7%).
- **With 2 features it is not:** 8.8% false, above the 5% limit. 13 of the 21 are spirals; rings and curves give 4 each. The fixed width 3 is the same rule there and fails the same way.
- Overall 3,806 of 4,307 true boxes found (88.4%), against 83.9% for fixed 3.
- The rule stays as chosen. We state its limit (5 or more features) and do not retune it on these seeds.

**Round 9, frogs once more** (`frogs2.py`, seed 5300, 12 repeats): the chosen rule as it is. Prediction W4 above.

**Round 9, result** (`results/a10/kaggle-dev-frogs2-5300.json`, `log-frogs3-dev.txt`). 6 boxes in 12 repeats, all of kind "possible"; 7 repeats found nothing.
- 5 of the 6 are the same species (number 2): overlap 1.00 four times, 0.91 once. The sixth overlaps another species by 0.67.
- No box was a single recording. The old branch rule gave mostly recordings.
- W4 **failed**: the species was found in 5 of 12 repeats, not at least 6.
- The other 9 species were never found at 0.8 or more. One point per recording found nothing.
- **Reading:** on this data the rule is careful and rarely speaks. What it says is mostly right, and it misses most of what is there.
- A likely weak point [inference]: the gap uses the single closest pair of items, so one odd item changes the answer (1.4 to 1.8 between samples, with 1.6 needed). Next idea: use the closest 5% of border items, developed on made-up data with a few bridging items, not on the frogs.

**Round 10, is the frog taxonomy in the features at all?** (unattended loop, 2026-12-22; `code/a11/frogs_regroup.py`, test in `code/a11/regroup.py`, after Wiest 2026.) For each given link, do the real parents group their children better than random regroupings of the same sizes (999 shuffles)? Energy distance between child groups, at most 60 syllables per child. The test was first checked on made-up data (`results/a11/log-regroup-selfcheck.txt`, 20 repeats each): real parents passed 100%, wrong parents 5%, no parent structure 5%, with 2, 5 and 22 features.

| Link | Children | Parents | Share between parents | z | p |
|---|---:|---:|---:|---:|---:|
| Recording → species | 60 | 10 | 0.531 | 18.6 | 0.001 |
| Species → genus | 10 | 8 | 0.692 | −1.5 | 0.945 |
| Genus → family | 8 | 4 | 0.416 | −0.2 | 0.575 |

Source: `results/a11/log-frogs-regroup-dev.txt`.
- **Species is a real level in these features; genus and family are not visible** with this test. Round 1's "nearest syllable shares the family 91%" is mostly carried by the species.
- Caution: the genus and family tests have very little power. Only 2 of 8 genera hold more than one species, and 8 genera into 4 families allows few regroupings. "Not visible" here means "not shown", not "absent".
- What this means for A10: on the frogs there is one level worth finding (species, above the recording). Our rule's problem is missing species, not missing higher levels. A data set with more branches is needed to say anything about levels above species.

**Round 11, published methods on the same frog samples, design written before the run** (unattended loop, 2026-12-22; `code/a10/frog_baselines.py`, seed 5400, 12 repeats, Kaggle). Same sampling as rounds 7 and 9. Compared: our round 8 rule; Kimes et al. 2017 as published (Gaussian luck, spread share, no width or lasting check); a TBEST-like rule (how long a branch lasts, Gaussian luck); HDBSCAN with smallest cluster 5 and 12. A species is found if some box overlaps its items by Jaccard 0.8 or more.

Predictions, written before the run:
- B1: Kimes as published finds more species per repeat than ours, because our width check blocks splits (round 7b).
- B2: Kimes as published also gives more collection boxes (fewer than 3 whole recordings) than ours.
- B3: HDBSCAN with smallest cluster 12 gives mostly collection boxes (single recordings), and finds at most 2 species per repeat.
- B4: no method finds more than 5 of the 10 species in any repeat (round 10: species is a real level, but several species are small, 3 to 4 recordings).

**Round 11 result** (Kaggle, 172 s; `results/a10/kaggle-dev-frog-baselines-5400.json`, log `results/a10/log-frog-baselines-dev.txt`):

| Method | Species found, per repeat (12 repeats) | Boxes | Of which collection | Species ever found |
|---|---|---|---|---|
| Ours (round 8 rule) | 0,0,0,1,0,0,0,0,0,1,1,1 (total 4) | 4 | 0 | 1 |
| Kimes as published | 1 in 11 repeats, 2 in one (total 13) | 80 | 3 | 2 |
| TBEST-like (lasts) | 0 every time | 0 | 0 | none |
| HDBSCAN, smallest 5 | 0 or 1 (total 9) | 325 | 307 | 3 |
| HDBSCAN, smallest 12 | 0 to 2 (total 10) | 75 | 58 | 2 |

Median best overlap per species over the 12 repeats: Kimes reaches 0.91 on one species and 0.53 on another, the rest under 0.4; HDBSCAN-5 reaches 0.83, 0.74 and 0.66 on three species; ours and the TBEST-like rule are 0 everywhere (they keep almost no boxes).

Predictions: **B1 held** (Kimes 13 vs ours 4). **B2 held, weakly** (Kimes 3 collection boxes vs ours 0). **B3 held** (HDBSCAN-12: 58 of 75 boxes are collection; at most 2 species per repeat). **B4 held** (no method above 2 species in any repeat).

What this says: on frog calls every method finds at most 2 of 10 species, so the data itself (with 12 syllables per recording) allows little. Our extra checks make the rule safe on empty shapes (round 8) but here cost it most of what Kimes finds. HDBSCAN gets near more species but cannot tell a species from a single recording. Not a pass or fail: development only.

**Round 12, idea I11, design written before the run** (unattended loop, 2026-12-22; `code/a10/bridge.py`, choosing seed 7400, confirming seed 7401 opened only after the choice is written). `splits.py` now also saves a fourth measure, **gap5**: the 5% point of every item's nearest distance to the other half, so one bridging pair cannot decide. The first three measures are computed exactly as before, but more nodes may be studied, so the random draws differ from earlier runs. Data: planted boxes ("gap 4" spacing, 1 or 2 levels) with 0, 2 or 8 bridge items on the line between two top-level centres, and the 12 empty shapes; 240 points; 5 and 10 features. Compared: the round 8 rule (single-pair gap, width 1 + sqrt(8/d)) and gap5 at widths 1.5, 2, 2.5, 3, 4, 5.

Predictions, written before the run:
- G1: with 8 bridges, the single-pair gap finds clearly fewer true boxes than with 0 bridges.
- G2: some gap5 width finds at least as many true boxes as the single-pair gap with 0 bridges, and loses less when bridges are added.
- G3: for that width, empty shapes get a box in at most 5% of data sets (the round 8 limit).
- Choice rule, fixed now: the smallest gap5 width with empty false rate ≤ 5% on the choosing seed; it is confirmed only if the confirming seed also gives ≤ 5% and G2 holds again.

**Round 12 result, choosing seed 7400** (Kaggle, 422 s, 360 data sets; `results/a10/kaggle-dev-bridge-7400.json`, log `results/a10/log-bridge-dev-7400.txt`):

| Way | True boxes found, 0 bridges | 2 bridges | 8 bridges | Empty shapes given a box |
|---|---|---|---|---|
| gap (single closest pair, round 8) | 246 of 253 (97%) | 227 of 260 (87%) | 203 of 250 (81%) | 0 of 240 |
| gap5, width 1.5 | 253 of 253 | 248 of 260 | 235 of 250 | 31 of 240 (13%) |
| **gap5, width 2.0** | **253 of 253 (100%)** | **246 of 260 (95%)** | **229 of 250 (92%)** | **10 of 240 (4.2%)** |
| gap5, width 2.5 | 251 of 253 | 232 of 260 | 210 of 250 | 6 of 240 |
| gap5, width 3.0 | 222 of 253 | 212 of 260 | 164 of 250 | 3 of 240 |
| gap5, width 4.0 | 131 of 253 | 137 of 260 | 106 of 250 | 0 of 240 |
| gap5, width 5.0 | 93 of 253 | 84 of 260 | 71 of 250 | 0 of 240 |

Chosen by the rule fixed before the run: **gap5 at width 2.0** (smallest width with empty false rate ≤ 5%).
- **G1 held:** the single-pair gap drops from 97% to 81% with 8 bridges.
- **G2 held:** gap5 2.0 finds 100% with no bridges and 92% with 8 (a loss of 8 points, against 16).
- **G3 held, narrowly:** 4.2% of empty shapes get a box, near the 5% limit; the single-pair gap gave 0%. This is the price.
- One fixed width for all feature counts; round 8 found the single-pair width had to grow with fewer features, so the confirming seed is needed before trusting it. Confirming seed 7401 sent to Kaggle (`levels-dev-a10-bridge-confirm`).

**Round 12, confirming seed 7401** (Kaggle, 445 s; `results/a10/kaggle-dev-bridge-7401.json`, log `results/a10/log-bridge-dev-7401.txt`): single-pair gap 234/237 → 218/233 → 183/234 (99% → 78% with 8 bridges), empty false 1 of 240; **gap5 2.0: 237/237 → 227/233 → 216/234 (100% → 92%), empty false 11 of 240 (4.6%)**. The choice is **confirmed** by the rule written before the run (≤ 5% and G2 holds again).

Honest limits, found by splitting the false boxes:
- With 5 features alone, gap5 2.0 gives a box to 7 of 120 empty shapes on each seed (**5.8%, above 5%**); with 10 features 3 and 4 of 120. So, like the single-pair gap in round 8, the width probably has to depend on the number of features.
- Almost all false boxes are on the **spiral** (16 of the 21 false boxes over both seeds; the rest are rings, a curve, heavy tails and lognormal), a shape whose arms really are separated by gaps. Whether a spiral arm "is" a group is a question of definition, not only of error.
- Not yet adopted into the rule: that needs the owner, and a width that depends on features (next step: widths per feature count, on fresh seeds).

**Round 12 addendum, width by feature count** (loop 2 task V1, offline from the two saved seeds; log `results/a10/log-gap5-by-features-dev.txt`). Smallest gap5 width with empty false ≤ 5% (≤ 6 of 120) on **both** seeds:

| Features | Width | Empty false (7400 / 7401) | True boxes found with 8 bridges, gap5 (7400 / 7401) | Same, single-pair gap |
|---|---|---|---|---|
| 5 | 2.5 | 5 / 6 of 120 | 86% / 85% | 74% / 82% |
| 10 | 2.0 | 3 / 4 of 120 | 92% / 91% | 88% / 74% |

The width falls as features grow, as the single-pair width did in round 8. The round 8 formula 1 + √(8/d) gives 2.26 at d = 5 and 1.89 at d = 10, which sits between the widths that pass here, so **gap5 at width 1 + √(8/d)** is the natural candidate. It was not run: both seeds have now been used to choose, so it needs a fresh seed before anyone trusts it.

## What was run
<!-- Command, time, number of data sets. -->

## Result
<!-- Copied from the result file, with intervals, beside the baselines. -->

## Predictions so far (development, not a test)
- P1 held on frogs: species matches better than family.
- P2 **failed**: the rule found no level.
- P4 held for the branch rule: the clearest boxes often follow the recording.

## Predictions: held or failed

## What we learned, and the next question

## What this does not show

## Amendments
<!-- Dated, with the reason. -->

## Status note (2026-12-22 19:35)
- Loop 3 (R0 to R5): no rule finds the frog species; they are 2.9 to 4.0 noise units apart, below the 5 to 6 limit (E19). See [loop plan 3](../../docs/loop-plan-3-2026-12-22.md).
- Loop 5 moved real-data development to 9 public sets (iris, wine, breast cancer, digits, penguins, seeds, glass, ecoli, zoo) and 4 fresh sets. Best figures: [SYSTEM.md, "Where v1.3 stands"](../../docs/SYSTEM.md).
