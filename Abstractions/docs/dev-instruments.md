# Development instruments from survey 12 (loop 2)

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Development only. Each section gives the design and predictions **written before the run**, then the result. Plan: [loop-plan-2](loop-plan-2-2026-12-22.md). Background: [survey 12](survey-12-kimes-tendencies-superposition.md).

## V2. Level spectrum of a Ward tree

**Idea.** The "FFT" summary from survey 12 §C1. For Ward, each merge adds exactly its between-halves sum of squares, h²/2, and these add up to the total (the same identity as spread = 1 − Kimes's CI). So the sorted merge energies h₁² ≥ h₂² ≥ … are a **spectrum** of the tree: how the total spread splits across merges. A level shows up as a **drop**: a big ratio h_k / h_{k+1}. Cutting there gives k + 1 groups.

Honest note: reading drops in sorted merge heights is an old stopping rule for hierarchical clustering (Mojena 1977, **[memory]**). What is new here is the luck check per position and reading **several** drops as several levels.

**Design** (`code/a12/spectrum.py`, seed 6200). For k = 1 … 30: the drop D_k = log(h_k / h_{k+1}). Luck: 60 Gaussian data sets with the data's own eigenvalues (as Kimes), Ward on each, same D_k. A drop is called if its z against luck beats the one-sided 5% level divided by 30 positions (Bonferroni). Data: planted boxes (A09 maker, easy spacing) with 1 and 2 levels; the 12 empty shapes; 240 points; 5 and 10 features; 8 data sets per setting.

**Predictions:**
- S1. With 1 planted level, a drop is called at k = (number of groups − 1) in most data sets.
- S2. With 2 planted levels, drops are called at both the coarse and the fine position in at least half the data sets.
- S3. Round, stretched and core-and-halo empty shapes get no drop in most data sets. Ring, curve and spiral do get drops, as with Kimes's test (survey 12 §A4), because this is still a Gaussian luck model.
- S4. Drops at positions that match no planted level are rare (under 10% of planted data sets).

**Result** (seed 6200, 8 data sets per setting, 37 s locally; log `results/a12/log-spectrum-dev.txt`, self-check passed):

| Setting | Planted levels called | Data sets with a stray drop |
|---|---|---|
| d = 5, 1 level | 8/8 | 0/8 |
| d = 5, 2 levels | coarse 8/8, fine 8/8 | 2/8 |
| d = 10, 1 level | 8/8 | 0/8 |
| d = 10, 2 levels | coarse 8/8, fine 8/8 | 1/8 |

Empty shapes with any drop (of 8), d = 5 / d = 10: round 2 / 1, stretched 3 / 3, core and halo 4 / 3, flat 7 / 3, flatlong 6 / 3, heavy 4 / 4, skewed 8 / 8, lognormal 7 / 8, ring 5 / 6, curve 6 / 6, spiral 8 / 8, cross 7 / 8.

- **S1 held** (8/8), **S2 held** (both levels 8/8, better than predicted).
- **S3 failed.** Even the **round** Gaussian blob, where the luck model is exactly right, gets a drop in 2/8 and 1/8 data sets. The 5% bar is not held. The likely cause: drop ratios of the largest merges are skewed, so the normal fit to 60 luck values understates the tail; with 30 positions and Bonferroni, the far tail is exactly what matters. Skewed, lognormal and spiral shapes get drops almost always.
- **S4 failed** (stray drops in 2/8 and 1/8 two-level data sets, above 10%).

**What it means:** the level spectrum is very **sensitive** (both planted levels found every time) but **badly calibrated**. It is a good picture, not yet a test. Two fixes to try later: an empirical p-value with many more luck sets (cheap: Ward on 240 points takes milliseconds), and the border check (survey 12 §A4) on each called drop. Not pursued further in this loop.

## V3. Peeling two crossing groupings

**Idea** (survey 12 §C1, idea I14). Every item belongs to a group in **two independent groupings**, A ("ancestry", 3 groups) and B ("ecology", 2 groups), so the groupings cross: every A group holds both B groups. One Ward tree must nest one inside the other. Peeling: find a grouping, remove it by subtracting each found group's mean (projecting the items off that grouping, close to the orthogonalisation of Cui, Fern & Dy 2007, there done on features), then cluster what is left.

**Design** (`code/a12/peel.py`, seed 6300, 20 data sets per setting). 240 items, 10 features, noise sd 1 per feature; A centres 6 apart; B centres 4 or 2 apart. Two layouts: A and B in **separate** features (first half / second half), or in **shared** features (random directions in all 10). The number of groups is **told** (3, then 2): this checks the peeling idea only, not the level finder. Ward cut, scored by adjusted Rand index (ARI; 1 = perfect, 0 = chance).

**Predictions:**
- Q1. The first Ward cut into 3 matches A (median ARI > 0.8) in both layouts.
- Q2. Without peeling, a Ward cut into 2 does **not** find B (median ARI < 0.2), because the tree splits along A first.
- Q3. After peeling A, a cut into 2 finds B (median ARI > 0.8) when B is 4 apart, in both layouts.
- Q4. When B is only 2 apart, peeling finds B only partly (median ARI between 0.2 and 0.8).

**Result** (seed 6300, 20 data sets per setting; log `results/a12/log-peel-dev.txt`, self-check passed). Median ARI [25%, 75%]:

| Layout | B apart | First cut into 3, vs A | Cut into 2 without peeling, vs B | Cut into 2 after peeling A, vs B |
|---|---|---|---|---|
| separate features | 4 | 0.97 [0.96, 0.99] | 0.00 [0.00, 0.00] | **0.83** [0.76, 0.87] |
| separate features | 2 | 0.99 [0.97, 1.00] | 0.00 [0.00, 0.01] | 0.23 [0.16, 0.29] |
| shared features | 4 | 0.97 [0.96, 0.99] | 0.00 [0.00, 0.00] | **0.81** [0.76, 0.85] |
| shared features | 2 | 0.98 [0.95, 0.98] | 0.00 [0.00, 0.00] | 0.23 [0.20, 0.32] |

**Q1 to Q4 all held.**

**What it means:** a second, weaker grouping that crosses the first is **completely invisible** to one Ward tree (ARI 0.00, exactly chance), even when it is clearly there (4 apart, well above the detection bar of survey 12 §B1). Peeling off the first grouping brings it back (ARI about 0.8), whether the two groupings use separate features or the same ones. This is the owner's "superimposed shifts" point in miniature: **a structure can be real, strong enough, and still hidden behind another one.** It also gives one reason real data can look random against a single label.

Limits: the number of groups was told; the peel used the found A groups, so errors in A carry over; B weaker than the bar (2 apart) is only partly recovered. Next: do it with the level finder instead of told numbers, and test whether peeling finds nothing when there is no second grouping.

## V4. Tendency and growth curve on the frogs

**Idea** (survey 12 §B1, §B2). Frog species are a real level (round 10, z = 18.6) without clean boxes. Two instruments that do not need borders:
1. **Growth curve.** Re-run the random-regrouping test (T3, `code/a11/regroup.py`) on random subsets of 25%, 50%, 75% and 100% of the **recordings**. A real level that is short of data gets stronger as the data grows (z rising roughly with √n). A level that is not there, or that is limited by something other than the number of items, does not.
2. **Prediction strength** (Tibshirani & Walther 2005), no labels: on recording means (one point per recording), cut a Ward tree of one random half into k groups, assign the other half to the nearest group centre, and score how often pairs that the other half's own Ward cut puts together are also put together. 1 = the k-group cut repeats perfectly; their rule of thumb for "real" is ≥ 0.8. k = 2 … 12, 20 random halves.

**Design** (`code/a12/tendency.py`, seed 6400; UCI Anuran Calls, public, development data since A10 round 7). Growth curve: 5 random subsets per fraction, 199 random regroupings each.

**Predictions:**
- U1. Recording → species: median z at 25% of the recordings is clearly below z at 100% (rising with the data).
- U2. Species → genus: z stays near 0 at every fraction. Subsets of recordings do not add species, and only 2 of 8 genera have more than one species, so this level is **limited by the number of species, not by the number of items**: "not measurable here", not "too little data".
- U3. Prediction strength reaches 0.8 only at k = 2 or 3, not near k = 10 (the species count), matching "levels without borders".

**Result** (seed 6400, 19 s locally; log `results/a12/log-tendency-dev.txt`, self-check passed). 7,195 syllables, 60 recordings, 10 species.

| Recordings used | Recording → species, z (median, range over 5 subsets) | Species → genus, z |
|---|---|---|
| 25% | 4.99 (3.36 to 5.70) | −0.92 (−2.03 to 0.21) |
| 50% | 8.56 (6.76 to 10.43) | −1.20 (−2.03 to −1.15) |
| 75% | 13.52 (13.40 to 17.12) | −1.76 (−1.84 to −1.60) |
| 100% | 20.95 (one run) | −1.84 |

Prediction strength of Ward k-cuts on recording means: k = 2: 0.64, 3: 0.57, 4: 0.41, 5: 0.27, 6: 0.28, 7: 0.22, 8: 0.22, 9: 0.20, **10: 0.13**, 11: 0.17, 12: 0.14.

- **U1 held**, strongly: the species level gets steadily stronger with more recordings (z 5 → 9 → 14 → 21, about four times from 25% to 100%). **A real level, limited by data.** (z here uses 199 regroupings; round 10 used 999 and gave 18.6, so compare z only within one run.)
- **U2 held:** species → genus stays at or below 0 and does not rise with more recordings. More recordings cannot add species, so this level is **not measurable in this data**, which is different from "too little data".
- **U3 failed**, in the strong direction: **no** k-cut repeats (prediction strength never reaches 0.8, even at k = 2), and the cut at the true species count (k = 10) is among the least repeatable (0.13).

**What it means:** the same data gives two opposite answers depending on the instrument.
- **Tendency** (labels, strength, growth): species is a real level, and more data would make it clearer.
- **Boxes** (any unlabelled cut): no grouping repeats at all.

This is the clearest evidence so far for survey 12's conclusion: real levels can exist as tendencies with no repeatable boxes. A box-only method, Kimes's or ours, cannot see them. The growth curve also does what survey 12 §B1 proposed: it tells "real but short of data" (species) from "not measurable here" (genus).

Open problem: the tendency instrument needs a candidate grouping (here the labels). The unlabelled version, finding a grouping that is a tendency but not a box, is the hard next question.

## V5. Detection limit (idea I15)

**Idea** (survey 12 §B1). Find where each rule starts to see a level that really is there, and compare with the maths. Two equal groups with noise sd 1 per feature, centres `dist` apart. Spectral theory says the split becomes visible when ‖μ‖² ≳ √(d/n) with centres at ±μ, that is **dist² ≳ 4√(d/n)**. That is a lower bound; a rule with a luck check and a border needs more.

**Design** (`code/a12/limit.py`, Kaggle, seed 6500). n = 60, 120, 240, 480; d = 2, 5, 10, 22; dist = 1.5, 2, 3, 4, 5, 6, 8; 8 data sets each (896 in all). The A10 node study (`splits.study`), read two ways: **Kimes** (Gaussian luck, spread, Meinshausen bar) and **round 8** (Kimes + single-pair width 1 + √(8/d) + lasting ≥ 0.7). The level counts as found if both planted groups are matched by kept boxes at overlap 0.9. Reported: share found per cell, and the smallest dist with ≥ 80% (the detection limit).

**Predictions:**
- L1. Kimes's limit is at a smaller dist than round 8's in every (n, d).
- L2. Kimes's limit falls (or stays) as n grows, for each d.
- L3. Round 8's limit does **not** fall as n grows: with more items the closest pair across a gap gets closer, so the border check gets harder.
- L4. Both limits are above the spectral bound √(4√(d/n)) everywhere (they are tests with a fixed false rate, not ideal detectors).

## V6. Ward and groups of unequal spread

**Idea** (Kimes Theorem 1, survey 12 §A4). Ward separates two groups at the root only if the spread difference is small next to the distance. A big, diffuse group can be cut in half before it is split from a tight group. Frog species differ in spread and size, so this may hide levels.

**Design** (`code/a12/unequal.py`, seed 6600, 20 data sets per cell). d = 10, noise sd 1 in the tight group (80 items), sd σ₂ = 1, 2, 3 or 4 in the diffuse group (40 or 160 items), centres 4, 6 or 8 apart. Score: share of data sets whose top Ward split matches the two groups (ARI ≥ 0.9). Baseline: 2-means (k-means with 2 groups), which optimises the same within-group sum of squares; and average linkage, which does not.

**Predictions:**
- W1. With equal spreads (σ₂ = 1), the top split matches at every distance.
- W2. As σ₂ grows, Ward's top split matches less often, and less when the diffuse group is large (160).
- W3. 2-means fails in the same cells (same objective), so this is a property of the sum-of-squares criterion, not of the tree.

**Result** (seed 6600, 20 data sets per cell, 6 s locally; log `results/a12/log-unequal-dev.txt`, self-check passed after fixing the check itself: it first measured spread before removing the group mean). Top split matches the two groups, out of 20:

| Diffuse size | σ₂ | dist 4: Ward / 2-means / average | dist 6 | dist 8 |
|---|---|---|---|---|
| 40 | 1 | 4 / 11 / 4 | 20 / 20 / 20 | 20 / 20 / 20 |
| 40 | 2 | 3 / 0 / 0 | 18 / 12 / 0 | 20 / 19 / 11 |
| 40 | 3 | 0 / 0 / 0 | 8 / 0 / 0 | 18 / 3 / 0 |
| 40 | 4 | 0 / 0 / 0 | 4 / 0 / 0 | 11 / 0 / 0 |
| 160 | 1 | 1 / 12 / 1 | 20 / 20 / 20 | 20 / 20 / 20 |
| 160 | 2 | 0 / 0 / 0 | 11 / 2 / 0 | 20 / 15 / 0 |
| 160 | 3 | 0 / 0 / 0 | 8 / 0 / 0 | 14 / 0 / 0 |
| 160 | 4 | 0 / 0 / 0 | 1 / 0 / 0 | 9 / 0 / 0 |

- **W1 held at distances 6 and 8, failed at 4** (Ward 4/20 and 1/20 with equal spreads). In 10 features, 4 apart is near the edge for every method.
- **W2 held:** Ward's top split fails more as the diffuse group gets more spread out, and more when it is large (σ₂ = 2, dist 6: 18/20 with 40 items, 11/20 with 160).
- **W3 failed, the other way:** 2-means fails **more** than Ward (σ₂ = 3, dist 8: 3/20 against 18/20), and average linkage fails most. The greedy Ward tree is the **most** robust of the three here, not the weak point.

**What it means:** unequal spreads are a real hazard (a diffuse group twice as spread out needs centres about 1.5 times further apart to be split off reliably), but switching away from Ward would make it worse, not better. For the frogs this is one more reason boxes fail, but it does not change the method choice.

## V7. A harder Markov chain (idea I12)

**Idea.** In the T1b toy (survey 11), each state jumped mostly into its own block, so a row of the jump table named its block and clustering was easy. Here no state stays in its block: block b sends 60% of its mass to block π(b) (a fixed shuffle) and spreads the rest. The chain is still exactly lumpable at 12 blocks: every state of a block sends the **same total** into each block. But how that total is split among the states of the destination varies by state (a Dirichlet draw with concentration c), so with small c the rows of one block differ a lot.

Two readings: (a) Ward on the rows of P, as in T1b; (b) **refinement**: start from (a), then repeatedly cluster the rows of P·H, where H is the current partition (the block totals that lumpability is about), until the partition stops changing. This is the idea behind finding the coarsest lumpable partition by refinement [memory].

**Design** (`code/a11/lumpable2.py`, seed 6700, 10 chains per setting). 60 states = 12 blocks × 5; c = 20, 2, 0.3; noise eps = 0 and 0.1. Score: ARI at 12 groups, and the lumpability gap (survey 11), against random partitions.

**Predictions:**
- M1. c = 20: rows of P already find the blocks (ARI > 0.9).
- M2. c = 0.3: rows of P fail (ARI < 0.5), because rows in one block look different.
- M3. Refinement on P·H recovers the blocks at c = 0.3 (ARI > 0.9), starting from (a).

**Result** (seed 6700, 10 chains per setting, 4 s locally; log `results/a11/log-lumpable2-dev.txt`; self-check confirms exact lumpability and no mass kept in a block). Medians:

| eps | c | ARI, rows of P | ARI, refined | Lumpability gap: true / rows of P / refined / random |
|---|---|---|---|---|
| 0 | 20 | 1.00 | 1.00 | 0.000 / 0.000 / 0.000 / 0.81 |
| 0 | 2 | 1.00 | 1.00 | 0.000 / 0.000 / 0.000 / 0.81 |
| 0 | 0.3 | 0.49 | **0.90** | 0.000 / 0.342 / 0.081 / 0.81 |
| 0.1 | 20 | 1.00 | 1.00 | 0.000 / 0.000 / 0.000 / 0.81 |
| 0.1 | 2 | 1.00 | 1.00 | 0.000 / 0.000 / 0.000 / 0.81 |
| 0.1 | 0.3 | 0.44 | **0.94** | 0.000 / 0.337 / 0.051 / 0.81 |

- **M1 held** (1.00 at c = 20, also at c = 2).
- **M2 held** (0.49 and 0.44 at c = 0.3).
- **M3 held at the edge:** refinement lifts ARI to 0.90 and 0.94, and the lumpability gap from 0.34 to 0.05 to 0.08. At eps = 0 the median is exactly 0.90, so "above 0.9" is not cleanly met there.

**What it means:** our order/disorder reading finds closed levels even when no state "points at" its own block, **if** the features are the right ones: the block totals P·H, not the raw rows. And the right features can be reached by iterating from a rough first answer. This is the strongest link so far between our levels and Rosas's closed levels (survey 11), and it uses only linear algebra (P times a 0/1 matrix) and Ward. Still a toy: made-up chains, the number of blocks told (12).

**V5 result** (collected in loop 3 as R0; Kaggle, 741 s, 896 data sets; `results/a12/kaggle-dev-limit-6500.json`, log `results/a12/log-limit-dev.txt`). Smallest centre distance with the level found in ≥ 80% (noise sd 1 per feature):

| d | Kimes, n = 60 / 120 / 240 / 480 | Round 8, n = 60 / 120 / 240 / 480 | Spectral bound √(4√(d/n)) |
|---|---|---|---|
| 2 | 5 / 4 / 4 / 4 | 6 / 5 / 5 / 5 | 0.85 to 0.51 |
| 5 | 5 / 5 / 5 / 5 | 8 / 8 / 8 / 8 | 1.07 to 0.64 |
| 10 | 6 / 5 / 5 / 5 | **not reached at 8** (found 38 to 50%) | 1.28 to 0.76 |
| 22 | 5 / 5 / 5 / 5 | **not reached at 8** (found 0%) | 1.56 to 0.93 |

- **L1 held:** Kimes's limit is lower than round 8's everywhere.
- **L2 held:** Kimes's limit stays or falls with n (d = 2: 5 → 4; d = 10: 6 → 5).
- **L3 held:** round 8's limit does not fall with n.
- **L4 held:** both are far above the spectral bound (4 to 10 times).

**The important finding (not predicted):** with groups a **fixed distance** apart, the round 8 rule **cannot find two plain Gaussian groups in 10 or 22 features even 8 noise units apart**, where Kimes finds them at 5. The border check compares the closest pair across the split with the typical nearest-neighbour distance, and in many features every distance is large (about √(2d)), so a gap 8 apart is not a "border". Our planted data never showed this, because the A09 data maker **scales the separation with √d** (`leaf_r = sqrt(d)` in `code/a09/data.py`). The validation data hid a weakness of the border check. This is E4 on made-up data: **real, well separated groups without an empty gap between their points.**

Second finding: Kimes's limit is flat in n and 4 to 10 times the spectral bound. Its Gaussian null uses the sample eigenvalues, which the split itself inflates (Huang et al. 2015: the "sample" method is conservative). That traces to C4.

## R1 (loop 3): the descent gated by Kimes only; the border only labels (component C7, error E3)

Research card: [C7-search-control](component-research/C7-search-control.md). Written before the build, 2026-12-22.

**Chosen component:** the gate is Kimes p below the Meinshausen bar (the parent must pass), as in Kimes, Meinshausen and sc-SHC. Each kept half of size ≥ 5 gets a label: **bordered** if the split passes the round 8 width check and the half lasts ≥ 0.7, otherwise **borderless**. **Rejected:** CHOIR's bottom-up pruning (needs the classifier test, R2); pvclust-style independent node tests (loses the error control).

**Design (offline, no new runs).**
- Made-up data: the saved round 4 to 8 results (`results/a10/kaggle-dev-splits-7*.json`, 12 empty shapes plus planted boxes, d = 2, 5, 10, 22), as in `offline_nulls.py`.
- Real data: the saved frog node records (`results/a10/kaggle-dev-frogs-why-5200.json`, 4 repeats; every node of size ≥ 10 with p, bar, width, lasting, and the closest label group).
- A frog box "finds a species" if its closest label group is a species with Jaccard ≥ 0.8 (also shown at 0.6).
- On frogs the width is `wide_5` against 1 + √(8/22), and a half's lasting is the half's own record.

**Predictions.**
- **P1 (E3):** on frogs, the Kimes-gated descent reaches more species boxes (any label) than round 8, which stops at the top.
- **P2:** on made-up data, the **bordered** boxes of R1 find at least as many true boxes as round 8, with empty false at most 2 points higher (descending below a failed-border node can add bordered boxes in empty data).
- **P3:** the **borderless** label carries the empty-shape false finds: the borderless empty false rate is close to Kimes's (about 30%).
- **P4:** the species boxes found on frogs are mostly **borderless**. This is E4, made visible rather than hidden.

**R1 result** (offline, 1 s; `code/a13/r1_gate.py`, log `results/a13/log-r1-gate-dev.txt`).

| Rule | Empty false, d = 2 / 5 / 10 / 22 | True found, d = 2 / 5 / 10 / 22 |
|---|---|---|
| Round 8 | 6.1 / 1.0 / 0.5 / 0.8% | 77.3 / 87.7 / 89.2 / 92.6% |
| R1, bordered label | 15.5 / 3.3 / 1.8 / 1.7% | 77.6 / 87.7 / 89.2 / 92.6% |
| R1, borderless label | 34.8 / 30.6 / 29.6 / 30.2% | 1.5 / 1.0 / 0.2 / 0.1% |

Frogs (4 repeats; species found at Jaccard 0.8): round 8 finds 1 / 0 / 0 / 0; R1 finds 2 / 1 / 1 / 1, and only 1 of those 5 is bordered.

- **P1 held, weakly.** The Kimes-gated descent reaches a species in every repeat (round 8: one repeat), but still at most 2 of 10 species. **The Kimes gate itself stops after 6 to 10 kept halves**, so most species are never reached. This is no longer the border; it traces to **C4** (the conservative null, E13) or **C1** (the representation).
- **P2 failed.** Bordered empty false rises from 6.1% to 15.5% at d = 2 and from 1.0% to 3.3% at d = 5 (allowed: +2 points). Cause, from the shape table: descending below a borderless split of a ring, spiral, cross or curve gives pieces whose own splits look bordered (ring 84 / 352, spiral 85 / 272). The border check is **local**, so it is fooled once the shape has been cut. Traces to **C5** (a local border) under **C7** (the new descent). True finds gain nothing.
- **P3 held.** The borderless label carries the empty-shape false finds (about 30%) and almost no true planted box (≤ 1.5%).
- **P4 held.** 4 of the 5 frog species found are borderless.

**Lesson.** On the planted data the borderless label is almost pure noise. That is because **every planted box has a border** (E12), not because borderless levels are noise: on frogs, the borderless label is where the species are. **The borderless label cannot be judged with the current made-up data.** It needs groups that are real but have no gap (fixed-distance Gaussian groups, as in V5) next to the empty shapes. That is the validation set R2 needs.

## R2 (loop 3): a calibrated "change of process" test (component C8, error E4)

Research card: [C8b-change-of-process](component-research/C8b-change-of-process.md). Written before any scoring, 2026-12-22. All rules are top-down with the Kimes-style Meinshausen bar, as in R1, and keep halves of size ≥ 5.

| Rule | Decision at a node |
|---|---|
| kimes | p_spread < bar |
| round8 | p_spread < bar, width, lasting ≥ 0.7 (current) |
| **lastcal** | p_spread < bar **and** p_lasting < bar (lasting against one-Gaussian luck) |
| lastcal1 | p_spread < bar and p_lasting against one-peak luck < bar |
| lastonly | p_lasting < bar |

**Step A (offline):** saved rounds 4 to 8 (12 empty shapes, planted boxes). **Step B (one Kaggle run):** a new, saved, reusable **borderless validation set**. It has two equal Gaussian groups at fixed distances 3, 4, 5, 6 and 8 in d = 2, 5, 10, 22 (n = 240), with every node test saved so that any rule can be scored offline later. This fixes E12 for the rest of the loop.

**Predictions.**
- **Q1:** lastcal's empty false is at most half of Kimes's at d ≥ 5 (Kimes: about 30%).
- **Q2:** lastcal's true found on planted boxes is at least round 8's minus 3 points.
- **Q3 (step B):** lastcal finds both fixed-distance groups in ≥ 80% at dist 5 for d = 10 and 22, where round 8 fails (V5).
- **Q4 (risk):** rings and curves stay the largest false class under lastcal.

**R2 result, steps A and B** (offline scorer `code/a13/r2_rules.py`; logs `results/a13/log-r2-saved-dev.txt`, `results/a13/log-r2-borderless-dev-6600.txt`; the new borderless set is `results/a13/dev-borderless-6600.json`, 144 sets, 182 s local).

Two label variants (`k>lastcal`, `k>lastcal1`: Kimes gate, keep a half only where the calibrated lasting test passes) were **added after step A's first scores (post hoc)**. Step B is their first fresh check.

| Rule | Saved rounds: empty false, d = 2 / 5 / 10 / 22 | Saved rounds: true found | Borderless groups, dist 5: found, d = 2 / 5 / 10 / 22 | One Gaussian: any box |
|---|---|---|---|---|
| kimes | 35 / 31 / 30 / 31% | 79 / 89 / 89 / 93% | 1.00 / 1.00 / 1.00 / 1.00 | 0 / 24 |
| round8 | 6.1 / 1.0 / 0.5 / 0.8% | 77 / 88 / 89 / 93% | 1.00 / **0 / 0 / 0** | 0 / 24 |
| **lastcal** (gate) | 4.9 / 2.5 / 3.5 / 3.1% | **16 / 14 / 15 / 18%** | 1.00 / 1.00 / 1.00 / 1.00 | 0 / 24 |
| lastcal1 (gate, one-peak luck) | 1.7 / 0.8 / 1.3 / 2.7% | 16 / 14 / 15 / 18% | 1.00 / 1.00 / 1.00 / 1.00 | 0 / 24 |
| k>lastcal (label, post hoc) | 19 / 12 / 13 / 10% | 64 / 72 / 71 / 74% | 1.00 / 1.00 / 1.00 / 1.00 | 0 / 24 |
| k>lastcal1 (label, post hoc) | 8.2 / 5.4 / 5.8 / 6.5% | 62 / 71 / 71 / 74% | 1.00 / 1.00 / 1.00 / 1.00 | 0 / 24 |

At dist 4, every rule except round 8 finds 0.67 / 0.67 / 0.33 / 0.17 (round 8: 0.33 / 0 / 0 / 0). At dist 3, no rule finds anything.

- **Q1 held:** lastcal's empty false is 2.5 to 3.5% at d ≥ 5 (Kimes about 30%). It removes rings (94% → 3.4%), spirals (66% → 0%) and crosses (26% → 0%).
- **Q2 failed badly:** lastcal finds 14 to 18% of planted boxes (round 8: 88 to 93%).
- **Q3 held:** lastcal finds the borderless groups wherever Kimes does (dist 5 in all d), where round 8 finds nothing at d ≥ 5.
- **Q4 partly held:** curve (9.9%) and flat-long (22%) remain; rings do not.

**Why Q2 failed (traced).** At the root of a planted set, the boxes of one level are joined by **several binary merges at similar heights**: a 4-way level becomes 2 + 2. So the root split is no taller than its halves' splits; the root's lasting is 0.41 at 1 level and 0.78 at 2 levels, while the nodes that actually split into a true box have lasting 1.45. Used as a gate, the test correctly says "no change of process here" and stops before the level. As a label, 64% of true boxes pass the test, because some true boxes also sit inside a k-way merge.

**Root cause: a binary tree spreads one k-way level over several nodes, and a node-by-node test cannot see a level that is spread over a set of nodes.** GMYC does not test node by node: it fits **one switching depth across the whole tree** (the research card's lesson, not yet used). This is R5's job, which is now the main fix.

**No rule wins all three tests.** Round 8 wins on bordered planted boxes. lastcal wins on shapes and on borderless groups. Kimes is the only one that is never worse at finding.

## R5 (loop 3, moved up): one switching height across the whole tree (component C8, error E16)

Research card: [C8c-whole-tree-switch](component-research/C8c-whole-tree-switch.md). Written before the build, 2026-12-22.

**Design.**
- At a node (start: all items): Ward tree; G(k) = log(h_{k−1}/h_k) for k = 2 … K, where K = min(12, size/5).
- T = max over k of G(k). p = share of 60 one-Gaussian luck sets (node eigenvalues, re-clustered) with T ≥ the observed T, using add-one counting.
- If p < 0.05 × (size − 1)/(N − 1) (Meinshausen bar), cut at the best k, keep the groups of size ≥ 5, and repeat inside each.

**Validation on everything.** New development data, the same makers:
- planted boxes (1 to 3 levels, d = 2 / 5 / 10 / 22, n = 240);
- the 12 empty shapes;
- the borderless pairs (dist 3 / 4 / 5 / 6 / 8);
- frogs (12 syllables per recording).

Scores:
- empty: any group;
- planted: true boxes matched at overlap 0.9;
- borderless: both groups found;
- frogs: species matched at Jaccard 0.8.

Seeds 6800 onwards.

**Predictions.**
- **S1:** planted true found ≥ 80% at d ≥ 5 (lastcal gate: 14 to 18%; round 8: 88 to 93%).
- **S2:** empty false ≤ 10% at every d.
- **S3:** borderless groups found at dist 5 in ≥ 80% at every d.
- **S4:** frogs: more species found per repeat than round 8 (0 to 1). Expected low anyway, because frog species are close (GMYC's known weakness).

**R5 result** (`code/a13/r5_switch.py`, four parts run in parallel, 10 to 35 s each; logs `results/a13/log-r5-{planted,empty,borderless,frogs}-dev.txt`. The first run, with the bug below, is kept in `results/a13/r5-first/`).

**Implementation error found and fixed (traced to the implementation, not the design).** The first version counted p as (1 + exceedances)/(B + 1) with B = 60, so p could not go below 1/61 ≈ 0.016. The Meinshausen bar is below that for every group under about 78 items, so small groups could never pass, and level 3 found only 45 to 58%. Fixed with Kimes's normal fit to the luck statistics. Level 3 rose to 72 to 86%. Predictions are judged on the fixed version.

| Data (seeds 6800 to 6803, 12 repeats; frogs 4) | d = 2 | d = 5 | d = 10 | d = 22 |
|---|---|---|---|---|
| Planted, true found (levels 1 / 2 / 3) | 100 / 88 / 86% | 100 / 77 / 75% | 100 / 75 / 72% | 100 / 71 / 76% |
| Empty shapes, any group | 25.0% | 15.3% | 17.4% | 18.1% |
| Borderless, both found at dist 4 / 5 | 8/12, 12/12 | 10/12, 12/12 | 6/12, 12/12 | 4/12, 12/12 |
| One Gaussian, any group | 0/12 | 0/12 | 0/12 | 0/12 |

Frogs: **no group in any of 4 repeats.**

- **S1 failed, narrowly:** 75 to 78% of planted boxes at d ≥ 5 (needed 80%). This is a big gain over the node-by-node lastcal gate (14 to 18%), so **E16 is mostly fixed**. Round 8 is still better on bordered planted boxes (88 to 93%).
- **S2 failed:** empty false 15 to 25%. Crosses are the largest part (8 to 11 of 12 at every d), then rings and curves.
  - A cross is two bars crossing. The switch test reads it as two populations, which is arguably true, but our definition labels it empty. The definition is not changed after the result.
- **S3 held:** borderless groups at dist 5, 12/12 at every d. At dist 4 it does better than Kimes in R2 at d = 5 (10/12 against 0.67).
- **S4 failed: zero frog groups.** Traced: at the frog root the switch statistic is **lower** than for one Gaussian with the same spread (T 0.36 against 0.47 ± 0.11, z −1.07). The top merge heights fall smoothly (74.8, 63.6, 44.4, 38.9, 34.7, …), so there is no change of process. The top 2-way cut does separate one family-0 block (129 + 9 items), but it is not taller than the rest.

**What R5 says about the frogs (the main E4 question).** The species are real: their regroup z grows with data (V4). But in standardised syllable features the Ward tree shows **no switching height at all**: not node by node (R1, R2), and not across the whole tree (R5). No decision rule can read a level off a tree that does not contain it. The fault is upstream, in **C1 (representation: syllables, each recording a batch)** and **C2 (the Ward tree)**. That makes R3 (recordings as units) and R4 (re-representation inside a branch) the main job.

**R2 step C, frogs** (Kaggle `levels-dev-r2frogs`, 70 s, `results/a13/kaggle-dev-r2frogs-6700.json`, log `results/a13/log-r2-frogs-dev.txt`). Kept halves / species found at Jaccard 0.8, over 4 repeats:

| Rule | Repeats 1 / 2 / 3 / 4 |
|---|---|
| kimes | 4/1, 14/1, 10/0, 6/1 |
| round8 | 1/1, 0/0, 0/0, 0/0 |
| every calibrated-lasting rule (gate or label) | 0 to 2 halves, 0 species |

This agrees with R5 (E18): nothing in the frogs' syllable tree looks like a change of process.

## R3 (loop 3): recordings as units, pseudobulk (component C1, errors E18 and E5)

Research card: [C1-units](component-research/C1-units.md). Written before the build, 2026-12-22.

**Design.**
- One point per recording: the mean of its standardised syllables, 60 points in 22 features, then standardised again.
- Run splits.study (all luck models) and score kimes, round8, lastcal, k>lastcal1; run the R5 whole-tree switch.
- Found = a kept group matching a species (or genus, or family) at Jaccard 0.8 over recordings.
- 4 seeds for the luck draws (6900 to 6903).
- Rules are unchanged, so their made-up validations stand. The new piece is the averaging, which cannot be checked on made-up data without batches. **This is said as a limit.**

**Predictions.**
- **T1:** Kimes finds more species than at syllable level (0 to 1 per repeat), out of the 6 findable.
- **T2:** the R5 switch finds at least one level on recording means (on syllables it found none).
- **T3:** round 8 still finds few. With 60 points in 22 features, the nearest-neighbour spacing is wide (E11).

**R3 result** (`code/a13/r3_units.py`, 4 seeds in parallel, logs `results/a13/log-r3-units-690{0..3}.txt`; separation check `results/a13/log-r3-separation-dev.txt`). On the 60 recording means, **no rule kept any group, in any seed**: Kimes, round 8, lastcal, k>lastcal1 and the R5 switch.
- **T1 failed:** 0 species (syllable level: 0 to 1).
- **T2 failed:** the R5 switch found nothing.
- **T3 held:** round 8 found nothing, but trivially.

**Traced, with a measurement.** The centre distance between species was measured in within-species noise units (the root of the mean within-species variance per feature; this uses the labels, as a check only).

| Points | Species used | Nearest other species, per species (noise units) | All pairs, median |
|---|---|---|---|
| Recording means (60) | 6 with ≥ 5 recordings | 3.36, 3.36, 3.93, 3.93, 5.28, 6.93 | 6.51 |
| Syllables (7,195) | 10 | 2.86, 2.86, 3.01, 3.01, 3.48, 3.80, 3.99, 4.56, 4.88, 5.83 | 5.51 |

R0's detection limit for Kimes (two equal groups, found in 80%) is a distance of **5 to 6** at n = 60, d = 22. Most frog species sit **3 to 4** units from their nearest neighbour, in a crowded ten-group mixture. **The frog species are below the detection limit.** This is not a fault of the level decision (C8), the border (C5) or the unit (C1). It is what the I15 detection-limit map predicts. The supervised regroup test (V4, z 21) sees them only because it is given the grouping.

**What would move the limit (the next job).**
- **C4, the luck model (E13):** Kimes's limit is 4 to 10 times the spectral bound (about 1 to 1.6). The frogs' 3 to 4 units sit exactly in that gap. SigClust's soft-threshold eigenvalue estimate (Huang et al. 2015) was made for this: the plain "sample" estimate is conservative.
- **Dimension:** the bound grows like (d/n)^¼, so fewer, better directions help (PCA inside the branch: R4).

## R4 (loop 3, re-aimed): moving the detection limit (component C4, errors E13 and E19)

Research card: [C4-luck-model-limit](component-research/C4-luck-model-limit.md). Written before the build, 2026-12-22.

**Design.** A root test plus Kimes-style descent (Meinshausen bar, normal-fit p, B = 50, kept groups ≥ 5), with the spread statistic and the following luck models:
- **sample** (current);
- **hard** and **soft** threshold, with σ_N = MAD of the centred entries / 0.6745;
- **pca** (keep the directions above σ_N²(1 + √(d/n))², then sample eigenvalues);
- a comparison component, **gmm** (Gaussian mixture, full covariance, k = 1 to 12 by BIC; the root "passes" if k > 1).

**Validation.**
- Borderless pairs: dist 2, 3, 4, 5, 6; d 2, 5, 10, 22; n 60 and 240; one Gaussian as control.
- Empty shapes: 12 kinds × 4 d.
- Planted boxes: levels 1 to 3.
- Frogs: 4 syllable repeats.

All at 8 repeats, seeds 7500 onwards, run as parallel parts.

**Predictions.**
- **U1:** soft lowers the 80% limit at d ≥ 10 from 5 to at most 4 (n = 240).
- **U2:** one-Gaussian false stays ≤ 5% for sample, soft and pca.
- **U3:** empty-shape false rises above sample's for hard and soft. Shapes are non-Gaussian, and Kimes's H1 counts them as structure.
- **U4:** on frogs, soft or pca finds more species than sample.

**R4 result** (`code/a13/r4_limit.py`, parallel parts of 2 to 90 s; logs `results/a13/log-r4-*.txt`; seeds 7500 to 7503).

Borderless pairs, both groups found, 8 repeats:

| n, d | dist 4: sample / hard / soft / **pca** | dist 5: sample / soft / pca | One Gaussian false: sample / hard / soft / pca |
|---|---|---|---|
| 60, 2 | 5 / 5 / 5 / **6** | 8 / 8 / 8 | 0 / 0 / 0 / 0 |
| 60, 5 | 5 / 6 / 6 / **8** | 8 / 8 / 8 | 0 / 0 / 0 / 0 |
| 60, 10 | 2 / 4 / 4 / **6** | 7 / 7 / 8 | 0 / 0 / 0 / 0 |
| 60, 22 | 0 / 3 / 3 / **5** | 7 / 8 / 8 | 0 / 0 / 0 / 0 |
| 240, 2 | 6 / 6 / 6 / 6 | 8 / 8 / 8 | 0 / 1 / 1 / 0 |
| 240, 5 | 6 / 6 / 6 / 6 | 8 / 8 / 8 | 0 / 0 / 0 / 0 |
| 240, 10 | 4 / 4 / 4 / **8** | 8 / 8 / 8 | 0 / 0 / 0 / 1 |
| 240, 22 | 3 / 3 / 3 / **6** | 8 / 8 / 8 | 0 / 0 / **2** / 0 |

At dist 3, at most 3/8 for any model. At dist 2, nothing.

| | sample | hard | soft | pca | gmm (BIC) |
|---|---|---|---|---|---|
| Empty shapes, any group, d = 2 / 5 / 10 / 22 | 36 / 29 / 29 / 22% | 44 / 42 / 40 / 35% | 44 / 42 / 39 / 31% | 33 / 29 / 25 / 24% | 83 / 67 / 38 / 13% (2 repeats) |
| Planted, true found, d = 2 / 5 / 10 / 22 | 90 / 94 / 97 / 93% | 99 / 100 / 100 / 100% | 99 / 100 / 100 / 100% | 94 / 95 / 99 / 96% | 56 / 55 / 39 / 34% |
| Frogs, groups / species per repeat | 10/1, 6/1, 6/1, 12/1 | 36/2, 38/1, 50/2, 60/1 | 42/2, 56/3, 40/1, 46/1 | 4/1, 6/1, 14/1, 6/1 | not run |

The Gaussian mixture keeps groups for one Gaussian 7/8 at n = 60, d = 10, and 8/8 at d = 22.

- **U1 failed for soft:** at n = 240 and d ≥ 10, soft finds the dist-4 pair 4/8 and 3/8, the same as sample. **Fewer directions (pca) does what soft was expected to do:** 8/8 and 6/8, and at n = 60 it is the best model at every d. Soft and hard help only at n = 60, d ≥ 10.
- **U2 held for sample and pca** (0 and 1 of 64), **not for soft:** 3 of 64, including 2/8 at n = 240, d = 22.
- **U3 held:** hard and soft raise empty false by 8 to 13 points, while pca lowers it slightly.
- **U4 weakly held for soft:** 1 to 3 species instead of 1, but with 40 to 56 groups per repeat, almost all of them not species (recording boxes, E5). pca finds the same 1 species as sample.
- **The comparison component failed** (Gaussian mixture + BIC, the Dalmaijer et al. 2020 recommendation). With full covariances in 10 or more features and 60 points, BIC calls one Gaussian several groups. Their simulations used lower dimensions. Not adopted.

**Conclusion of R4.** Fewer directions (PCA to the directions above the noise edge) is the only change that moves the limit down (dist 5 → 4 at d ≥ 10) without adding false groups on one Gaussian or on shapes. It is a clean candidate for the main rule. **No luck model reaches the frogs' 3-unit species.** At that separation, the two-group test has at most 3/8 power in every setting here.

## R6 (owner's request, 2026-12-22): animals, where old splits should overlap less

The owner's idea: groups that split long ago should overlap less, so their levels should be easier to find.
- Correction agreed in discussion: what counts is time in **generations**, so long lifespans slow change down.
- Trait data also suffers from **convergence** (bats and birds both fly).

**Data, licences checked.** Both are downloaded only on Kaggle.
- **UCI Zoo**: 101 animals, 16 yes/no traits plus number of legs, 7 classes. CC BY 4.0. DOI 10.24432/C5R59V. Creator Richard Forsyth.
- **PanTHERIA 1.0** (Jones et al. 2009, Ecology 90:2648): mammal species traits, taxonomy order → family → genus. **CC0**, figshare 10.6084/m9.figshare.3531875.
- The bird data (AVONET) stays untouched, as the candidate test set.

**Rules fixed before looking (PanTHERIA).**
- Life-history and ecology columns only. Geography and climate columns are dropped: names containing GR_, AET, PET, Temp, Precip or HuPop.
- Keep columns with ≤ 50% missing (−999 = missing). Keep only species complete on those columns.
- Log any all-positive column whose max/min > 100, then standardise.
- Levels scored: order, family, genus, for groups with ≥ 5 species.

**Measures, as in R3 and R4.**
- Separation: each group's distance to its nearest other group, in within-group noise units, compared with the detection limit of 5 (4 with pca).
- Found: a kept group matching a known group at Jaccard 0.8, under Kimes sample, Kimes pca and the R5 switch.

**Predictions.**
- **Z1 (Zoo):** most classes sit ≥ 5 units from their nearest class, and the rules find at least 4 of the 7 classes.
- **P1 (PanTHERIA):** the share of groups above the limit falls from order to family to genus.
- **P2:** the share of groups found falls in the same order (older levels found more often).
- **P3 (convergence):** some orders sit below the limit despite their age. The run reports which ones.

**R6 result** (Kaggle `levels-dev-animals`, 44 s, seed 7600; log `results/a14/log-animals-dev.txt`).

**UCI Zoo.** The 6 classes with ≥ 5 animals all sit **5.2 to 6.1 noise units** from their nearest class (fish 6.1, bird 6.0, mammal 6.0, reptile 6.0, insect 5.2, other invertebrates 5.2): above the limit, as Z1 predicted. But the rules found only 1 (sample: mammals), 2 (pca: birds, mammals) and 0 (switch) of 6.
- **Z1 half held:** the classes are separated, but they are not found.
- Not yet traced. Suspects:
  - the data are yes/no traits with many identical rows (not Gaussian; the noise-unit measure is crude here);
  - the groups are very unequal (41 mammals against 4 or 5 amphibians);
  - the matching needs Jaccard 0.8.

**PanTHERIA.** The column rule fixed before looking (keep columns with ≤ 50% missing) **left only 2 traits**: adult body mass (35% missing) and habitat breadth (50%). That gives 2,360 species, with nearest-group distances of 0.31 (orders), 0.22 (families) and 0.11 (genera) noise units, and nothing found.
- Every other life-history trait is 54 to 100% missing: litter size 54%, diet breadth 60%, longevity 81%, gestation 75%.
- **P1 to P3 cannot be judged.** This is a data-scarcity failure (the owner's topic 2), not a method result. Two traits cannot tell 21 orders apart.
- Any looser column rule would be chosen after seeing this, so it would be post hoc.

## R7 (owner's request, 2026-12-22): do published methods succeed where ours fails?

**Question.** On the same data and the same scoring, do established methods find the levels? If yes, the fault is our pipeline. If no, it is the data or the features.

**Methods.** These are Python implementations of published methods. The original R packages (sigclust2 for Kimes, sc-SHC, CHOIR) are not installed; this is said as a limit.

| Method | Reference |
|---|---|
| k-means, k by silhouette | standard; CHOIR uses silhouette for its parent clusters |
| k-means, k by gap statistic (20 reference sets, uniform in the PCA box) | Tibshirani, Walther & Hastie 2001 |
| Gaussian mixture (diagonal), k by BIC | Dalmaijer et al. 2020 |
| HDBSCAN (min cluster size 5) | Campello et al. 2013, scikit-learn |
| Ward, k by Calinski–Harabasz | classic |
| Average linkage, k by silhouette (Hamming distance on Zoo) | common in Zoo clustering papers |
| PCA (10) → kNN graph (15) → Louvain | the standard single-cell pipeline that sc-SHC and CHOIR benchmark against |
| ours: Kimes sample, Kimes pca, R5 switch | this project |
| **oracle:** k-means given the true number of groups | is the grouping in the data at all? |

**Data.**
- UCI Zoo (class).
- Frogs: 4 repeats of 12 syllables per recording; species, genus, family.
- Controls, 4 repeats each: one Gaussian (n 240, d 10), a ring (d 2), and two Gaussians 5 apart (d 10).

**Scores.** k chosen; ARI with each known level; groups found at Jaccard 0.8.

**Predictions.**
- **B1:** on Zoo, at least one published method finds ≥ 4 of 6 classes. If so, the Zoo failure is our pipeline.
- **B2:** on frogs, no automatic method finds more than 3 of 10 species in a repeat. The oracle's species ARI stays below 0.5, because the information is weak.
- **B3:** some published methods (HDBSCAN, mixture, Louvain) report groups in one Gaussian or a ring. Finding more is not the same as being right.

**R7 result** (Kaggle `levels-dev-baselines2`, seed 7700; log `results/a14/log-baselines-dev.txt`).
- On the one-Gaussian controls, "found 1/1" with k = 1 means correctly no split. Ours reports k = 0 there (no kept group), which is the same answer; ARI 1.00 is the reading to use.
- R5 switch ARIs come from its finest kept groups.

| Method | Zoo: k, ARI, classes found / 6 | Frogs species: ARI per repeat, found ≤ | One Gaussian: groups reported (4 repeats) | Ring: k (4 repeats) | Two Gaussians 5 apart: found |
|---|---|---|---|---|---|
| oracle k-means (true k) | 7, **0.79** | 0.49, 0.49, 0.53, 0.34 | | | |
| k-means + silhouette | 12, 0.53, 2 | 0.49, 0.49, 0.49, 0.46; 2 | k 12, 8, 2, 11 | 3, 4, 5, 6 | 4/4 |
| k-means + gap | 9, 0.67, 2 | 0.49, 0.49, 0.47, 0.34; 1 | **1 (correct)** | 6, 7, 3, 6 | 4/4 |
| mixture + BIC | 12, 0.46, 1 | 0.37 to 0.41; 1 | **1 (correct)** | 7, 4, 4, 6 | 4/4 |
| HDBSCAN | 6, 0.39, 2 | 0.24 to 0.33; 1 | 0 to 2 | 11, 11, 13, 8 | **0/4** |
| Ward + Calinski–Harabasz | 4, **0.87**, 2 | 0.11 to 0.12; 1 | k 2, 2, 2, 3 | 12, 12, 10, 12 | 4/4 |
| average (Hamming) + silhouette | 9, **0.85, 4** | 0.00; 0 | k 2 always | 3, 4, 4, 6 | 4/4 |
| kNN + Louvain | 4, **0.81**, 2 | 0.44 to 0.52; 1 | k 6 to 7 | 7, 8, 7, 7 | 3/4 |
| **ours: Kimes sample** | 2, 0.45, 1 | 0.23 to 0.29; 1 | **none (correct)** | 0, 0, 14, 6 | 4/4 |
| **ours: Kimes pca** | 2, 0.31, 1 | 0.17 to 0.47; 2 | **none (correct)** | 6, 4, 4, 10 | 4/4 |
| **ours: R5 switch** | 0, 0.00, 0 | 0; 0 | **none (correct)** | 0, 3, 6, 0 | 4/4 |

- **B1 held: on Zoo the fault is ours.** Average linkage with Hamming distance finds 4 of 6 classes (ARI 0.85). Ward + Calinski–Harabasz reaches ARI 0.87 with 4 groups, using **the same Ward tree we use**. Our tests stop after the first split (k = 2) or make none (switch).
  - The structure is in the tree. **Our decision rule refuses to go down it.**
  - Traced to **C4**, the luck model: a Gaussian null on 101 yes/no rows with many duplicates is the wrong "one population". Plus the Meinshausen bar: groups of 5 to 13 out of 101 face a bar of 0.002 to 0.006.
- **B2 held: on frogs it is the data.** No method finds more than 2 of 10 species in any repeat. **Even k-means told the true number of species reaches only ARI 0.34 to 0.53.** Our ARIs (0.17 to 0.47) sit inside the published range.
- **B3 held: the published methods "find" groups that are not there.**
  - In one Gaussian: k-means + silhouette (k 2 to 12), Ward + CH (2 to 3), average + silhouette (2), Louvain (6 to 7).
  - **Every** published method cut the ring into 3 to 13 groups. HDBSCAN missed the two clean Gaussian groups in all 4 repeats.
  - Only the gap statistic and BIC gave one group for one Gaussian, and they cut the ring too.
  - **Ours is the only family that never splits one Gaussian.** Kimes sample left the ring whole in 2 of 4 repeats and the switch in 2 of 4.

**Overall.**
- Ours is the best calibrated: no false groups on Gaussians, fewest on rings.
- On clean data it is equal to the others.
- On frogs it is equal: everyone fails because the information is weak.
- **On Zoo it is clearly worse.** It under-calls on small discrete data whose Ward tree is right.

## Q2 (loop 4): a luck model of the right data type, Gaussian copula with empirical margins (component C4, error E21)

Research card: [C4b-luck-of-the-right-type](component-research/C4b-luck-of-the-right-type.md). Written before the build, 2026-12-22.

**Design.**
- Kimes-style descent, as in R4: spread statistic, Meinshausen bar, normal-fit p, B = 50, kept groups ≥ 5.
- Luck model **copula**: inside each node, normal scores of ranks → correlation (with a small ridge) → correlated Gaussian draws → each feature mapped back through its empirical quantiles in that node.
- Compared with **sample** (the current Gaussian).

**Validation, everything.**
- Zoo (Kaggle).
- Two new yes/no controls, n = 101, d = 16, 8 repeats each:
  - (a) one population: a single correlated Gaussian thresholded at random levels;
  - (b) 4 planted yes/no classes with different "yes" profiles.
- One Gaussian, the 12 empty shapes, borderless pairs at dist 4 and 5 (d 10), planted boxes (levels 1 to 3, d 10).
- Frogs, 4 repeats.

**Predictions.**
- **C1:** Zoo: copula finds ≥ 3 of 6 classes (sample: 1).
- **C2:** one-population yes/no control: copula false ≤ 10%.
- **C3:** Gaussian data: copula ≈ sample (one Gaussian false ≤ 5%; borderless and planted within 10 points).
- **C4:** planted yes/no classes: copula finds more than sample.
- Shapes: no prediction; reported.

**Q2 result, local parts** (`code/a14/copula.py`; logs `results/a14/log-q2-{binary,gauss,shapes}.txt`; 1 to 8 s each).

| Data | sample (Gaussian luck) | **copula (right margins)** |
|---|---|---|
| One Gaussian, d 10 (8 repeats) | 0 false | 0 false |
| Two Gaussians 4 and 5 apart, d 10 | 16/16 found | 16/16 found |
| Planted boxes, d 10, finest level | 55/55 found | 55/55 found |
| Ring, d 2 (6 repeats) | 6/6 false | **0/6** |
| Curve | 6/6 | **0/6** |
| Flat-long | 5/6 | **0/6** |
| Skewed | 2/6 | **0/6** |
| Spiral | 5/6 | 2/6 |
| Cross | 2/6 | **5/6** (worse) |
| Yes/no one population (n 101, d 16) | 0/8 false | 1/8 false |
| Yes/no 4 planted classes | 1 class found in 8 repeats | 1 class found (groups kept in 5 repeats, but not the classes) |

- **C3 held:** on Gaussian data the copula is identical to sample.
- **C2 narrowly failed:** 1/8 = 12.5% (allowed 10%).
- **C4 failed:** neither model finds the planted yes/no classes. These have 25 animals each with random yes-rates, so they may be below the yes/no detection limit; not measured yet.
- **The unplanned finding is large.** With each feature's own distribution kept, the luck model **removes the ring, curve, flat-long and skewed false finds** (19 of 19 → 0) **without losing any Gaussian level.**
  - A ring's features have two-peaked margins. The Gaussian null cannot make that; the copula null can. So "a ring looks like structure" was largely **a wrong-margins problem in C4**.
  - The cross gets worse (2 → 5 of 6). Its margins are a narrow peak plus a wide plateau, so the copula's version of it is spread out, and the real cross looks more clumped than that.

**Q2 result, Kaggle parts** (`levels-dev-copula`, log `results/a14/log-q2-zoo-frogs.txt`).
- Zoo, 4 luck seeds: sample keeps 2 groups and finds 1/6; copula keeps 6 groups and finds **2/6**. **C1 failed** (needed 3).
- Frogs: sample finds 1 to 2/10 species, copula 1/10.

**A conflict found while building system version 1 (E22).** Copula luck plus the noise-edge directions (R4) finds 7 of 59 planted boxes (2 levels, d 10, 6 seeds). Without the directions it finds 56/59.
- Traced: after PCA, a group split lies along one axis, so that axis's own distribution is two-peaked. A luck model that **keeps each feature's distribution keeps the groups too**, and the test loses its power.
- The same thing explains the cross (5/6 false) and Zoo, where a single yes/no feature such as "feathers" is almost a class.
- **A margin-keeping null cannot tell "two groups seen along one feature" from "a ring seen along one feature"**: both have two-peaked margins. The difference lies only in the joint shape.
- **Decision** (the R1 lesson again: labels, not gates): the gate stays the Gaussian luck model on the noise-edge directions (R4). The copula test becomes a **label**: "explained by the feature margins". That label is ambiguous by construction, and the system says so.
