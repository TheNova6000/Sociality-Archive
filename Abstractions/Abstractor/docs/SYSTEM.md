# The level finder: system version 1 (2026-12-22)

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Code: [`code/system/levels_v1.py`](../code/point_system/levels_v1.py) (one entry point, `find_levels(X, units=None, seed=0)`). Validation: [`code/system/validate_v1.py`](../../code/system/validate_v1.py). Logs: `results/system/`.

**Two bookmarks** (the owner's naming, 2026-12-22):
- **[generality]**: thought through by hand by the owner and Claude **before** experimenting: definitions, principles, pre-registered rules.
- **[experiment]**: what Claude tried in order to make the system work somehow. Each one keeps its evidence, so it can be discussed and promoted to generality, or dropped.

## 1. What the system is for [generality]
- Find **levels of abstraction** automatically: zoom out along a tree of nested groups, and at each split compare **order** (spread between groups) with **disorder** (spread inside groups).
- Keep a split only when it beats what **luck** gives for one population.
- Later, check whether the same levels hold in other branches (the core question, agreed 2026-12-22; [research-plan](../../docs/research-plan.md) "Working definition of a level").
- **A level is only claimed for a group of items, never for one item** (owner, I15).
- **Every claim comes with its detection limit**: what this amount of data could and could not have seen.

## 2. The pipeline, component by component

| Step | Component | What it does | Tag | Evidence that chose it |
|---|---|---|---|---|
| 1 | C1 units | Optional: one point per unit (e.g. recording), the mean of its items (pseudobulk) | [experiment] | R3; Squair 2021, Hurlbert 1984 ([card](../../docs/component-research/C1-units.md)) |
| 2 | C1 scale | Standardise each feature | [generality] | A09 design |
| 3 | C1b directions | **Inside each node**, keep only the principal directions whose variance is above the noise edge σ²(1 + √(d/n))² | [experiment] | R4: limit 5 → 4 noise units at d ≥ 10, no extra false finds. Computing them once at the root made false splits (v1 first run); per node follows sc-SHC ([card](../../docs/component-research/C4-luck-model-limit.md)) |
| 4 | C2 tree | Ward hierarchical clustering | [generality] | A09, V6 (most robust with unequal spreads) |
| 5 | C3 statistic | Spread of the top split = h²/2 over total spread (= 1 − Kimes's cluster index) | [generality] | Survey 12 (shown equal to Kimes to 10 digits) |
| 6 | C4 luck | One Gaussian with the node's eigenvalues, 50 draws, re-clustered, normal-fit p-value. **v1.1: if every feature has ≤ 10 values (discrete data), use the copula luck model on the original features instead** | [generality] (Kimes 2017); the discrete switch is [experiment] | Survey 12; the count p-value was replaced by the normal fit after E17 |
| 7 | C7 search | Top-down. Go below a split only if p is below the Meinshausen bar 0.05·(size − 1)/(N − 1) | [generality] (Kimes, Meinshausen) | R1: every published method gates on significance only ([card](../../docs/component-research/C7-search-control.md)) |
| 8 | C8 labels | Each kept half gets labels, **never used as gates**:<br>**bordered** (gap5 width ≥ 1 + √(8/d) and lasting ≥ 0.7);<br>**change** (split height over the halves' splits, beating luck: the GMYC idea);<br>**margins** (also beats a luck model that keeps each feature's own distribution) | [experiment] | R1, R2, Q2 ([C8](../../docs/component-research/C8-level-evidence.md), [C8b](../../docs/component-research/C8b-change-of-process.md), [C4b](../../docs/component-research/C4b-luck-of-the-right-type.md)) |
| 9 | I15 limit note | States the separation (noise units) below which groups cannot be found reliably at this n and number of directions | [experiment] (the table is rough) | R0, R4 |

## 3. How well version 1 works (development data only; seeds 7901 to 7904; `results/system/log-v1-*.txt`)

| Test family | Result | Verdict |
|---|---|---|
| One Gaussian (d = 2, 10, 22) | 0 false in 18 sets | Works |
| Two Gaussian groups 5 or 6 apart, d 10 and 22 | 48/48 found, 0 false groups | Works |
| Two groups 4 apart, d 22 | 12/12 found, 0 false | Works |
| Two groups 4 apart, d 10 | 6/12 found; false groups in 3 of 6 sets | At the limit |
| Two groups, d 2 | 4 to 6 of 12 found; false groups in 2 to 5 of 6 sets | **Weak** |
| Planted levels, d 10 | 17/17, 57/57, 155/173 found (1, 2, 3 levels) | Works |
| Planted levels, d 22 | 24/24, 48/48, 154/171 | Works |
| Planted levels, d 2 | 13/19, 46/51, 123/135 | Mostly |
| Empty shapes, d 10 | false in 5 of 48 sets (flat 2, heavy 1, ring 1, spiral 1) | Mostly |
| Empty shapes, d 2 | ring 4/4, spiral 4/4, curve 3/4, cross 2/4, round 1/4 sets with false groups | **Fails on rings, spirals, curves** |
| Yes/no data, one population / 4 classes (n 101) | 1/8 false; 0/32 classes found | **Fails** (yes/no detection limit not measured) |

**Do the labels separate real from false groups?**
- **Bordered:** yes in 10+ features (real groups 99 to 100% bordered, false groups 0 to 17%); no in 2 features (false groups 70 to 100% bordered).
- **Change:** weaker (real 58 to 85%, false 0 to 17% at d ≥ 10).
- **Margins:** no power now. With per-node directions there are only 1 to 2 directions per node, and a luck model that keeps each direction's own distribution then keeps the groups too (E22).

## 4. Real data (v1.1 results are in the changelog below: Zoo gives mammals, then fish, amphibians and reptiles against birds, insects and invertebrates)
- Frogs: the species sit 3 to 4 noise units apart, below the limit. Every method fails, even k-means told the true number of species (R3, R7).
- Zoo: the classes sit 5 to 6 noise units apart, and published methods do better than ours there (R7, E21).
- The run with the fixed system is `levels-dev-system1b`; see the [changelog](#changelog). The run with root-only directions found Zoo 2/6 classes and frogs 1/10 species per repeat.

## 5. Known limits, each traced to a component ([component map](../../docs/Component-Map.md))
1. **Rings, spirals and curves in 2 features** are still called levels, and they get the "bordered" label (C5 is local; E14). A margin-keeping null removes them, but it also removes real groups that show along one direction (E22). **Open.**
2. **Yes/no data** (C4: the Gaussian luck model is the wrong data type; the copula only helps partly; E21).
3. **Below about 4 to 5 noise units nothing works**, ours or published (E19). The system reports this limit instead of hiding it.
4. **Groups that live in one feature of many are hidden by per-feature standardising** (C0 scaling; E29, loop 5 X43 to X49, X82). `scale='nn'` finds them (52 of 72 against 6 of 72); not the default, owner decision (e).
5. **The tree stops before the true number of classes** (E35, X92 to X94): the luck test lacks power on overlapping, elongated classes (penguins Adelie + Chinstrap p 0.06 to 0.31), not the bar.
6. **The Gaussian luck model lets rings, curves and flat shapes pass** (E34, X62, X88). The one-hump-margin model (C10) removes 70% of them but loses real classes.
7. **The evidence filter does not carry over to fresh sets** (X77): on the panel it removed 22 of 23 false groups, on 4 fresh sets 15 of 38.
8. **Transfer across branches needs each branch to find its levels** (E33, X83 gas).

## 6. Which [experiment] items need the owner's view before they become [generality]
- E1. Per-node noise-edge directions (step 3).
- E2. Labels instead of gates (step 8): the idea that one gate (luck) decides and everything else only describes.
- E3. Pseudobulk units (step 1).
- E4. The detection-limit note and its rough table (step 9).

## Changelog
- **v1, first run (root-only directions)** [experiment]: false splits inside Gaussian halves. Results are kept in `results/system-v1-global-directions/`.
- **v1 (per-node directions)**: the table above.
- **v1.1 (05:12), data-type switch** [experiment]: if every feature has ≤ 10 distinct values, the data are treated as discrete. The gate then uses the copula luck model on the original features, with no PCA. Continuous data are unchanged (validation identical; `results/system/log-v11-gauss.txt`).
  - **Why** (`results/system/log-zoo-why.txt`): at Zoo's 60 non-mammals, Gaussian luck gives p = 0.099 (bar 0.03, stop), while the copula gives p = 0.0003. On yes/no data the copula is the right "one population" (sc-SHC's lesson: match the null to the data type). On continuous data after PCA it erases groups (E22).
  - **Zoo on v1.1** (`results/system/log-v11-real.txt`): **mammals (41/41, bordered)**, then the 60 others split into **fish, amphibians, reptiles (22)** and **birds, insects, invertebrates (38)**. Still 1 of 6 classes at Jaccard 0.8, but a level deeper, and the deeper level is a sensible trait grouping (water and cold-blooded against airborne and many-legged) rather than a label level.
  - Nodes under about 40 animals do not pass. With n = 101 the Meinshausen bar there is 0.005 to 0.02, and the diagnostic's p-values are 0.1 to 0.8. **This is a sample-size limit.**
  - Zoo has only 59 distinct rows among its 101.
- **A badly designed control, found and said:** the "yes/no 4 planted classes" control sits only 3.0 noise units apart (range 1.8 to 4.5; even k-means told the true number of classes reaches ARI 0.31 to 0.75; `results/system/log-binary-separation.txt`). It was below the detection limit from the start, so its 0/32 says nothing about the method. A yes/no control above the limit is still needed.
- **v1.2 (05:10), stop when no direction clears the noise edge** [experiment], **REJECTED**:
  - Gains: removes every 2-feature ring, spiral and curve false find.
  - Costs: planted levels in 2 features fall 46/51 → 5/51, and two groups 4 apart in 2 features 4/12 → 0/12.
  - Cause (E24): with only 2 eigenvalues, the "noise level" (their median) is their average, so a real signal direction rarely clears the edge. The noise-edge estimate needs many features.
  - Logs: `results/system-v12-rejected/`. Reverted; v1.1 reproduces v1 exactly on continuous data (checked with diff, 05:11).

## Current version: v1.3 (see the end of this file); v1.1 kept as `dirs='node'`

## v1.3 (06:19), from loop 5 [experiment]
**Change:** at every node, the split is tested in two views: the node's noise-edge directions (as in v1.1) and all features. It is kept if either passes at half the bar (Bonferroni for the two tries). Switch: `dirs='both'` (now the default); `dirs='node'` reproduces v1.1 exactly (checked by diff).

**Evidence** ([experiment-log-loop5.md](../../docs/experiment-log-loop5.md), X6, X13, X19, X24):

| Check | v1.1 | v1.3 |
|---|---|---|
| Real panel, 9 public sets, 43 classes; classes found per seed, 5 seeds | 7 to 10 | **12 to 13** |
| Real panel, false groups per seed | 6 to 12 | 5 to 10 |
| Published methods on the same panel (seed 8101) | | Best published: k-means + silhouette, 11 classes, 18 false. **v1.3: 13 classes, 9 false** |
| Made-up controls, fresh seeds: found / no-group sets with a false group | 87/108, 12/114 | **98/108**, 12/114 |
| Planted (ratio 2), fresh seeds | 353/427 | 349/427 |

**Why it works:**
- The noise-edge directions help when the signal sits in a few directions among many noisy features (wine).
- They hurt when the signal is spread out or the noise estimate is poor: seeds (7 features) and digits.
- Testing both views keeps the strengths of each.

**Still open:**
- 2-feature rings, spirals and curves (the luck model is one Gaussian; see loop 5's synthesis).
- Groups below about 4 noise units.

**v1.3 label added (06:29) [experiment]: island or tendency.**
- Every kept split carries `island`: True if the items, projected on the line through the two halves' centres, show more than one hump. The luck for this test is the best one-hump fit to the data itself (X26, X27).
- It is a description, not a gate. On the real panel, half the true groups are tendencies (wine, seeds, breast cancer), with no valley between the groups.
- Shape artefacts are rarely islands (23%; the old "bordered" label marked 80%).

**v1.3 optional label (06:33) [experiment]: replicated.**
- `find_levels(X, replicate=True)` also runs the system on two random halves. A group is "replicated" if both halves find it again (Jaccard ≥ 0.7).
- Only 12 to 17% of false groups earn it, against 48% of real groups on the real panel and 94% on made-up groups.
- It is strong evidence when present. When absent on small data sets, it is inconclusive. ([X28 to X30](../../docs/experiment-log-loop5.md))

**v1.3 cross-branch tool (06:41) [experiment]: `transfer(XA, RA, XB, RB)`.**
- Do branch A's levels hold in branch B? Each branch is standardised on its own.
- A group transfers if its nearest-neighbour image in B matches a B group (Jaccard ≥ 0.7) **and** that group, carried back, matches it again (mutual).
- Made-up branches: 95% of shared levels transfer, 14% chance rate when the levels differ.
- Penguins (branches = sex): all 4 levels transfer both ways, and within each sex all 3 species are found (pooled data: 1 of 3).
- ([X31 to X33](../../docs/experiment-log-loop5.md))

**v1.3 options added 07:26 [experiment]: `scale='nn'` and the label `agrees`.**
- `scale='nn'`: each feature is scaled by its nearest-neighbour noise, not by its sd. The sd scale hides groups that live in one feature of many (E29: 6/72 found, against 52/72 with nn).
  - On the real panel at seed 8101: 10/43 classes with 4 false, against 13/43 with 12. Over 3 seeds the two scales are about equal: 34/129 classes each, 20 against 23 false (X74).
  - HAR: it finds the fine activities (lying in 26 of 30 people, against 9) but the top level less cleanly.
  - Not the default; the owner chooses.
- `find_levels(X, agree=True)` also runs the other scale. A group "agrees" if that run finds it too (Jaccard ≥ 0.8).
  - On the real panel: **20 real and 0 false groups agree; all 12 false groups do not.**
  - On made-up shapes, agreement does not remove ring and curve cuts (E14).
- ([X43 to X53](../../docs/experiment-log-loop5.md))

**v1.3 evidence count (07:38) [experiment].**
- With `find_levels(X, agree=True, replicate=True)`, every group carries `evidence` = agrees + replicated + island (0 to 3).
- On the real panel (seeds 8101 and 8102), groups with evidence ≥ 2 are 28 of 47 real groups and **1 of 18 false**.
- On made-up controls, they are 59 of 59 real groups and 7 of 50 shape artefacts.
- It is reported, not used as a filter; the user picks the strictness.
- **Caution (X77):** on four fresh sets it removed only 15 of 38 false groups. It ranks how stable a group is, and stable groups need not match labels. It costs 4 extra runs: the other scale and two halves.
- ([X61 to X63](../../docs/experiment-log-loop5.md))

**v1.3.1 fixes (07:40 and 07:45) [experiment, implementation errors].**
- **E30:** every switch is now listed in `DEFAULT`. Before, `replicate` and `agree` silently ran the halves and the other scale without switches that were missing from `DEFAULT` (for example `scale='nn'`).
- **E31:** labels (margins, stability, island, veto) now use their own random stream at each node. Before, changing a label's test changed which groups were found.
- After E31 the default results move by the random stream alone (re-baselined in [X70](../../docs/experiment-log-loop5.md)).

## Options added during loop 5 after 07:26 (documented 2026-12-22 12:35). All [experiment]; **none is the default**
The default is still v1.3 (`scale='sd'`, `null='auto'`, `stat='kimes'`, Meinshausen bar). Each option is a switch in `levels_v1.DEFAULT`, and a named variant in `code/system/variants.json`.

| Option | What it does | Card | Experiments | Verdict |
|---|---|---|---|---|
| `scale='mix'` | Geometric mean of the nn and sd scales | — | X49 | Not adopted |
| `scale='rank'` | Normal scores per feature | — | X60, X85 | Not adopted |
| `transfer(..., scale=)` | Mutual nearest-neighbour transfer in a chosen scale | C9 | X86 (E32) | sd is fine; E32 closed |
| `igp_transfer()` | In-group proportion (Kapp & Tibshirani 2007), with a Gaussian or region luck model | C9 | X87, X87b | Too lenient for false groups. Proposed as the lenient second tier (owner) |
| `null='unicopula'` | Luck model with one-hump margins (Hennig & Lin 2015) | C10 | X88 | Fewer shape artefacts, but loses 4 of 11 classes. The strictest option |
| `null_rescale=True` | Rescale unicopula margins to the data's mean and sd | C10 | X88b | Rejected |
| `bar='inherit'` | Goeman & Finos inheritance procedure on a tree explored at a flat 0.05 bar | C13 | X93 | No gain: the limit is test power, not the bar (E35) |
| `stat='gmm'` | Statistic = 2n × log-likelihood gain of 2 Gaussians over 1, on the top 5 PCs | C14 | X95 | Alone: many false groups (74 on 6 sets) |
| `stat='gmm', null='unicopula'` | The same with one-hump margins | C10, C14 | X96, X97, X98 | Penguins 3/3. As a **deeper tier**, filtered by evidence ≥ 2: 12/17 real kept, 8/132 false (3 seeds, 6 sets). **Fresh sets (X98): +4 classes, +19 false, precision 27%; not safe as it is**. Owner decision (h) |
| `snap=True` | Luck draws snapped to the data's tied values | C14 addendum | X96b | Helps iris only |
| (script) `x91_spectral_shc.py` | Our luck test on spectral splits | C12 | X91, X91b | 0 false on 9 sets, but 7/43 classes |
| (script) `x92_ours_k_spectral.py` | Our leaf count k, then spectral clustering into k groups | C11 | X92, X92b | 37/129, 14 false, against 34/129, 23 false (3 seeds) |

**Known limit found (E35):** the tree stops early because the luck test lacks power on overlapping, elongated classes, not because of the bar.

## Where v1.3 stands (updated 2026-12-22 19:33; development figures only, nothing locked)

| Measure | Figure | Source |
|---|---|---|
| 9-set real panel, seed 8101 | 11/43 classes, 8 false groups | X70 |
| Same, 3 seeds | 34/129 classes, 23 false | X74, X75 |
| Published methods not told k, same panel | best k-means + silhouette 11/43 with 18 false; spectral eigengap 12/43 with 35 false | X19, X90 |
| 4 fresh sets, 3 seeds | 5/54 classes, 38 false | X77, X98 |
| One Gaussian (no groups) | 0 groups in 6 of 6 cases | X90, X91 |
| **Benchmark, 32 development sets, not told k** | **2 solved (6%, 95% CI 2 to 20%)**; HDBSCAN 14, k-means + silhouette 8 | A12 |
| Transfer across branches | 0 of 64 false groups transfer (95% CI 0 to 6%); 42% of real DSA groups | X79, X81b, X83 |

**Target (owner, 13:22):** 99% of the Gagolewski battery solved (AR ≥ .95) without being told k; [loop plan 5](../../docs/loop-plan-5-target-2026-12-22.md). The baseline A12 solved 2 of 32 development sets. v1.3 is now the old baseline; the next system combines several methods (card C17). Changes to v1.3 from now on are made as switches, scored on the battery, the real panel and the made-up controls, and adopted only if none of them gets worse.
