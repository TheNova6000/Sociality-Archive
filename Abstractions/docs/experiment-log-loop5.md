# Experiment log, loop 5 (2026-12-22, from 05:29)

> **Guide.** *What:* Record of past work. *Use it when* you ask how a result came about. *Watch out:* history: read, do not rewrite.

**What this loop is** (owner, 05:25): try anything that could make the level finder correct, and document every attempt, failures included, as exploratory research to read back together later. Everything here is **[experiment]** unless marked otherwise. Development data only. No locks, no bird data.

**How to run a variant:**
- Real panel: `code/system/experiment.py <dataset> <seed> <variant…>`.
- Made-up controls: `LEVELS_CFG='{…}' code/system/validate_v1.py <part> <seed> <repeats>`.
- Variants are defined in `code/system/variants.json`. The defaults are v1.1, checked to reproduce it exactly (`results/loop5/regress-*.txt`).

**Scores on real data:**
- **classes**: true classes found (Jaccard ≥ 0.8).
- **real**: kept groups that match a true class or a union of true classes (a coarser real level, e.g. "versicolor + virginica"), excluding unions covering ≥ 90% of the data.
- **false**: kept groups that match neither.

## Read this first: loop 5 in one page (updated 09:52; items 9 to 16 added 19:33)

**Items 1 to 8 are from 05:29 to 09:52; items 9 to 16 cover X77 to X98 (09:30 to 19:20) and the target set at 13:22.** Every experiment has its own row in the [experiment index](../experiments/README.md#loop-5-experiments-one-row-each-added-2026-12-22-1930) and the [ledger](Results-Ledger.md#loop-5-one-row-per-experiment-written-2026-12-22-from-1237-one-by-one-from-the-log).

**What changed in the system (now v1.3, all [experiment]):**

| Change | Why (experiment) | Effect |
|---|---|---|
| Test each split in the node's directions **and** in all features | X6, X13, X19, X24 | Real panel: 12 to 13 of 43 classes (v1.1: 7 to 10), fewer false. *Correction 2026-12-22: "beats every published method on the panel" is withdrawn. Later figures: 11 of 43, level with k-means + silhouette (11), with fewer false groups (8 against 18); on the A12 benchmark it is behind every baseline* |
| Label **island / tendency** | X26, X27 | Says whether a level has a valley (island) or is only a shift (tendency). Shape artefacts are rarely islands (23%) |
| Label **replicated** (optional) | X28 to X30 | Both random halves find it again. Only 12 to 17% of false groups earn it |
| Option **scale='nn'** and label **agrees** | X43 to X55 | The sd scale hides groups in one feature (E29). Groups found under both scales: 37 real, 0 false on the real panel (2 seeds) |
| **transfer()** between branches | X31 to X33 | Mutual nearest-neighbour carrying; 95% of shared levels kept, 7 to 14% chance rate |

**What we learned:**
1. **The core question works on real data.**
   - Human Activity Recognition (X34): MOVING against STILL is found with no labels in every person and holds between every pair of people. The finer activities hold in some people.
   - Penguins (X31): all 3 species are found within each sex, and the levels hold across sexes.
2. **Crossed versus nested (X35, X36).** A known factor that cuts across the levels (sex) can be removed, and that reveals hidden levels. A factor the levels sit inside (island, recording) must not be removed.
3. **Two meanings of "level" (X26; X40: whether a real class counts as an island depends on the test's power).**
   - "Not one Gaussian": finds real overlapping classes, plus shape artefacts.
   - "More than one hump": no artefacts, but misses most real classes.

   Real classes are often tendencies, not islands. The system now reports which kind each level is.
4. **Power and false finds move together** under a one-Gaussian luck model (X2, X14, X21, X23). Every "fairer" luck model tried failed in a different way.
5. **A real component bug: scaling (E29, X43 to X49).** Dividing each feature by its sd hides groups that live in one feature of many (0 of 72 found). A nearest-neighbour noise scale finds 52 of 72, and on HAR it finds the fine activities (lying in 26 of 30 people, against 9).
6. **The best evidence: agreement across scales (X53, X55).** Groups found under both scales are 37 real and 0 false on the real panel (2 seeds). With replication (X30) and branch transfer (X33), it suggests a definition: **a level is what survives reasonable changes** to the data or the method. A weaker method is not a reasonable change (X54).
6b. **One evidence count per level (X61 to X63)**: agrees + replicated + island. A count of at least 2 keeps:

| Data | Real | False |
|---|---|---|
| real panel (2 seeds) | 28/47 | **1/18** |
| real panel, in classes (X68, seed 8101) | 6/43 classes (13 without the filter) | 1 (12 without) |
| made-up controls | 59/59 | **7/50** |

Each piece catches a different kind of false group: agreement catches weighting artefacts, island and replicated catch shape cuts.
7. **Text is not solved (X42, X56; X57: long posts help, 4 of 20 newsgroups).** On 20 Newsgroups, groups are pure but small, or big and mixed; even a soft score finds 1 of 20. This is a warning before the news archive.
8. **Made-up data flattered us.**
   - Level ratio 4 flattered "lasting" (E26).
   - "False" groups on planted data are mostly sibling unions (X7).
   - Single seeds move results by ±3 classes (X13).

9. **The panel result did not carry over to fresh sets (X76, X77, X80).** On 4 sets never used before (Raisin, Rice, Pen digits, Vehicle), evidence ≥ 2 removes only 15 of 38 false groups (39%, 95% CI 24 to 57%), against 22 of 23 on the panel. Scored softly, Rice is solved (6/6); about a third of the fresh "false" groups are near-class tendencies, the rest are stable mixed groups.
10. **Holding across branches is the cleanest evidence (X78, X79, X81b, X83).** Mutual transfer let **0 of 64 false groups** through on HAR, DSA and gas (95% CI 0 to 6%). X81b (DSA, predictions written first) passed all four predictions: 0/26 false and 77/183 real groups transfer. It needs each branch to find its own levels: on gas (X83 to X86) the method fails inside the batches, so nothing transfers. DSA needed the nn scale (X82: E29 on fresh real data).
11. **The published transfer test (in-group proportion, Kapp & Tibshirani 2007) is lenient (X87, X87b).** It lets 66% of false groups through; mutual transfer is strict. Proposal: report both as two tiers.
12. **Luck models closer to real data (X88, X88b; card C10).** One-hump margins cut false groups on made-up shapes by 70% but lose real classes (11 → 7 of 43); rescaling the margins gives the false groups back.
13. **How we differ from kNN-graph clustering (X90 to X92b; cards C11, C12).** Spectral clustering finds about as many classes (12 against our 11) but four times the false groups (35 against 8); the difference is our luck test. Our luck test on spectral splits keeps 0 false groups on all 9 sets, but finds only 7 classes. Our group count with spectral's grouping: 37/129 classes and 14 false over 3 seeds, against the tree's 34 and 23.
14. **Why the tree stops early: test power, not the bar (X93, X94; E35, H21).** The inheritance bar changes nothing; the penguins Adelie + Chinstrap node has p 0.06 to 0.31 on every seed. A more powerful statistic (mixture likelihood ratio, X95) breaks calibration (74 false); with one-hump margins (X96) it finds all 3 penguin species with 0 false there, but adds false groups elsewhere (H22).
15. **A "deeper tier" of mixture-test groups with evidence ≥ 2 (X97, X97b, X98).** Panel, 3 seeds: 12 of 17 real extras kept, 8 of 132 false (precision 60%). Fresh sets (X98): +4 classes but +19 false, precision 27%; prediction AD3 failed. Not safe to show as it is (H23).
16. **The target (13:22).** The owner chose the Gagolewski battery without k and set the mark at **99% of sets solved** ([loop plan 5](loop-plan-5-target-2026-12-22.md)). A12, the v1.3 baseline on its 32 development sets, was sent to Kaggle at 19:24.

**Bugs of ours, fixed at the root:**
- E29, standardising hides one-feature groups (a component error; X43);
- E30, re-runs dropped switches (X66);
- E31, labels shared the tests' random stream (X69).

After E31 the v1.3 baseline is **11/43 classes with 8 false** at seed 8101 (X70), within the seed spread of the earlier 13/12.

**Best ways to report levels now** (X71 to X73, 2 seeds, 86 classes):
- **careful:** sd scale with evidence ≥ 2 (dip island). On the panel over 3 seeds, 26/129 classes with 1 false, against 34/129 with 23 unfiltered (X75). **On fresh sets (X76, X77) it removes about 40% of false groups, not 96%: it ranks stability, not agreement with labels**;
- ~~cheap: nn scale alone, 21 classes and 8 false~~ (withdrawn by X74: over 3 seeds, nn and sd are about equal, 34/129 classes with 20 against 23 false);
- v1.3 as it stands: 23 classes and 19 false.

**Rejected, with reasons:** k-way splits (X3), flat bar (X2, X7), flattening (X8), stability as a gate (X12), border on all features (X16), connectivity (X17), density valley (X18), one-hump luck (X22), tail-matched luck (X23), a sparse third view (X25), dropping PC1 (X38), mix scale (X49), average-linkage agreement (X54), feature halves (X59), rank scale as primary (X60).

**Also rejected after 09:52:** IGP with region luck (X87b), rescaled one-hump margins (X88b), λ2 statistic (X91b), inheritance bar (X93), mixture statistic with Gaussian luck (X95), snapping draws to ties (X96b).

**Decisions for the owner ([generality]):**
- (a) Which meaning of "level"? Or keep both as labels.
- (b) Is a 2-D ring one level or two?
- (c) The crossed/nested rule for removing branches.
- (d) Promote "both views", island and replicated from [experiment] to the method.
- (e) Which scale is the default: sd or nn, or report both and use agreement as evidence?
- (f) Is "survives reasonable changes" the definition of a level?
- (g) A soft score for text, and its thresholds.
- (h) Show a labelled "deeper, mixture-supported" tier? (X97b; X98 says not as it is.)
- (i) Report transfer in two tiers: mutual (strict) and in-group proportion (lenient)? (X87)

## X1. The real-data panel, first 4 sets (05:29)
Why: the owner asked why we rely on made-up data. These 4 sets are real, labelled and ship with scikit-learn (no download). Their original sources are UCI data sets.

| Data set | Items, features | Nearest-group separation (noise units) | v1.1 | Ward + CH | Oracle k-means ARI |
|---|---|---|---|---|---|
| iris | 150, 4 | setosa 5.4; the other two 2.8 | setosa found; the other two not (below the limit, expected) | 1/3 | 0.62 |
| wine | 178, 13 | 4.8 to 5.4 | **3/3** | 3/3 | 0.90 |
| breast cancer | 569, 30 | 6.9 | 1/2 (the halves overlap) | 1/2 | 0.65 |
| digits (60 per digit) | 600, 64 | 4.8 to 7.2 | **2/10**, an under-call | 0/10 | 0.45 |

Note: the separation measure (distance between means over the average within-group spread) **overstates** separation when features are correlated (breast cancer: 6.9, yet even oracle k-means gets ARI 0.65). It needs a better form (see X-open-1).

Logs: `results/loop5/log-x1-*.txt`.

## X2. Eight variants on the panel (05:31)

| Variant | Change | iris | wine | cancer | digits (classes / real / false) |
|---|---|---|---|---|---|
| v11 | none | 1/3, 2, 0 | 3/3, 4, 0 | 1/2, 1, 1 | 2/10, 5, 3 |
| nodirs | no noise-edge directions | 1/3 | **1/3** | 1/2 | 3/10, 6, **0** |
| flatbar | bar 0.05 at every node | 1/3 | 3/3 | 1/2 | 2/10, 5, **13** |
| nodirs_flatbar | both | 1/3 | 3/3 | 1/2 | **3/10, 7, 0** |
| B200 | 200 luck draws instead of 50 | same as v11 | | | |
| average | average linkage | 0/3 | 0/3 | 0/2 | 0/10 (scored "real" only through near-whole-set groups; scoring then fixed) |
| copula | copula luck model everywhere | 0 | 0 | 0 | 0/10 |
| min5 | descend to nodes of 5 | same as v11 | | | |

Lessons:
- More luck draws and smaller nodes change nothing. The limit is not the Monte Carlo noise.
- Average linkage and the copula null fail on real continuous data.

Controls (`results/loop5/ctl-*.txt`):
- One Gaussian: 0 false for every variant.
- Dropping the directions adds false groups on 2-feature flat and flat-long clouds (3/4 and 4/4 sets).
- The flat bar adds more false groups to shapes that were already false.
- **No variant wins everywhere.**

Trace (`results/loop5/trace-*.txt`):
- Digits fails for two reasons.
- **The tree (C2):** Ward cuts real digits in half (4 split 46 / 10; 0 split 18 / 40) and peels off small odd chunks.
- **The bar (C7):** real splits such as "5 against 3, 9, 8" give p 0.057 against a bar of 0.016.
- Wine without directions stops at 56 items (p 0.55), because its 13 noisy features drown the 2 informative directions.

## X3. k-way splits per node (05:32 to 05:34), REJECTED
**Idea (E16):** a k-way level (wine's 3 kinds, 10 digits) is spread over several binary merges. So, at each node, try k = 2 to 6 groups with k-means. Each k's statistic is log(within spread / total spread), tested against the same Gaussian luck model. Keep the best k if it passes the bar.

| Variant | iris | wine | cancer | digits (classes / real / false) |
|---|---|---|---|---|
| kway_B30 (best z, k ≤ 6) | 1/3, 2, 0 | 3/3, 3, 0 | 1/2, 1, **13** | 0/10, 0, **38** |
| kway_nodirs | 1/3, 1, 6 | 3/3, 3, 0 | 1/2, 1, 2 | 1/10, 1, 31 |
| kway_first (smallest k that passes) | 1/3 | **1/3**, 1, 6 | 1/2, 1, 7 | 2/10, 4, 40 |
| kway_k3 (k ≤ 3) | 1/3 | 3/3 | 1/2, 1, 2 | 2/10, 4, 14 |

Controls for kway_k3 (`results/loop5/ctl-kway3-*.txt`):
- False groups even inside true Gaussian groups: two groups 6 apart in 22 features give 3 false; groups 4 apart in 10 features give 4.
- Every 2-feature shape produces false groups (flat 19, skewed 13, spiral 34).

**Why it fails (likely, not verified):**
- The k-means spread ratio has a skewed luck distribution.
- A normal fit to 30 draws then underestimates its tail, so small p-values come too easily.
- Kimes's binary statistic is the same kind of ratio, but only one statistic is compared, not the best of 5.

**What it shows:** wine's 3 kinds are found in one step, so the k-way idea is right for some data. The luck test needs an empirical tail (more draws, a count p) before k-way can be judged fairly. Recorded as error **E25 (C4/C7: a best-of-k statistic needs a calibrated tail)**.

## X4. Four more real data sets (05:35 to 05:37)
Downloaded on Kaggle (`levels-dev-panel`); the small tables were brought back as `results/loop5/panel-data/*.npy` and loaded without pickle.

| Data set | Licence (how read) | Items, features | Groups (≥ 10 items) |
|---|---|---|---|
| Seeds (UCI 236), wheat kernels | CC BY 4.0 (UCI page summary) | 210, 7 | 3 varieties |
| Ecoli (UCI 39), protein sites | CC BY 4.0 (UCI page summary) | 327, 7 | 5 sites |
| Yeast (UCI 110), protein sites | "a Creative Commons licence" (UCI page summary; version not read) | 1479, 8 | 9 sites |
| Palmer Penguins | CC0 (palmerpenguins README, from memory, not re-read) | 333, 4 | 3 species |
| Glass (UCI 42) | not used: the download path was wrong (404) | | |

The UCI API gave no licence field, so the dataset pages were read instead. Results are in the X6 table below.

## X5. A better separation measure (05:35)
The question: which measure predicts how findable a pair of groups is? "Findable" means k-means on that pair alone recovers it (ARI).

| Panel | Pairs | Rank correlation: plain | Rank correlation: whitened (Mahalanobis, Ledoit-Wolf pooled within covariance) |
|---|---|---|---|
| iris, wine, cancer, digits | 52 | 0.49 | **0.66** |
| seeds, ecoli, yeast, penguins | 52 | 0.65 | 0.65 |

- Breast cancer drops from 6.9 to 3.7 whitened, which matches its poor k-means result.
- Pairs below 3 units are never findable (ARI 0.04 to 0.06). Pairs above 8 always are.
- Between 3 and 8 it is a grey zone on real data, with either measure.
- **Kept as an instrument** (whitened, reported next to plain). It is not a fix to the system.
- Logs: `results/loop5/x5-separation*.txt`.

## X6. Test both views at each node (05:36 to 05:38): **BEST SO FAR**
**Idea:**
- The noise-edge directions help when the signal sits in a few directions among many noisy features (wine).
- They hurt when the signal is spread over the features or the noise estimate is poor (seeds: 7 features; digits).
- So test the split in both views (the node's directions, and all features) and keep it if either passes at half the bar (Bonferroni for two tries).

**Real panel (classes found / false groups):**

| Data set | v11 | nodirs | nodirs_flatbar | **both** | both_flatbar |
|---|---|---|---|---|---|
| iris | 1/3, 0 | 1/3, 0 | 1/3, 0 | 1/3, 0 | 1/3, 0 |
| wine | 3/3, 0 | 1/3, 0 | 3/3, 0 | 3/3, 0 | 3/3, 0 |
| cancer | 1/2, 1 | 1/2, 1 | 1/2, 1 | 1/2, 1 | 1/2, 1 |
| digits | 2/10, 3 | 3/10, 0 | 3/10, 0 | 3/10, 0 | 3/10, 0 |
| seeds | 0/3, 0 | 3/3, 0 | 3/3, 0 | 1/3, 0 | 3/3, 0 |
| ecoli | 1/5, 0 | 1/5, 0 | 1/5, 2 | 1/5, 0 | 1/5, 0 |
| yeast | 0/9, 4 | 0/9, 4 | 0/9, 5 | 0/9, 2 | 0/9, 2 |
| penguins | 1/3, 0 | 1/3, 0 | 1/3, 0 | 1/3, 0 | 1/3, 0 |
| **total** | **9/38, 8** | 11, 5 | 13, 8 | **11, 3** | **13, 3** |

**Made-up controls** (all families; `code/system/ctl_summary.py`):

| Variant | True groups found | False groups | No-group sets with a false group |
|---|---|---|---|
| v1.1 | 717/803 | 280 | 19/114 |
| **both** | 717/803 | 270 | 22/114 |
| both_flatbar | **788/803** | 379 | 22/114 |

**Reading:**
- **"both" is a clean improvement:** same on made-up data, better on real data (+2 classes, −5 false).
- The flat bar is a trade: +71 true finds for +99 false groups on made-up data, and +2 seeds classes on real data.
- **Candidate for v1.3: "both"** (owner to decide whether the flat bar's trade is worth it).
- Yeast stays at 0/9 everywhere: its sites are 0.7 to 1.6 noise units apart, far below the limit, so it is a fair negative control.

## X7. What the "false" groups on planted data are (05:38)
`code/system/false_kinds.py`, planted data with 2 and 3 levels in 2, 10 and 22 features, 6 repeats:

| Variant | Union of sibling boxes (binary-tree artifact, E16) | Cut inside one true box (real false split) | Other (mixed) |
|---|---|---|---|
| v1.1 | 71 | 1 | 47 |
| both | 61 | **0** | 46 |
| both_flatbar | 84 | **12** | 48 |

**Reading:**
- Most "false" groups on planted data are not invented structure. They are the "2 of 3 siblings" steps a binary tree must take.
- **Only the flat bar makes real false cuts**, so the Meinshausen bar earns its place.
- Earlier "false" counts on planted data overstate the problem. A sibling union is not a level, but it is not a hallucination either.

## X8. Flatten groups that do not last (05:39 to 05:40), A TRADE
**Idea:** a sibling union has a split height close to its parent's (it does not last). Drop kept groups with log(parent height / own height) below a threshold and move their children up.

| Variant | Planted: true found / false groups | Sibling unions + other | Real panel: classes / false |
|---|---|---|---|
| both | 617/695, 135 | 61 + 46 | 11, 3 |
| both + flatten 0.3 | 615/695, **68** | 40 + 18 | 10, 2 |
| both + flatten 0.7 | 614/695, **37** | 21 + 9 | 9, 1 |

**Reading (important for the owner's question about made-up data):**
- On planted data, flattening removes most false groups at almost no cost.
- On real data it removes **real digit classes** (3 → 2 → 1), because real classes do not "last": a digit's own spread is not much smaller than the spread between digits.
- Our data maker makes each level 4 times wider than the level below (`data.planted`, ratio = 4). That builds "lasting" into the made-up data, which is why A09's lasting rule looked so good (94.6%).
- **Made-up data with ratio 4 flatters any rule based on lasting.** Recorded as error **E26 (C10, the data maker: the scale ratio of 4 is unrealistic)**.
- Next: rebuild the planted family with ratios 1.5 to 2 and re-check everything.

## X10. ~~Planted data with realistic ratios~~ (X10, done). Was: planted data with realistic scale ratios (05:41)
`PLANTED_RATIO` switch in `validate_v1.py`. Planted data with 1 to 3 levels in 2, 10 and 22 features, 4 repeats (seed 7902). Logs: `results/loop5/x10-*.txt`.

| Ratio between levels | v1.1 found / false | both | both + flatten 0.7 |
|---|---|---|---|
| 2 | 394/470, 112 | 382/470, 108 | 361/470, **31** |
| 1.5 | 326/470, 118 | 335/470, 113 | 296/470, **32** |

**Reading:**
- With realistic ratios, about 70 to 84% of true groups are found (ratio 4 gave about 89%).
- Flattening now costs 20 to 40 true groups, as it did on real data. The made-up and real results now agree (E26 confirmed).
- In 2 features with 3 levels at ratio 1.5, only 13/101 are found: deep levels in few features are below the limit.
- **Decision for the experiment harness:** report the planted family at ratios 4, 2 and 1.5 from now on. Ratio 4 alone was flattering.

## X9. Subsample stability as a label (05:42 to 05:45), PROMISING
**Idea:** a false cut through a ring or a flat cloud lands somewhere different on every subsample. A real group reappears.

**Measure:** for each kept group, take 20 subsamples of 80% of its parent's items, split each with Ward's top split (all features), and record the mean best Jaccard with either child. Variant: "both". Script: `code/system/x9_stability.py`. Logs: `results/loop5/x9-*.txt`.

| Family | Real groups: median | Kept at ≥ 0.85 / 0.90 / 0.95 | False groups: median | Kept at ≥ 0.85 / 0.90 / 0.95 | AUC |
|---|---|---|---|---|---|
| 2 Gaussians (2, 10 features) | 0.98 | 40/40, 36/40, 23/40 | 0.88 | 8/10, 3/10, 1/10 | 0.87 |
| planted, ratio 2 | 1.00 | 122/126, 120/126, 117/126 | 1.00 | 32/40, 30/40, 28/40 | 0.62 |
| real panel (8 sets) | 0.93 | 20/22, 16/22, 10/22 | 0.79 | 1/3 | 0.73 |
| empty shapes (ring, flat, flat-long, curve, spiral, cross) | | | 0.85 | **46/92**, 31/92, 17/92 | |

**Reading:**
- At ≥ 0.85, stability halves the false groups on shapes and loses 2 to 3% of real groups. At ≥ 0.9 it removes two-thirds but loses 6 of 22 real groups on the real panel.
- The planted "false" groups (sibling unions, X7) are stable. They are real structure, so stability correctly does not remove them.
- **Candidate:** stability as a fourth label, with ≥ 0.85 as an optional gate. Not yet built into find_levels. The threshold 0.85 was picked from these same results, so it needs a fresh-seed check before anyone trusts it.

## X11. Glass added (05:45 to 05:47)
- Glass (UCI 42; CC BY 4.0, read from the UCI page summary; the zip is `glass+identification.zip`): 205 items, 9 features, 5 kinds with ≥ 10 items.
- Separation: median 3.2 plain, 4.0 whitened. 2-means on pairs gives ARI median 0.16, so the kinds are **not findable**.
- Every variant finds 0 or 1 of 5 kinds. Like yeast, Glass is a fair negative control: a good system should keep almost nothing.
- Fresh-seed check of X9 (seed 8400): at ≥ 0.85 stability, real groups 40/40 kept, shape false 59/120 kept, two-Gaussian false 2/6. The X9 reading holds.

## X12. Stability as a gate (05:47 to 05:50), REJECTED as built
Built into `find_levels`: `stab=0.85` (20 subsamples of 80%, measured in the view that won the split).

| Variant | Real panel (9 sets): classes / false | Gaussians + shapes: false groups / no-group sets with a false group | Planted, ratio 2: found / false |
|---|---|---|---|
| both | 11/43, 4 | 135, 22/114 | 382/470, 108 |
| both + stability **gate** | 7/43, 3 | **64, 10/114** | 321/470, 89 |
| both + stability **drop** (searches inside, drops afterwards) | 9/43, 3 | 102, 20/114 | 378/470, 98 |

**Reading:**
- As a gate, stability halves the false finds on shapes, but an unstable group stops the search below it, so stable real groups underneath are lost (digits 3 → 0; 61 planted groups).
- As a drop, recall comes back, but the search inside a dropped ring half keeps finding new unstable pieces, so false finds barely fall.
- **Neither is good enough.** Stability stays a label (X9).
- Wine changed between nearly identical variants (3/3, 2/3, 0/3). The random draws may matter more than the method changes. Checked in X13.

## X13. Seed robustness (05:50 to 05:52)
v1.1 and "both" on the 9-set panel, seeds 8101 to 8105. Log: `results/loop5/x13-seed*.txt`.

| Variant | Classes found per seed (of 43) | False groups per seed |
|---|---|---|
| v1.1 | 10, 7, 10, 7, 9 | 12, 10, 6, 8, 10 |
| **both** | **13, 12, 13, 12, 12** | 9, 6, 5, 10, 8 |

**Reading:**
- "both" is better on every seed.
- Single-seed results move by ±3 classes: v1.1 lost wine on one seed; digits moves between 0 and 3; seeds (the data set) was 1/3 at seed 8100 but 3/3 on all five later seeds.
- **From now on, real-panel results are reported over several seeds.**

## X14. Projected statistic (05:53 to 05:58): **most power so far, more false**
**Trace** (`results/loop5/trace-penguins-both.txt`):
- Adelie (146) against Chinstrap (68) gets p 0.12 against a bar of 0.032. Yet 2-means on that pair alone is perfect.
- They differ mainly in one feature (bill length), and Kimes's statistic (spread between halves over total spread in all directions) is diluted by the directions without signal.

**Idea:** measure the split's spread only along the line through the two halves' centres. The luck draws get the same treatment (re-split, then project), so the test stays fair.

| Variant | Real panel classes / false (seeds 8101, 8102) | Gaussians + shapes: false / no-group sets | Planted ratio 2: found / false |
|---|---|---|---|
| both | 13 / 9, 12 / 6 | 135, 22/114 | 382/470, 108 |
| **both + proj** | **19 / 25, 18 / 28** | 315, **37/114** | **432/470**, 137 |

- Penguins 3/3 (was 1/3), digits 4 to 5/10, seeds 3/3, ecoli 2/5.
- But digits gets 18 to 20 false groups, Glass 4 to 5, and 15 more no-group sets get a false group.

## X15. Projected statistic + stability drop (05:58 to 06:00)

| Variant | Real classes / false (seed 8101) | Gaussians + shapes: false / no-group sets | Planted ratio 2 |
|---|---|---|---|
| proj + stability drop 0.85 | 15 / 22 | 180, 29/114 | 422/470, 126 |
| proj + stability drop 0.90 | 14 / 16 | | |

Stability trims false groups but loses wine and seeds classes. **No clean win.**

## What X1 to X15 say together (06:00)
1. **Testing both views per node ("both") is the only change that is better everywhere**: on made-up data, real data, and over 5 seeds. **Candidate v1.3.**
2. **Power and false groups move together.** Every change that finds more real groups (flat bar, projected statistic) also calls more non-Gaussian shapes "levels". The luck model is one Gaussian, so **any non-Gaussian cloud counts as structure**. The bottleneck is the luck model (C4), not the gate or the statistic.
3. The made-up data flattered us twice:
   - the scale ratio of 4 flattered the lasting rule (E26);
   - and the "false" groups on planted data are mostly sibling unions, not inventions (X7).
4. Negative controls (yeast, Glass: classes 1 to 4 noise units apart, not findable by any method) give 1 to 5 false groups for every variant. This is the realistic false rate on real data.

## X16. Why are 2-feature rings labelled "bordered"? (06:02 to 06:04), REVERTED
**Trace:**
- With 2 features, the noise-edge step keeps **1 direction**.
- In 1 dimension, neighbours sit much closer together (median 0.005, against 0.062 in 2-D). So a cut through a projected ring has a "border" 28 neighbour distances wide.
- Recorded as error **E27 (C8 border label: its scale depends on the view's dimension)**.

**Tried:** measure the border on all of the node's features instead.

| Border measured on | Two Gaussian groups: real groups labelled bordered | Planted | Shapes: false groups labelled bordered |
|---|---|---|---|
| the winning view (v1.1) | 88/100 | 614/617 | 102/127 |
| all features (X16) | **22/100** | 614/617 | 81/127 (the 2-D ring still 24/26: width 3.4 above the bar of 3) |

**Reading:**
- On all features the label loses real separated groups in 10+ features (E11, the known blind spot) and still marks rings.
- **The border label cannot tell a ring from two groups in either view.** Reverted to v1.1.
- A ring's two halves really are separated by a hole in the middle. A border test looks across the cut, and the hole is there. What tells a ring apart is that its halves are **joined at both ends**: a path of close neighbours exists from one half to the other.
- Idea 15 tests this connectivity directly.

## X17. Connectivity across the cut (about 06:05), REJECTED
Conductance of the cut in a mutual 10-nearest-neighbour graph on the parent's items (all features). `code/system/x17_connect.py`.

| Family | Real groups: median | False groups: median | AUC |
|---|---|---|---|
| 2 Gaussians | 0.011 | 0.073 | 0.91 |
| planted | 0.000 | 0.000 | 0.48 |
| real panel | 0.019 | 0.000 (3 groups) | 0.46 |
| shapes | | 0.024 | |

Ring and spiral cuts have few cross edges (2 thin bridges), as few as real touching groups. **No separation.**

## X18. Density valley between the halves (about 06:07), REJECTED
For each kept group: neighbour distance r (10th neighbour) on the parent's items. Find the path between the two halves' densest regions whose worst r is smallest. Depth = that bottleneck r / the 25%-quantile r of the denser half. (The first version used the single densest point, which made noise look like a valley.) `code/system/x18_valley.py`.

| Family | Real groups: median depth | False groups: median depth | AUC |
|---|---|---|---|
| 2 Gaussians | 1.22 | 0.93 | 0.88 |
| real panel | 1.20 | 1.00 | 0.81 |
| shapes | | **1.31** | |

**Reading:**
- The shapes' false groups show deeper "valleys" than the real groups. In 10+ features, nearest-neighbour density is too noisy to see the valley between groups 4 to 6 apart (the curse of dimensionality).
- Connectivity (X17) and density (X18) both fail. **Telling a ring from two groups with local tools looks like a dead end at these sample sizes.**
- **For the owner [generality question]:** is a ring one level or two? Under a Gaussian luck model it is "not one Gaussian", which is true. Whether that makes it a level is a definition we have to choose together, not a bug to fix.

## X19. Ours versus published methods on the whole real panel (06:08 to 06:09)
Same 9 data sets, same scoring ("classes" found at Jaccard ≥ 0.8; "false" = kept groups matching no class or union of classes), seed 8101. `code/system/ceiling.py`. Logs: `results/loop5/x19-*.txt`.

| Data set | Findable* | Ward+CH | k-means+silhouette | GMM+BIC | HDBSCAN | k-means told true k | **ours: both** | ours: both+proj |
|---|---|---|---|---|---|---|---|---|
| iris | 1/3 | 1, 0 | 1, 0 | 1, 0 | 1, 0 | 1, 2 | 1, 0 | 1, 0 |
| wine | 3/3 | 3, 0 | 3, 0 | 1, 0 | 0, 2 | 3, 0 | 3, 0 | 3, 0 |
| cancer | 0/2 | 1, 1 | 1, 1 | 2, 0 | 0, 2 | 1, 1 | 1, 1 | 1, 1 |
| digits | 3/10 | 0, 0 | 3, 9 | 0, 4 | 0, 2 | 3, 7 | 3, 5 | 5, 18 |
| seeds | 1/3 | 1, 0 | 1, 0 | 0, 5 | 0, 3 | 2, 1 | 3, 0 | 3, 0 |
| ecoli | 1/5 | 1, 1 | 1, 1 | 1, 4 | 0, 2 | 1, 3 | 1, 0 | 2, 1 |
| yeast | 0/9 | 0, 8 | 0, 6 | 0, 7 | 0, 3 | 0, 9 | 0, 2 | 0, 5 |
| penguins | 1/3 | 1, 0 | 1, 0 | 3, 0 | 1, 0 | 2, 1 | 1, 0 | 3, 0 |
| glass | 0/5 | 1, 5 | 0, 1 | 0, 10 | 0, 2 | 1, 4 | 0, 1 | 1, 5 |
| **total (classes, false)** | 10 | 9, 15 | 11, 18 | 8, 30 | 2, 16 | 14, 28 | **13, 9** | **19**, 30 |

\* "Findable" = 2-means on the class and its nearest class gets ARI ≥ 0.8. This is a crude ceiling: methods beat it on penguins and seeds (unequal sizes fool 2-means), so it undercounts.

**Reading:**
- **"both" finds more classes than every published method and keeps the fewest false groups.** Only k-means told the true k finds more (14), and it invents 28 false groups.
- With the projected statistic, ours finds the most of all (19) at GMM's false rate (30).
- **Compare R7 (before loop 5):** on Zoo, Ward+CH beat us. On this broader panel the improved system is ahead. The panel matters: one data set can mislead.

## Scoring helper (06:10)
`code/system/score_variant.py <seed> <variant…>` scores any variant the same way every time:
- the real panel (9 sets);
- the made-up controls: one and two Gaussians, 12 shapes, planted at ratio 2.

It runs 4 low-priority processes, takes about a minute, and appends to `results/loop5/scoreboard.txt`.

## X21. Both statistics in both views, 4 tests per node at a quarter of the bar (06:11)

| Variant | Real: classes / false | Gaussians + shapes: found, false, no-group sets | Planted ratio 2: found, false |
|---|---|---|---|
| both | 13/43, 9 | 100/108, 135, 22/114 | 382/470, 108 |
| proj (node directions only) | 13/43, 36 | 80/108, 257, 29/114 | 432/470, 142 |
| both + either statistic | 19/43, 33 | 101/108, 266, 33/114 | 432/470, 141 |

**Reading:**
- The extra correction changes nothing. The projected statistic's p-values on non-Gaussian real classes are tiny, so they pass any bar.
- **Confirms that the luck model (one Gaussian) is the bottleneck**: real classes (handwritten digits) are not Gaussian, so a powerful test against a Gaussian splits them.

## X22. Luck = "one hump" instead of "one Gaussian" (06:12 to 06:15), REJECTED
**Idea:**
- Split the node's items at random in two halves.
- Learn the Ward split direction on one half.
- Project the other half on it and test for a single mode with Silverman's bandwidth test (1981): smoothed bootstrap with the variance correction, and Hall and York's factor 1.13.
- Holding out half avoids using the data twice. Skewed or heavy-tailed classes are one hump, so they should not be split.

**First version:** a p-value floor again (count p ≥ 1/51 = 0.02 above the bar; the E17 lesson). Fixed with a normal fit to the bootstrap critical bandwidths.

**Calibration** (1-D, n = 200, 5 runs):
- one Gaussian: p 0.06 to 0.9;
- two groups 4 sd apart: p 10⁻⁸ to 10⁻³;
- 3 sd apart: p 10⁻⁴ to 0.06;
- **but lognormal: p 0.001 to 0.3, uniform: p 0.01 to 0.3.** Silverman's test sees spurious bumps in skewed tails and flat tops.

| Variant | Real | Gaussians + shapes | Planted ratio 2 |
|---|---|---|---|
| both + one hump | **5/43**, 6 | 89/108, 96, **17/114** | **241/470**, 77 |

**Reading:**
- Fewer false finds on shapes, but holding out half the items and a weak test cost most of the power.
- The idea (luck = one hump) is still right in principle. This test is too weak and badly calibrated for it.
- Possible next step: Hartigan's dip test, which is calibrated against the uniform, the hardest one-hump case.

## X23. Tail-matched luck model (06:16 to 06:18), REJECTED
**Idea:**
- Real classes are often heavier-tailed than a Gaussian.
- Measure the node's tail weight (Mardia's multivariate kurtosis b2 against its Gaussian value p(p+2)).
- If it is heavier, draw luck from a Gaussian scale mixture (rows times √w, w ~ Gamma with the same E[w²]).
- If it is lighter (two groups, a ring), keep the Gaussian. One-sided, so it should never lose real groups.

| Variant | Real | Gaussians + shapes | Planted ratio 2 |
|---|---|---|---|
| both | 13/43, 9 | 100/108, 135, 22/114 | 382/470, 108 |
| both + tails | 11/43, **26** | 100/108, 166, 29/114 | 390/470, 108 |
| either + tails | 18/43, **51** | 101/108, 355, 46/114 | 437/470, 131 |

**Reading:**
- **The opposite of the prediction.** With heavy-tailed luck, Ward's top split peels off outlying points, and that split has a *smaller* between-group share than a Gaussian's.
- So the heavy-tailed luck model is easier to beat, not harder. Kimes's statistic is not monotone in tail weight.
- **Lesson: a "fairer" luck model must be checked through the whole statistic, not by intuition.**

## X24. Fresh-seed check of the v1.3 candidate "both" (06:19)
Control seeds never used before (7911, 7912, 7913). Logs: `results/loop5/fresh-*.txt`.

| Variant | Gaussians + shapes: found / false groups / no-group sets with a false group | Planted ratio 2: found / false |
|---|---|---|
| v1.1 | 87/108, 103, 12/114 | 353/427, 103 |
| **both** | **98/108**, 92, 12/114 | 349/427, 101 |

The development result holds on fresh seeds: more separated groups found, the same false rate, and planted unchanged within noise.

## X25. A third, sparse view (06:21 to 06:23), NOT ADOPTED
**Idea:** keep only the ⌈√d⌉ features with the largest between-half share of an initial Ward split (sparse hierarchical clustering, Witten and Tibshirani 2010). The selection is redone inside every luck draw, so the test stays honest. Groups still come from the full node. Three views at a third of the bar each.

| Variant | Real | Gaussians + shapes | Planted ratio 2 |
|---|---|---|---|
| both (v1.3) | 13/43, 9 | 100/108, 135, 22/114 | 382/470, 108 |
| three views | 11/43, 10 | 102/108, 117, 20/114 | 373/470, 99 |

Slightly fewer false groups on the controls, fewer real classes. The third test's share of the bar costs as much as the view gains. **Not adopted.**

## X20. Zoo and the frogs on the new variants (Kaggle `levels-dev-x20`, 06:15 to 06:24)
The first push failed: Kaggle only receives `.py` files, so `variants.json` was missing. Fixed with a `variants_py.py` copy.

| Data set | v1.1 | both (v1.3) | both + proj |
|---|---|---|---|
| Zoo (7 classes) | 2 classes exactly, 6 real groups, 0 false | same | 1 class, 2 real, 0 false |
| Frog species (10 per repeat, 4 repeats) | 4/40, false 22 | 4/40, false 34 | **10/40, false 222** |

**Reading:**
- On Zoo, v1.1 and v1.3 now go deeper: mammals; fish + amphibians + reptiles against the rest; then two more real unions (sizes 21 and 17). Every group kept is real.
- On the frogs, the projected statistic finds 2.5 times more species but invents about 55 groups per repeat. Frog call features are not Gaussian (the luck-model bottleneck again).

## X26. One-hump veto on top of the projected statistic (06:21 to 06:26): **the key trade, made visible**
**Idea:**
- The projected statistic proposes a split. A veto then asks whether the projection along the split line is more than one hump.
- The veto's luck is the **best one-hump histogram fit to the data itself**: isotonic fits rising to a mode and falling after it, the idea behind Hartigan's dip and Müller-Sawitzki excess mass. So it is calibrated for skewed, flat or heavy-tailed single humps.
- Draws come from that fit; p uses a normal fit to the misfits.

**Calibration** (1-D, n = 200, 5 runs, p-values):

| Case | p-values |
|---|---|
| one Gaussian | 0.23 to 0.92 |
| lognormal | 0.5 to 0.6 |
| uniform | 0.06 to 0.85 |
| two groups 3 sd apart | 0.14 to 0.91 (not detected) |
| two groups 4 sd apart | 0.0004 to 0.28 |
| unequal 150/50, 4 sd apart | 0.36 to 0.81 (not detected) |

The test is well calibrated but has little power.

| Variant | Real | Gaussians + shapes: found, false, no-group sets | Planted ratio 2 |
|---|---|---|---|
| both (v1.3) | 13/43, 9 | 100/108, 135, 22/114 | 382/470, 108 |
| both + proj | 19/43, 30 | 101/108, 266, 33/114 | 432/470, 141 |
| **proj + one-hump veto** | **5/43, 1** | 78/108, **28, 6/114** | 425/470, 128 |

**Reading, the main finding of loop 5:**
- Requiring two humps removes almost all false finds on shapes (no-group sets 22 → 6) and keeps planted groups. Planted groups at ratio 2 are islands.
- But it **loses almost every real class** (13 → 5). Real classes 4 to 6 noise units apart are **not islands with a valley between them**. They are shifts in where the data sits, overlapping at the edges. This is what the frogs showed in loop 2 ("levels as tendencies without borders").
- So there are two possible definitions of a level, and each fails on one side:
  - **(a) "not one Gaussian"**, our luck model. It finds real overlapping classes, but also calls any non-Gaussian blob (ring, curve, skewed digit class) a level.
  - **(b) "more than one hump"**. It never calls a single blob a level, but misses most real classes.
- **For the owner [generality decision]:** which definition do we mean by a level of abstraction? Or do we report both, as a label: "island" (b) versus "tendency" (a only)?
- Cost: this run took 4 minutes 20 seconds, too slow; the veto's draws should be cut if it is reused.

## X27. "Island or tendency" as a label on every kept split (06:26 to 06:29): **ADOPTED as a label in v1.3**
Every kept split gets `island = True` if its projection along the split line passes the one-hump test (X26) at 0.05, using 20 draws to keep it fast. It is only a label; the groups are unchanged.

| Family | Real groups labelled island | False groups labelled island | For comparison, "bordered" on false groups |
|---|---|---|---|
| two Gaussians | 78/100 | 2/8 | 8/8 |
| shapes | | **30/133** (ring 6/26, curve 4/28, spiral 16/42) | 102/127 |
| planted ratio 2 | 299/304 | 77/78 (sibling unions, real structure) | |
| real panel (9 sets) | 13/25 | 4/12 | |

On the real panel:
- iris, digits and penguins groups are islands;
- **wine 0/4, seeds 0/4 and breast cancer 0/1 are tendencies**;
- ecoli 2/5.

**Reading:**
- "Island" is a much better description than "bordered": it marks only 23% of shape artefacts, against 80%.
- On real data, half the true groups are tendencies, so "island" cannot be a gate. Each level now comes with its kind: **island** (a valley between the groups) or **tendency** (a shift in where the data sits).
- This is the owner's definition question made concrete. The system reports both and lets the reader choose.

## X28. Split-half replication (06:29 to 06:30): **THE BEST SEPARATOR SO FAR**
This is the "cross-validated" part of the core question.
- Split each real set's items into two random halves A and B, and run v1.3 on each.
- Carry every A group to B: each B item takes the group of its nearest A item.
- The A group counts as replicated if some B group matches it at Jaccard ≥ 0.7.
- 3 repeats. `code/system/x28_replicate.py`. Logs: `results/loop5/x28-*.txt`.

| Data set | Real groups replicated | False groups replicated |
|---|---|---|
| iris | 6/6 | |
| wine | 1/6 | 0/2 |
| breast cancer | 1/2 | 1/2 |
| digits | 3/7 | |
| seeds | 2/5 | 0/1 |
| ecoli | 12/14 | 1/1 |
| yeast | | 0/9 |
| penguins | 6/6 | |
| glass | 0/2 | 0/2 |
| **total** | **31/48 (65%)** | **2/17 (12%)** |

**Reading:**
- False groups almost never come back in an independent half; real groups mostly do.
- It fails where half the data is below the detection limit: wine at 89 items. It also needs twice the data for the same power, so it should be a label (or a check for data sets of a few hundred items or more), not a gate.
- **This is the measurable meaning of "a level that holds"**: one that appears again in fresh data. The same tool extends to the core question across branches: carry the levels of one branch to another and see whether they reappear.

## X29. Replication on the made-up families (06:31)
Each case has 480 items, so each half has 240. `code/system/x29_replicate_ctl.py`.

| Family | Real groups replicated | False groups replicated |
|---|---|---|
| two Gaussians 4 to 6 apart | 30/32 | 2/2 |
| planted ratio 2 | 89/91 | 24/26 (sibling unions: real structure) |
| shapes (ring, flat, flat-long, curve, spiral, cross, skewed, heavy) | | **28/75 (37%)** |

## X30. "Replicated" as a label on full-data groups (06:31 to 06:33): **ADOPTED as an optional label**
`find_levels(X, replicate=True)` runs the system on two random halves. A full-data group is labelled replicated if its part in **each** half matches a group found there (Jaccard ≥ 0.7). It costs 2 extra runs.

| Data | Real groups labelled replicated | False groups labelled replicated |
|---|---|---|
| real panel (9 sets) | 12/25 (48%) | 2/12 (17%) |
| two Gaussians | 62/66 | 4/6 |
| shapes | | 16/133 (12%) |

On the real panel by set: iris 2/2, penguins 2/2, ecoli 5/5, glass 1/1 and breast cancer 1/1 replicate; wine 0/4, seeds 0/4 and digits 1/6 do not (half-size data is below the limit).

**Reading:**
- **"Replicated" is strong evidence** (12 to 17% of false groups earn it).
- **"Not replicated" is inconclusive on small sets**, because each half has half the power.
- Together with "island", every level now carries two pieces of evidence beyond the luck test: what kind it is (island or tendency) and whether fresh data finds it again.

## X31. Cross-branch levels, the core question on real data (06:32 to 06:34): **WORKS**
**Data:** penguins with species, island and sex (palmerpenguins, CC0; Kaggle `levels-dev-penguins3`).

**Method:**
- Run v1.3 inside each branch.
- Carry every group of one branch to another by nearest neighbour. It transfers if some group there matches it (Jaccard ≥ 0.7).
- Scaling is either pooled (branch differences kept) or per branch.
- `code/system/x31_branches.py`. Logs: `results/loop5/x31-*.txt`.

**Branches = sex:**

| Branch | Groups found (size: make-up) |
|---|---|
| female (165) | 58 Gentoo; 107 Adelie + Chinstrap; 29 Chinstrap; 78 Adelie (73) + 5 Chinstrap |
| male (168) | 61 Gentoo; 107 Adelie + Chinstrap; 34 Chinstrap; 73 Adelie |

- **All 3 species found in each sex** (pooled data: 1 of 3), plus the nested level "Adelie + Chinstrap" against Gentoo.
- Transfers: female → male 3/4 (pooled scaling) or 4/4 (per branch); male → female 4/4 both ways.

**Branches = island:**
- Biscoe: Adelie against Gentoo, found.
- Torgersen (Adelie only): nothing, which is correct.
- Dream (Adelie and Chinstrap): nothing, a miss. Sex still blurs them within the island.
- Biscoe's groups do not transfer to Dream or Torgersen. That is correct: those islands have no Gentoo.

**Reading:**
1. **A nuisance factor hides a level.** Sex adds body-mass spread that blurs Adelie against Chinstrap. Looking inside each branch removes it and the species level appears. This is the A10 round 6 idea (recordings) working for the first time on real data.
2. **The same levels hold across branches** (8/8 transfer with per-branch scaling): the cross-validation in the core question, measured.
3. **A level that should not transfer does not** (Gentoo is absent from two islands).
4. **For the owner:**
   - The branch variable must be known: sex here, district or section in the news archive.
   - Which variables count as "nuisance" and which as "branches to compare" is a [generality] choice.

## X32. The cross-branch tool on made-up data (06:35 to 06:37)
**Set-up:**
- Planted levels (2 levels, ratio 2, 480 items, 4 and 10 features).
- Half the items form branch B. The whole of branch B is moved by a nuisance shift (3 or 6 noise units per feature, along a random direction).
- Control: a branch with **different** planted levels.
- 2 seeds × 2 repeats. `code/system/x32_branches_ctl.py`.

| Measure | Result |
|---|---|
| True groups found, pooled data (nuisance shift present) | 94/130 (72%) |
| True groups found, within each branch | **249/260 (96%)** |
| Transfer A → B when levels are shared | **150/152 (99%)** |
| Transfer A → B when levels are different (should be about 0) | **53/152 (35%)** |

**Reading:**
- It confirms X31: a nuisance factor hides levels, analysing within branches recovers them, and shared levels transfer.
- **But the transfer count has a high chance rate (35%).** Two unrelated sets of 2 to 3 big groups can line up by chance under nearest-neighbour carrying.
- **Before transfer can be used as evidence, it needs a baseline**: e.g. the transfer rate after shuffling branch B's items within each of its own top-level groups, or the "different levels" rate measured per data set.
- Penguins' 8/8 is well above 35%, but this caveat applies to every cross-branch claim from now on.

## X33. A stricter transfer rule against the chance rate (06:37 to 06:39)
Same made-up branches as X32 (seed 8800). The `TRANSFER` switch in `x32_branches_ctl.py`.

| Transfer rule | Shared levels transfer | Different levels "transfer" (chance) |
|---|---|---|
| best match at Jaccard ≥ 0.7 (X32) | 76/78 | 31/78 (40%) |
| Jaccard ≥ 0.9 | 73/78 | 16/78 (21%) |
| the parent must transfer too | 72/78 | 19/78 (24%) |
| **mutual**: the match, carried back, matches the group again (0.7) | **74/78 (95%)** | **11/78 (14%)** |

**Adopted for cross-branch claims: the mutual rule.** It is symmetric, keeps 95% of shared levels and cuts the chance rate to 14%.

Penguins with the mutual rule (`results/loop5/x33-penguins-mutual.txt`):
- per-branch scaling: female → male 4/4 and male → female 4/4;
- pooled scaling: 3/4 each way.

The X31 result holds under the stricter rule.

## X34. Human Activity Recognition, branches = people (Kaggle `levels-dev-har`, 06:40 to 06:44): **THE CORE QUESTION, ANSWERED ON REAL DATA**
- **Data:** UCI 240, 30 people, 6 activities, 561 sensor features. The activities are nested in "moving" (walk, up, down) and "still" (sit, stand, lie).
- **Licence:** CC BY 4.0. Read from two secondary pages: UCI's related HAR data-set page (341) and a data-set catalogue. UCI's own page 240 did not load.
- **Run:** v1.3 inside each of 6 people, then mutual transfer between every pair. `code/system/har_kaggle.py`.

**Result** (`results/loop5/x34-har.txt`; 37 s on Kaggle):

| Person | Items | Levels found (each with its kind) |
|---|---|---|
| 1 | 347 | **MOVING / STILL**; walk, up, down separately (up and down: islands; walk: a tendency); a nested "walk + down" |
| 2 | 302 | **MOVING / STILL**; walk, down, lie; "stand + sit" |
| 3 | 341 | **MOVING / STILL** only |
| 4 | 317 | **MOVING / STILL**; walk, up, down; "walk + up" |
| 5 | 302 | **MOVING / STILL** only |
| 6 | 325 | **MOVING / STILL**; "stand + sit" against "lie (+ some sit)" (tendencies) |

Mutual transfer between people (groups of the row person that hold in the column person):

| From \ to | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| 1 | - | 3/8 | 3/8 | 3/8 | 3/8 | 3/8 |
| 2 | 3/8 | - | 3/8 | **6/8** | 3/8 | 5/8 |
| 3 | 2/2 | 2/2 | - | 2/2 | 2/2 | 2/2 |
| 4 | 3/6 | **6/6** | 3/6 | - | 3/6 | 3/6 |
| 5 | 2/2 | 2/2 | 2/2 | 2/2 | - | 2/2 |
| 6 | 2/4 | 4/4 | 2/4 | 2/4 | 2/4 | - |

**Reading:**
1. **The top level (MOVING against STILL) is found in all 6 people, always as an island, and holds between every pair.** This is a shared level across branches, found without labels and cross-validated: the core question, answered on one real data set.
2. **The finer level (individual activities) is found in 3 of 6 people** and holds between some of them (person 4 → 2: 6/6). The "still" activities (sit, stand) rarely separate: they are tendencies (sitting and standing look alike to a waist phone).
3. The structure found matches how the data was designed (activities nested in moving and still) with no labels used. The levels differ in strength: the coarse level is universal, the fine level depends on the person (the amount of data and how each person moves).

## X36. Centring a crossed nuisance on made-up data (06:43)
Same set-up as X32 (seed 8820), mutual transfer rule. Pooled: 51/69 true groups. **Centred by branch, then pooled: 66/69.** Within each branch: 134/138. Mutual transfer: shared levels 77/82, different levels 7/82. This confirms X35.

## X35. Centring a known branch: crossed versus nested (06:41)
Penguins, pooled run after standardising each branch on its own. 3 seeds. `code/system/x35_centre.py`.

| Branch removed | Species found (each seed) | False groups |
|---|---|---|
| none | 1/3 | 0 |
| **sex (crossed with species: every species has both sexes)** | **3/3, 3/3, 3/3** | 0 |
| island (nested: Gentoo only on Biscoe, Chinstrap only on Dream) | 0/3 | 0 |

**Reading:** this is the crossed-versus-nested distinction from the design of experiments (analysis of variance).
- **A known factor that cuts across the levels can be removed, and doing so reveals them** (here, the spread between sexes was hiding species).
- **A factor the levels sit inside must not be removed**: it takes the levels with it. This explains A10 round 6, where subtracting each recording's mean removed every frog group (recordings are nested in species).
- **Candidate [generality] rule for the owner:** before removing a branch, check that it is crossed with the levels (each branch contains several groups, and each group appears in several branches).

## X38. Removing an unknown nuisance by dropping the first principal component (06:46 to 06:47): **REJECTED, clearly**
**Idea:** sex in penguins is mostly overall size, and size is usually the first principal component (PC1). So project out PC1 and run v1.3. `code/system/x38_pc1.py`, seed 8101.

| Set | Raw: classes found | Without PC1 |
|---|---|---|
| penguins | 1/3 | 0/3 |
| iris | 1/3 | 0/3 |
| wine | 3/3 | 0/3 |
| breast cancer | 1/2 | 0/2 |
| digits | 3/10 | 0/10 |
| seeds | 3/3 | 0/3 |
| ecoli | 1/5 | 0/5 |
| yeast, glass | 0 | 0 |

**Every class found is lost.** PC1 carries the classes, not the nuisance: the biggest direction of spread is usually the levels themselves.

Recorded as error **E28**. **Lesson:** a nuisance cannot be identified from the features alone. That is why X35 needs the branch variable to be **known** (sex, person, district). Idea 18 (find the nuisance by itself) stays open, but "biggest direction = nuisance" is false.

## X37. HAR, all 30 people, and the pooled sample (Kaggle `levels-dev-har2`, 06:44 to 06:51)
`code/system/har_kaggle2.py`, `results/loop5/x37-har30.txt`.

**Number of people (of 30) in which each level is found (Jaccard ≥ 0.8):**

| MOVING | STILL | walk | up | down | lie | sit | stand |
|---|---|---|---|---|---|---|---|
| **30** | **30** | 11 | 12 | 11 | 9 | 0 | 0 |

**Pooled sample** (60 items per person, 1,800 in all): only MOVING / STILL is found, with no false groups. Centring each person (person is crossed with activity) does not change that.

**Reading:**
- The top level is universal: 30 of 30 people, found independently.
- The fine level shows up in about a third of the people, and only for moving activities and lying. Sitting and standing never separate.
- Pooling more people does not reveal the fine level: 1,800 pooled items find less than about 300 items from one person. **Differences between people blur the fine level, and centring does not remove them.** The person effect is not just a shift: each person's whole pattern differs.
- So for this data the fine level is a **within-branch** level. That is an answer the core question allows: some levels are shared, others are local.

## X39. Hartigan's dip as the island test (06:48 to 06:52)
`code/system/x39_dip.py` (a mode-point version of the dip, with a uniform null) against the X26 one-hump test. 1-D, n = 300, 30 draws each. `results/loop5/x39-dip.txt`.

| Case | Dip: share significant | One-hump: share significant |
|---|---|---|
| one Gaussian, skewed, heavy tails | 0/30 each | 0/30 each |
| flat (uniform) | 3/30 | 3/30 |
| two Gaussians 2.5 apart | 0/30 | 0/30 |
| two Gaussians 3 apart | **9/30** | 1/30 |
| two Gaussians 4 apart | **30/30** | 22/30 |
| unequal 4 apart (240 against 60) | 0/30 | 1/30 |

**Reading:**
- The dip has more power on equal-sized groups, with the same false rate.
- Both miss unequal groups: a small group sits on the big group's shoulder, so there is no dip in the 1-D projection.
- **Candidate swap for the island label: use the dip.** Not yet done in `levels_v1.py`. The swap would make more real groups islands but would not fix the unequal case.

## X40. The island label with the dip instead of the one-hump test (06:52 to 06:54): **OPTION, not the default**
Switch `island_test='dip'` in `levels_v1.py`. Same cases as X27. `code/system/x40_real.py`, `results/loop5/x40-*.txt`.

| Groups labelled island | One-hump test (X27) | Dip (X40) |
|---|---|---|
| real panel, real groups | 13/25 (52%) | **24/26 (92%)** |
| real panel, false groups | 4/12 (33%) | 3/9 (33%) |
| two Gaussians, real groups | 78/100 | 64/66 (97%) |
| two Gaussians, false groups | | 4/6 |
| shape artefacts | 30/133 (23%) | **54/131 (41%)** |

(The kept groups differ slightly between the runs because the dip uses the random draws differently.)

**Reading:**
- With the more powerful test, **wine and seeds are islands after all** (4/4 and 2/2). The X27 conclusion that they are "tendencies" depended on the test's weak power. "Island against tendency" is a matter of degree, and the answer depends on the test used.
- **Trade:**
  - The dip separates real from false groups better on the real panel (92% against 33%).
  - But it calls more shape artefacts islands (41% against 23%), because rings and curves projected onto a line often do have two humps.
- **Kept as an option.** The default stays the one-hump test, the stricter one. A correction to X27's wording is noted here; X27's numbers stand.

## X41. Combining the evidence labels into a graded score (06:54 to 06:55)
Real panel, seed 8101. For each kept group: island (one-hump) and replicated. `code/system/x41_combo.py`, `results/loop5/x41-*.txt`.

| Evidence labels a group carries | Real groups | False groups | **Share real** |
|---|---|---|---|
| none | 8 | 7 | 53% |
| one (island or replicated) | 9 | 4 | 69% |
| **both** | 8 | 1 | **89%** |
| total | 25 | 12 | 68% |

**Reading:**
- The labels add up. A group with both is very likely real (8 of 9); a group with neither is a coin toss.
- This suggests **reporting a level's evidence count (0, 1 or 2), not a yes/no**. A user (or the news archive) can choose a strictness without re-running anything.
- Dropping every group with no evidence would keep 17/25 real groups and 5/12 false ones.
- [experiment]. It is ready to show the owner as a way to present results. It is not a change to the test.

## X42. 20 Newsgroups, text with nested labels (Kaggle `levels-dev-news20`, 06:57 to 07:05)
**Data:** UCI 113, licence CC BY 4.0 (read from the UCI page summary).
- 100 posts per group, each at least 30 words, 2,000 in all; headers, footers and quotes removed.
- TF-IDF (5,000 words), then truncated SVD to 20 or 50 dimensions, then unit length (linear algebra only).
- `code/system/news20_kaggle.py`, `results/loop5/x42-news20.txt`.

**Strict score (Jaccard ≥ 0.8 with a group, a topic or a union):** 0/20 groups and 0/6 topics, with 22 (SVD 20) and 30 (SVD 50) "false" groups.

**But read the groups** (SVD 50; size: biggest labels):

| Group found | Make-up | Reading |
|---|---|---|
| 124 | hockey 66, baseball 52, motorcycles 3 | **sport**: 95% pure; holds 118 of 200 sport posts |
| 1,003 | Mac, Windows, PC hardware (93 to 94 each) | computer hardware and operating systems |
| 873 | Mideast 84, guns 83, politics misc 81 | holds 248 of 300 politics posts, **but it is only 28% politics** (it also holds religion, medicine, autos, ...). Corrected at 07:28, after X56: the first reading called it "politics" |
| 75 | Mideast 64 | **one newsgroup almost alone** (85% pure) |
| 125 | Christian 51, religion misc 38, atheism 25 | **religion**: 91% pure |
| 90 | autos 45, motorcycles 37 | **vehicles**: 91% pure |

**Reading:**
- The system finds the **topic level** (sport, computers, politics, religion, vehicles) and one fine group (Mideast), nested correctly.
- But every group is "impure" by the strict 0.8 rule: it catches 60 to 80% of a topic, plus nearby posts.
- **Text clusters are tendencies** (only 7 of 25 groups are islands). Short posts are noisy, and many posts do not belong clearly to their newsgroup (sci.electronics posts sit with computers, sci.med with autos in one mixed group).
- The strict Jaccard 0.8 scoring was designed for numeric data with clean classes. **Text needs a softer score** (purity, and the share of a topic caught), which the owner should agree to before it is used.
- It is relevant to the news archive: news stories will behave like this, not like iris.

## X43. Per-feature standardising hides groups that sit in one feature (07:00 to 07:03): **A COMPONENT ERROR (E29)**
**How it was found:** a timing run (two Gaussians 4 apart in feature 1, plus 9 pure-noise features, n = 250 to 1,000) found **0 groups** in every case.

**Diagnosis:**
- Standardising divides each feature by its sd.
- For a 50/50 mixture `sep` apart, the sd is about √(1 + sep²/4), roughly sep/2. **After standardising, the separation is capped near 2 sd, however far apart the groups are.**
- The 9 noise features then dominate the Ward tree. Ward's top split matches the truth only weakly (adjusted Rand index 0.30 at 4 apart, **0.09 at 6 apart**: worse as the groups move further apart).
- The noise-edge directions cannot help, because every standardised feature now has variance 1.

**Why earlier tests missed it:** made-up families spread the separation over random directions (all features share it), and real sets have signal in many features. Groups that live in **one** feature out of many were never tested. This is exactly the case of a news feature (a word, a district flag) that separates stories.

Recorded as **E29**: component C0, scaling. The data-preparation step was never given a research card.

## X44. A nearest-neighbour noise scale (07:03 to 07:07)
**Fix tried:** `scale='nn'`.
- For each feature, use the median absolute difference between each item and its nearest neighbour (found in sd-scaled space), × 1.4826/√2.
- Nearest neighbours are almost always in the same group, so this measures **within-group** spread only.

| Two Gaussians, feature 1 only | sd scale (v1.3) | nn scale |
|---|---|---|
| n 1000, d 10, 4 apart | 0 groups | **2 groups (478/522)** |
| n 1000, d 10, 6 apart | 0 | **2 (500/500)** |
| n 500, d 10, 4 apart | 0 | **2** |
| n 250, d 10, 4 apart | 0 | **2** |
| n 500, d 50, 6 apart | 0 | **2** |
| n 1000, d 2, 4 apart | 2 | 2 |
| one Gaussian, d 10 (3 draws) | 0 | **0, 0, 0** |

**Research card for C0, scaling** (§1b, written late; E29 shows it was never done):

| Source | How it was read | What it says |
|---|---|---|
| Milligan & Cooper (1988), "A study of standardization of variables in cluster analysis", *Journal of Classification* (doi 10.1007/bf01897163; 1,103 citations) | OpenAlex record only; **paper not read** | The classic comparison of scaling methods. From memory, **to be checked**: dividing by the range beat dividing by the sd, because the sd is inflated by group structure, the same effect as E29 |
| Art, Gnanadesikan & Kettenring (1982), "Data-based metrics for cluster analysis" | OpenAlex record (zbMATH) only; **not read** | From memory, **to be checked**: estimates the within-group covariance from the closest pairs of items, without knowing the groups. That is the idea behind `nn_scale`, so the nn scale is a known method, not a new one |

- Neither paper was read in this loop; both go on the reading list for the owner.
- The nearest-neighbour scale is a one-feature-at-a-time simplification of Art et al.'s idea (as remembered).

Full scoreboard (real panel and controls): see X45.

## X45. The nearest-neighbour scale on the full scoreboard (06:58 to 07:09): **TRADE, kept as an option**
`score_variant.py 8101 both nnscale` (both = v1.3 default).

| Variant | Real panel classes | Real false | Made-up found | Made-up false | No-group sets with a false group | Planted (ratio 2) |
|---|---|---|---|---|---|---|
| v1.3 (sd scale) | 13/43 | 12 | 100/108 | 141 | 22/114 | 388/470, 105 to 108 false |
| **nn scale** | 10/43 | **3** | 92/108 | 169 | 30/114 | 393/470, 105 false |

**Reading:**
- On real data the nn scale is much more careful: 3 false groups against 12, but 3 fewer classes.
- On the made-up controls it is worse: more false groups on the no-group shapes. A plausible cause: on a ring or a curve, nearest-neighbour differences are tiny along the shape, so the scale is too small and the shape's spread looks like structure. Not yet checked.
- **The controls do not contain the E29 case** (groups in one feature of many), so they cannot reward the fix. **Add a "one-feature groups" family to the controls** before judging further. That is a control gap, recorded here.
- Kept as `scale='nn'`. The default stays the sd scale.

## X46. A new control family: groups in one feature, mixed units (07:10 to 07:12)
`validate_v1.py onefeat`, seed 7920, 4 repeats.
- Two groups apart in feature 1 only, 240 items.
- The other features are pure noise, and every feature gets random units (sd 0.1 to 10), so a method must still cope with mixed units.
- A no-group case uses the same mixed units.
- Logs: `results/loop5/x46-*.txt`.

| | sd scale (v1.3) | **nn scale** |
|---|---|---|
| true groups found (9 cases × 4 × 2 = 72) | 6/72 | **52/72** |
| false groups | 6 | 4 |
| one Gaussian, mixed units (d 5, 10, 22): sets with a false group | 0/12 | 0/12 |
| 6 apart, d 10 | 0/8 | 8/8 |
| 8 apart, d 22 | 0/8 | 8/8 |

The control gap from X45 is closed, and on it the nn scale is far better. Neither scale finds groups 4 apart in one feature at n = 240: that is at the detection limit.

## X47. Where the nn scale's extra false groups come from (07:12 to 07:14)
Shapes family per shape, seed 7903 (`results/loop5/x47-shapes-*.txt`).

| Shape | False groups, sd scale | False groups, nn scale |
|---|---|---|
| ring d10 | 0 | 8 |
| curve d10 | 0 | 8 |
| spiral d10 | 2 | 6 |
| flat d10 | 2 | 6 |
| cross d10 | 0 | 4 |
| ring d2 | 26 | 34 |
| spiral d2 | 42 | 30 |
| curve d2 | 28 | 24 |
| all other shapes | about the same | about the same |

**Reading:**
- The extra false groups are rings, curves and spirals in 10 features. These shapes live in 2 features plus 8 noise features.
- The sd scale hid them, exactly as it hid the one-feature groups (E29).
- The nn scale reveals them, and then the system cuts them, **as it already cuts every ring in 2-D (E14)**.
- **So the nn scale does not add a new error. It removes a mask that was hiding the old ring error (E14) in higher dimensions.** The made-up "false" count under the sd scale was partly flattering, for the same reason as E26.

**Proposed for the owner:**
- make the nn scale the default (v1.4);
- treat rings and curves as the open E14 question ("is a ring one level or two?"), which the owner has to answer anyway.

Not switched yet. It is a change to a core component and the real panel trade is 10/43 classes with 3 false, against 13/43 with 12 false.

## X48, X49. The scales set by set, and a compromise scale (07:14 to 07:16)
X49 tries `scale='mix'`: the geometric mean of the nn and sd scales. Seed 8101. `code/system/x48_perset.py`, `results/loop5/x48-*.txt`, `x49-*.txt`.

| Set | sd (v1.3): classes, false | nn: classes, false | mix: classes, false |
|---|---|---|---|
| iris | 1/3, 0 | 1/3, 0 | 1/3, 0 |
| wine | 3/3, 0 | 2/3, 1 | 2/3, 1 |
| breast cancer | 1/2, 1 | 0/2, 0 | 1/2, 1 |
| digits | 3/10, **5** | 3/10, **0** | 3/10, 3 |
| seeds | 3/3, 0 | 2/3, 1 | 2/3, 1 |
| ecoli | 1/5, 0 | 1/5, 0 | 1/5, 0 |
| yeast | 0/9, **5** | 0/9, **0** | 0/9, 0 |
| penguins | 1/3, 0 | 1/3, 0 | 1/3, 0 |
| glass | 0/5, 1 | 0/5, 1 | 0/5, 1 |
| **total** | **13/43, 12** | **10/43, 4** | **11/43, 7** |
| one-feature controls (X46) | 6/72, 6 false | 52/72, 4 false | 48/72, 4 false |

**Reading:**
- The nn scale removes all false groups on digits and yeast, the two high-dimensional and messy sets. It loses one class each on wine, seeds and cancer: the classes that touch, where a nearest neighbour is sometimes in another class.
- The mix sits in between on everything. It is no better than choosing.
- (The total false count for nn is 4 here against 3 in X45, because of a different random path; the same seed gives the same classes.)
- **Rejected: mix.** The choice is between sd and nn, and it belongs to the owner, with X47's reading: nn removes a mask rather than adding an error.

## X50. Penguins by sex under the nn scale (07:17)
Same as the sd scale: 3/3 species in each sex, and 4/4 levels transfer mutually (`results/loop5/x50-penguins-nn.txt`).

## X51. A soft score for noisy data (07:18 to 07:20) [experiment, thresholds NOT agreed]
`experiment.soft_score`: a class counts as softly found if some kept group is at least 70% that class **and** holds at least 50% of it.

On the real panel (v1.3, seed 8101): **soft 18/43 against strict 13/43.**
- Extra classes: cancer +1, digits +1, ecoli +1, yeast +1, glass +1.
- Only moderately more lenient. It will be used on text (X53) because the strict score finds nothing there.

## X52. HAR, 30 people, nn scale (Kaggle `levels-dev-har3`, 07:16 to 07:22)
`results/loop5/x52-har-nn.txt`. Seed 8902 (X37 used 8901: the per-person runs differ only in the random draws).

Number of people (of 30) in which each level is found:

| Level | sd scale (X37) | nn scale |
|---|---|---|
| MOVING | 30 | 22 |
| STILL | 30 | 23 |
| walk | 11 | 8 |
| up | 12 | 10 |
| down | 11 | 14 |
| **lie** | 9 | **26** |
| **sit** | 0 | **4** |
| **stand** | 0 | **8** |
| groups per person (mean) | 5 | 10.4 |

**Reading:**
- The nn scale finds the fine level much more often: lying in 26 of 30 people, and for the first time sitting and standing. These activities differ in a few sensor features (the gravity direction), exactly the E29 case.
- It finds the top level less cleanly: 22 to 23 against 30. Lying now splits off first, so "STILL" no longer appears as one group in some people.
- It keeps twice as many groups, and their purity is not measured here.
- **Both scales see true structure; they see different levels.** That supports keeping the scale as a reported choice, or running both and reporting both trees.

## X53. Agreement between the two scales as evidence (07:22 to 07:24): **STRONG ON REAL DATA**
Run v1.3 with the sd scale and with the nn scale on the same items. A group "agrees" if the other scale's tree has a group matching it at Jaccard ≥ 0.8. `code/system/x53_bothscales.py`, `results/loop5/x53-*.txt`.

**Real panel (9 sets, seed 8101):**

| | Real groups | False groups |
|---|---|---|
| sd-scale groups found by **both** scales | **20** | **0** |
| sd-scale groups found by the sd scale only | 5 | 12 |
| nn-scale groups found by the nn scale only | 2 | 3 |

- **All 12 false groups of v1.3 on the real panel are found under one scale only.**
- Requiring agreement keeps 20 of 25 real groups (80%) and removes every false one.
- This is the best real-data filter found in loop 5: compare island + replicated (X41) at 8 real and 1 false.

**Made-up controls** (two Gaussians, one Gaussian, ring, curve, flat; d 2 and 10; 3 repeats; seed 7930):
- Both scales: 12 real, **25 false**. One scale only: sd 19 false, nn 45 false.
- The false groups that agree are the shape cuts (rings, curves, flats). Both scales cut those shapes the same way, so agreement cannot remove them. This is the E14 question again, not a failure of the filter.

**Reading:**
- On real data, the false groups come from **how the features were weighted**. A level that holds when the weighting changes is robust, just as a level that holds in fresh data (replicated) or in another branch (transfer) is robust.
- **"Holds under a change" is turning out to be the common idea behind every useful piece of evidence in loop 5:** fresh halves (X30), other branches (X33), other scales (X53).
- **Candidate [generality] for the owner:** a level is something that survives reasonable changes to the data and the method. That is close to the stability idea in the literature (e.g. Ben-Hur et al. 2002, cited from memory, not read).

## X54. Agreement between Ward and average linkage (07:24 to 07:25): **REJECTED**
Same as X53, but the "other" run uses average linkage instead of a different scale (`code/system/x54_agree.py` with `OTHER={"link":"average"}`). In the output the label "nn" means the average-linkage run.

| | Real groups | False groups |
|---|---|---|
| Ward groups also found by average linkage | 1 | 4 |
| Ward groups found by Ward only | 24 | 8 |
| average-linkage groups (all) | 0 real | 24 false |

- Average linkage finds no real groups on the real panel. It chains and peels off small outlying sets.
- So agreement with it is meaningless: it removes real Ward groups and keeps some false ones.
- **Lesson for the "survives changes" idea (X53):** the change must keep the method's power. Changing the feature weighting (the scale) is a fair change. Swapping in a weaker method is not.

## X55. Scale agreement on a fresh seed, and as a system label (07:25 to 07:27)
- **Label:** `find_levels(X, agree=True)` adds `agrees` to every group (it runs the other scale). Tested on digits: it restores the settings afterwards.
- **Fresh seed 8102** (different digit samples and random draws), real panel, `results/loop5/x55-*.txt`:

| Groups | Real | False |
|---|---|---|
| sd-scale groups that agree | **17** | **0** |
| sd-scale groups that do not agree | 5 | 6 |
| nn-scale groups that agree | 17 | 0 |
| nn-scale groups that do not agree | 2 | 10 |

**Confirmed on a second seed:**
- Over both seeds, 37 real and 0 false groups agree across scales.
- Of the groups that do not agree, 10 are real and 18 false (sd scale only).
- This is a development result on the seen panel; a test needs fresh data sets and the owner's pre-registered mark.

## X56. 20 Newsgroups with the soft score and both scales (Kaggle `levels-dev-news20b`, 07:20 to 07:27)
`code/system/news20_kaggle2.py`, `results/loop5/x56-news20-soft.txt`. SVD 50, seed 8950 (same sample as X42).

| Scale | 20 groups: strict | 20 groups: soft | 6 topics: strict | 6 topics: soft |
|---|---|---|---|---|
| sd | 0/20 | 1/20 (Mideast: 85% pure, 64% caught) | 0/6 | 0/6 |
| nn | 0/20 | 1/20 (Mideast 81% / 66%) | 0/6 | 1/6 (religion 88% / 50%) |

The best pure groups for each topic (purity / share caught, sd scale):

| comp | politics | rec | religion | sci |
|---|---|---|---|---|
| 0.78 / 0.32 | 0.87 / 0.22 | 0.98 / 0.30 | 0.91 / 0.38 | 1.00 / 0.09 |

**Reading (correcting X42):**
- Text groups are **either pure and small** (they catch 10 to 40% of a topic) **or big and mixed**. One X42 group described as "politics" was only 28% politics (corrected in X42).
- Even the soft score finds almost nothing.
- The system, as built, does not find topic levels in short-post text. The tree does have topical nuclei: sport, religion and Mideast are 85 to 98% pure.
- **Likely causes, to try next:**
  - (a) TF-IDF + SVD on short posts is weak: most posts are near the centre of the space.
  - (b) Many posts are off-topic or very short.
  - (c) The luck test is too strict for "tendency" structure.
- This matters before the news archive is attempted: news text is longer, but the same weakness may apply.

## X58. What agreement costs (07:28)
Seed 7940, 4 repeats, d 10, sd scale with `agree=True`.

| Case | sd-scale real groups | of which agree |
|---|---|---|
| two Gaussians 5 apart in a random direction | 8 | **8** |
| two groups 8 apart in one feature | 0 (E29) | 0 |

- Where both scales can see a level, it agrees.
- Where only one scale can see it (the E29 case: only the nn scale finds the groups, 52/72 in X46), **requiring agreement would throw the level away.**
- So agreement should be reported as **evidence**, not used as a filter: "found under one scale" means either false or visible to only one weighting. The owner's choice (e) in the summary.

## X59. Surviving the loss of half the features (07:28 to 07:29): **REJECTED as evidence**
Two random halves of the features; a full-data group "survives" if either half's tree finds it (Jaccard ≥ 0.8). Real sets with at least 6 features (wine, cancer, digits, ecoli, yeast, glass), seed 8101. `code/system/x59_feathalf.py`.

| | Survives in 0 halves | 1 half | 2 halves | Survives in at least 1 |
|---|---|---|---|---|
| real groups (17) | 7 | 9 | 1 | 10 (59%) |
| false groups (12) | 4 | 8 | 0 | **8 (67%)** |

- False groups survive feature loss as often as real ones.
- **The false groups on these sets are carried by many redundant features** (digit pixels, yeast scores), so they are not single-feature accidents.
- That fits X53: they are sensitive to how features are **weighted**, not to **which** features are present.
- **Lesson:** not every reasonable change is informative. The change must disturb what produces the false groups. For real-data false groups, that is the weighting (X53); for shape artefacts, nothing found so far.

## X60. A third weighting: rank (normal scores) scale (07:29 to 07:31)
`scale='rank'`: each feature is replaced by the normal quantile of its rank. Seed 8101. Logs `results/loop5/x60-*.txt`.

**As a primary scale:**

| Set | sd: classes, false | rank: classes, false |
|---|---|---|
| wine | 3/3, 0 | **0/3**, 0 |
| seeds | 3/3, 0 | **0/3**, 0 |
| breast cancer | 1/2, 1 | **2/2**, 0 |
| digits | 3/10, 5 | 3/10, 1 |
| yeast | 0/9, 5 | 0/9, 0 |
| others (iris, ecoli, penguins, glass) | same | same |
| **total** | **13/43, 12 false** | **8/43, 1 false** |
| one-feature controls (X46) | 6/72 | **0/72** |

- The rank scale is the most careful scale tried: 1 false group in total.
- But it loses wine and seeds entirely, and all one-feature groups. **Ranking a two-group feature makes it flat: the gap between the groups disappears**, the same cap as E29, only stronger.
- Rejected as a primary scale.

**As the "other" run for agreement** (sd-scale groups):
- groups that agree with the rank run: **14 real, 0 false**;
- groups that do not: 11 real, 12 false.

**Reading:**
- With a third, quite different weighting, **agreement again keeps no false groups.** The X53 result is not special to the nn scale. False groups on the real panel do not survive any change of weighting tried.
- The nn scale keeps more real groups in agreement (20 against 14), so it is the better partner.

## X61. One evidence count: agrees + island + replicated (07:31 to 07:32)
Real panel, seed 8101, v1.3 with `agree=True, replicate=True`. `code/system/x61_evidence.py`, `results/loop5/x61-*.txt`.

| Evidence count | Real groups | False groups | Share real |
|---|---|---|---|
| 0 | 3 | 7 | 30% |
| 1 | 7 (5 of them "agrees") | 4 | 64% |
| 2 | 7 | 1 | 88% |
| **3** | **8** | **0** | **100%** |
| any group that agrees | 20 | 0 | 100% |

**Reading:**
- The count is graded and monotone: each extra piece of evidence raises the share real.
- "Agrees" is the strongest single piece (20 real, 0 false). Island and replicated add little once agreement is known, but they **describe** the level (island or tendency; holds in fresh data).
- **Proposal for presenting results to the owner and, later, in the news archive:** each level carries its evidence (agrees / replicated / island) and a count. No hard filter; the user chooses the strictness.

## X57. 20 Newsgroups, long posts only (Kaggle `levels-dev-news20c`, 07:24 to 07:33)
- Posts of at least 100 words, up to 60 per group (about 1,200 posts).
- SVD 10 and 30, sd and nn scales. `code/system/news20_kaggle3.py`, `results/loop5/x57-news20-long.txt`. Version 1 had a label bug (the SVD size printed wrong) and was replaced before it ran; version 2 is the result.

| Run | 20 groups: strict | 20 groups: soft | 6 topics: soft | Kept groups |
|---|---|---|---|---|
| short posts, SVD 50, sd (X56) | 0/20 | 1/20 | 0/6 | 30 |
| long, SVD 10, sd | 0/20 | 2/20 | 2/6 | 16 |
| long, SVD 10, nn | 0/20 | 2/20 | 2/6 | 14 |
| long, SVD 30, sd | **1/20** | 3/20 | 1/6 | 24 |
| long, SVD 30, nn | **1/20** | **4/20** | 1/6 | 20 |

**Groups recovered (purity / share caught):**
- Mideast 96% / 83%
- cryptography 95% / 62%
- motorcycles 95% / 58%
- autos 87% / 65%
- Windows X 78% / 77%
- religion 93 to 99% / 62 to 71%
- for-sale 76% / 65%

**Reading:**
- **Longer posts help clearly**: from 1 to 4 newsgroups softly found, and topics such as religion and for-sale.
- Most of the X56 failure was short, noisy posts, not the method.
- Computers and science still do not form one topic: their newsgroups overlap in vocabulary.
- The nn scale is slightly better than sd here as well.
- **For the news archive:** use full articles, not headlines, and (a guess, untested) expect fine levels (single stories) to be easier than broad sections.

## X62. The evidence count on made-up controls (07:32 to 07:36)
Seed 7950; d 2 and 10; 3 repeats. `code/system/x62_evidence_ctl.py`, `results/loop5/x62-*.txt`.

| Evidence count | two Gaussians 5 apart: real | shapes (ring, curve, flat, flat-long): false | planted ratio 2: real | planted: "false" (sibling unions) |
|---|---|---|---|---|
| 0 | 0 | 20 | 0 | 0 |
| 1 | 0 | 23 | 0 | 0 |
| 2 | 4 | 6 | 0 | 1 |
| 3 | 8 | **1** | **47** | 8 |

**Reading:**
- On made-up data, **a count of at least 2 keeps every real group (59/59) and only 7 of 50 shape artefacts (14%)**.
- A count of 3 keeps 55 of 59 real groups and 1 shape artefact.
- Agreement alone could not remove shape cuts (X53), but **with island and replicated added, the count does**. Each piece of evidence catches a different kind of false group:

| Evidence | Catches |
|---|---|
| agreement | false groups from feature weighting (real data) |
| island and replicated | shape cuts |

- Planted sibling unions score 3. They are real structure (X7), so this is correct.
- **This is the strongest overall result of loop 5:**

| Data | Count ≥ 2 keeps: real | Count ≥ 2 keeps: false |
|---|---|---|
| real panel (X61) | 15/25 | 1/12 |
| made-up controls | 59/59 | 7/50 |

## X63. The evidence count on a fresh seed of the real panel (07:36 to 07:37)
Seed 8102 (new digit samples and random draws), `results/loop5/x63-*.txt`.

| Evidence count | Real | False |
|---|---|---|
| 0 | 5 | 4 |
| 1 | 4 | 2 |
| 2 | 8 | **0** |
| 3 | 5 | **0** |

**Confirmed:** a count of at least 2 keeps 13 of 22 real groups and **0 of 6 false**.

Over both seeds on the real panel, count ≥ 2 keeps 28/47 real and 1/18 false.

## X65. The evidence count on a third seed (07:38)
Seed 8103, real panel, `results/loop5/x65-*.txt`.

| Count | Real | False |
|---|---|---|
| 0 | 3 | 3 |
| 1 | 7 | 1 |
| 2 | 8 | 0 |
| 3 | 5 | 0 |

**Over 3 seeds, count ≥ 2: 41 of 70 real groups kept, 1 of 22 false.** The field `evidence` is now in `find_levels` (set when `agree=True, replicate=True`). It is documented in SYSTEM.md.

## X66. The evidence count for one-feature groups, and a bug found on the way (07:38 to 07:40): **BUG FIXED (E30)**
**Check:** two groups 6 or 8 apart in one feature (d 10 and 22, mixed units, 4 repeats, seed 7960), nn scale, `agree=True, replicate=True`.

- **First run:** all 24 real groups had evidence 1. Agreement is expected to fail here (the sd scale cannot see these groups, X58), **but replication also failed**.
- **Cause:** `replicate_labels` and `agree` pass on only the switches that differ from `DEFAULT`, and `scale` (and `island`, `island_test`, `veto`, `kpick`) **were not listed in DEFAULT**. So the two halves ran with the sd scale, which cannot see the groups.
- **Fix at the root:** every switch is now listed in `DEFAULT`, with its default value (`scale='sd'`, `island=True`, `island_test='onehump'`, `veto=None`, `kpick=None`), and a comment says why.
- **Regression check:** the default v1.3 run on digits gives the same groups as before.
- **After the fix:** all 24 real groups have **evidence 2 (replicated and island)**, so they survive a count ≥ 2.
- **Earlier results affected:** none. X30 and X61 to X65 used the default switches, which were passed correctly. The Kaggle run X64 also uses defaults.

Recorded as **E30** (implementation: a switch list kept in two places).

`results/loop5/x66-onefeat-evidence*.txt`.

## X67. The evidence count with the nn scale as the primary scale (07:40 to 07:41)
Real panel, seeds 8101 and 8102 together, after the E30 fix. `code/system/x67_evidence_nn.py`, `results/loop5/x67-*.txt`.

| Count | sd primary: real | sd primary: false | nn primary: real | nn primary: false |
|---|---|---|---|---|
| 0 | 8 | 11 | 3 | 7 |
| 1 | 11 | 6 | 10 | 3 |
| 2 | 15 | 1 | 9 | 3 |
| 3 | 13 | 0 | **19** | **0** |
| **≥ 2** | **28/47** | **1/18** | **28/41** | 3/13 |

**Reading:**
- The two choices are close.
- With the nn scale as primary, more real groups earn the full count of 3 (19 against 13), but count 2 is less clean (3 false).
- The scale choice does not decide the result once the evidence count is used. That makes the owner's choice (e) less critical: either scale with the evidence count gives about 28 real groups and 1 to 3 false ones over two seeds.

## X68. What the evidence filter costs in classes (07:41 to 07:42)
Seed 8101, real panel, v1.3 sd scale. Only groups with evidence ≥ 2 reported. `code/system/x68_filtered.py`, `results/loop5/x68-*.txt`.

| | Classes found | False groups |
|---|---|---|
| all kept groups (v1.3) | 13/43 | 12 |
| **evidence ≥ 2 only** | **6/43** | **1** |
| published, for reference (`ceiling.py`, same seed) | k-means + silhouette 11/43 | 18 |

**Where the classes go:**
- wine 3 → 0;
- seeds 3 → 0;
- breast cancer 1 → 0.

These are the "tendency" classes: no one-hump island (X27), and wine does not replicate at half size (X28). The groups the filter keeps are mostly **unions of classes** (penguins, digits), which count as real groups but not as single classes.

**Honest reading:**
- As a **filter**, evidence ≥ 2 is very careful: 6 classes, 1 false group. It removes 11 of 12 false groups but halves the classes found.
- As a **ranking**, it is still useful: the user sees which levels are well supported.
- **This trade (careful against complete) is the same one seen all through loop 5** (X2, X14, X26). No piece of evidence tried tonight escapes it; each just moves along the curve.
- The owner's choice: a filter, or a ranking with labels.

## X64. The evidence count on HAR, 10 people (Kaggle `levels-dev-har4`, 07:37 to 07:45)
v1.3 sd scale, `agree=True, replicate=True`. A group is real if it matches an activity or any union of activities (which includes MOVING and STILL) at Jaccard ≥ 0.8. `code/system/har_kaggle4.py`, `results/loop5/x64-har-evidence.txt`. (This was sent before the E30 and E31 fixes; it used default switches, so E30 does not apply.)

| Evidence | Real | False |
|---|---|---|
| 0 | 4 | 1 |
| 1 | 3 | 2 |
| 2 | 11 | 0 |
| 3 | 19 | 0 |
| **≥ 2** | **30/37** | **0/3** |

On a third real data set (sensor data, 561 features), groups with evidence ≥ 2 are all real.

## X69. The dip inside the evidence count, and a second bug (07:42 to 07:45): **BUG FIXED (E31)**
**Dip as the island test in the evidence count** (seed 8101, `XCFG={"island_test":"dip"}`):

| | One-hump island (X68) | Dip island |
|---|---|---|
| real panel, evidence ≥ 2: classes | 6/43 | **8/43** (wine 2/3 and seeds 1/3 come back) |
| real panel, evidence ≥ 2: false | 1 | 1 |
| shapes, evidence ≥ 2 | 7/50 | 10/54 |
| two Gaussians, evidence ≥ 2 | 12/12 | 12/12 |

**Bug found on the way:** with the dip, the **all groups** column also changed (seeds 3/3 → 1/3, yeast false 5 → 2).
- The labels (margins, stability, island, veto) drew random numbers from the same stream as the split tests below them, so **changing a label's test changed which groups were found**.
- **Fixed at the root:** each node gives its labels their own stream (`lrng`, seeded by one draw from the main stream), so the split tests see the same stream whatever labels are computed.
- **Check:** seeds and digits give identical groups with the one-hump island, the dip island, or no island label.
- **Cost:** the default results move, because the stream changed. Seeds at seed 8101 now gives 2 groups, not 3 classes; this is the known seed sensitivity (X13). The default is re-baselined in X70. X69's dip-against-one-hump comparison above was made before the fix, so it mixes the label change with stream noise. Treat it as weak evidence.

Recorded as **E31** (implementation: shared random stream between tests and labels).

## X70. Re-baseline of v1.3 after the E31 fix (07:46 to 07:57)
`score_variant.py 8101 both`, `results/loop5/x70-rebaseline.txt`.

| v1.3 | Real classes | Real false | Made-up found | Made-up false | No-group sets with a false group | Planted |
|---|---|---|---|---|---|---|
| before E31 (X45) | 13/43 | 12 | 100/108 | 141 | 22/114 | 388/470, 108 false |
| **after E31** | **11/43** | **8** | 100/108 | 149 | 22/114 | 387/470, 111 false |

- The change is within the known seed-to-seed spread (X13: ±3 classes), and comes only from the new random stream.
- Seeds is the class set that moved (3/3 → 2 groups at this seed).
- **The new numbers are the v1.3 baseline from now on.** Older loop 5 comparisons stand as made, each against its own baseline in the same run.

## X71. Dip against one-hump in the evidence count, clean comparison after E31 (07:58 to 08:02)
Real panel at seed 8101; shapes (ring, curve, flat, flat-long; d 2 and 10; 3 repeats) at seed 7950. `results/loop5/x71-*.txt`.

| Island test | All groups: classes, false | Evidence ≥ 2: classes | Evidence ≥ 2: false | Shapes with evidence ≥ 2 |
|---|---|---|---|---|
| one-hump (default) | 11/43, 8 | 6/43 | 1 | 8/56 (14%) |
| **dip** | 11/43, 8 (identical: E31 fixed) | **9/43** | **1** | 11/56 (20%) |

**Reading:**
- With the groups held fixed, the dip makes the evidence count keep 3 more classes (wine and seeds tendencies count as islands under the more powerful test) at no extra false group on real data. It lets through 3 more shape artefacts.
- **Recommended for the owner:** the dip inside the evidence count. Not switched: island against tendency is the owner's definition question (a).

## X72. X71 on a fresh seed (08:03 to 08:05)
Seed 8102, real panel, `results/loop5/x72-*.txt`.

| Island test | All groups: classes, false | Evidence ≥ 2: classes | Evidence ≥ 2: false |
|---|---|---|---|
| one-hump | 12/43, 11 | 5/43 | 0 |
| **dip** | 12/43, 11 | **8/43** | **0** |

**Confirmed:** the dip keeps 3 more classes at no extra false group.

Over two seeds, the dip evidence filter gives **17/86 classes with 1 false group**. Unfiltered v1.3 gives 23/86 classes with 19 false groups: about three quarters of the classes, for about a twentieth of the false groups.

## X73. The four reporting choices side by side (08:05 to 08:07)
Real panel, seeds 8101 + 8102 (86 classes in total). `results/loop5/x72-*`, `x73-*`.

| Choice | Classes found | False groups | Cost (system runs) |
|---|---|---|---|
| v1.3, sd scale, all groups | 23/86 | 19 | 1 |
| **nn scale, all groups** | 21/86 | **8** | 1 |
| sd scale, evidence ≥ 2 (dip island) | 17/86 | **1** | 4 |
| nn scale, evidence ≥ 2 (dip island) | 16/86 | 3 | 4 |

**Reading:**
- There are two good operating points:
  - **nn scale alone**: nearly all the classes, less than half the false groups, at no extra cost;
  - **sd scale plus evidence ≥ 2**: three quarters of the classes, about 1 false group, at 4 times the cost.
- Both are better than v1.3 as it stands. Which to use depends on how much a false level costs the user. For the news archive, where a false "story" misleads readers, the careful one is the likely choice. **The owner decides.**
- The made-up controls favour the sd scale (X45), but X47 showed that the difference there comes from rings that the sd scale hides, not from better judgement.

## X74. The "cheap" option on a third seed: **X73's claim does not hold** (08:07 to 08:08)
Seed 8103, `results/loop5/x74-*.txt`.

| Set | sd: classes, false | nn: classes, false |
|---|---|---|
| digits | 3/10, 0 | 4/10, **9** |
| penguins | 1/3, 0 | **3/3**, 0 |
| wine | 3/3, 0 | 2/3, 1 |
| seeds | 1/3, 0 | 2/3, 1 |
| yeast | 0/9, 2 | 0/9, 0 |
| others | about the same | about the same |
| **total** | **11/43, 4** | **13/43, 12** |

**Over three seeds (129 classes):**

| Scale | Classes | False groups |
|---|---|---|
| sd | 34 | 23 |
| nn | 34 | 20 |

- **The two scales are about equal.** The "nn has far fewer false groups" reading in X45, X48 and X73 came mostly from digits at seeds 8101 and 8102. Digits is volatile: each seed draws a different 60 images per digit.
- **Correction:** the "cheap operating point" in X73 is withdrawn. The careful option (evidence ≥ 2) has not yet been checked at seed 8103 in classes; the group-level check (X65) was clean: 13 of 23 real kept, 0 of 4 false.
- **Lesson:** two seeds were not enough for a claim about false-group counts, because one volatile set dominates them. Report per-set results and at least 3 seeds before a claim.

## X75. The careful option on the third seed (08:08 to 08:10)
Seed 8103, sd scale, evidence ≥ 2 with the dip island. `results/loop5/x75-*.txt`.

| | Classes | False |
|---|---|---|
| all groups | 11/43 | 4 |
| **evidence ≥ 2** | **9/43** | **0** |

**Over three seeds (129 classes):**

| | Classes | False groups |
|---|---|---|
| v1.3 unfiltered | 34/129 | 23 |
| **evidence ≥ 2 (dip island)** | **26/129** | **1** |

The careful option keeps three quarters of the classes and removes 22 of 23 false groups, on every panel seed tried. **Corrected by X77: on four fresh sets it removes only 15 of 38. The panel result does not carry over.**

## X76. The careful option on a set never used in loop 5: Dry Bean (Kaggle `levels-dev-bean`, sent 08:11; read at 09:20)
- **Data:** UCI 602, licence CC BY 4.0 (the page's licence link goes to the CC BY 4.0 legal code). 13,611 beans, 7 varieties, 16 shape features.
- **Run:** 100 beans per variety, seeds 8101 to 8103. v1.3 all groups against evidence ≥ 2 (dip island). `code/system/bean_kaggle.py`.
- **Purpose:** an out-of-panel check of X75. It is still development: no lock and no agreed mark.

**Result** (`results/loop5/x76-bean.txt`):

| Seed | All groups: classes, false | Evidence ≥ 2: classes, false |
|---|---|---|
| 8101 | 2/7, 2 | 1/7, 0 |
| 8102 | 3/7, 0 | 1/7, 0 |
| 8103 | 1/7, 0 | 1/7, 0 |
| **total** | **6/21, 2** | **3/21, 0** |

- The same direction as on the panel: the careful option removes the false groups (2 → 0) and keeps fewer classes (half here, against three quarters on the panel).
- Dry Bean is hard for the system unfiltered too (6 of 21): the varieties overlap in shape, much like "tendencies".
- Which class is the one kept on every seed was not printed (to check next time).
- **Note:** the laptop slept between 08:12 and 09:20, and the local status checks failed on a network error meanwhile. The Kaggle run itself completed normally. The loop closed at 09:20 instead of 08:35.

## Loop 5 continued (owner: "continue the loop", 09:30). No end time given; the loop runs until the owner stops it.

## X78. Evidence and cross-branch transfer together (penguins by sex, 09:34 to 09:35)
Seeds 8101 to 8103. Within each sex: v1.3 with `agree=True, replicate=True, island_test='dip'`; then mutual `transfer()` between the sexes. `results/loop5/x78-penguins-evidence-transfer.txt`.

| Level (both sexes) | Evidence, males | Evidence, females | Transfers |
|---|---|---|---|
| Gentoo | 3, 3, 3 | 3, 3, 3 | all 6 directions |
| Adelie + Chinstrap (the union) | 3, 3, 3 | 3, 3, 3 | all |
| Adelie alone | 3, 3, 3 | 2, 1, 2 | all |
| Chinstrap alone | 3, 2, 3 | 2, 1, 1 | all |

**All 24 group-direction pairs transfer** (4 levels × 2 directions × 3 seeds).

**Reading:**
- The female Chinstrap group (29 birds) is small, so it often fails to replicate in halves of about 14, and its evidence drops to 1.
- Yet it transfers to the males every time. **Transfer across branches is a fourth piece of evidence, and it does not need large groups.** It rescues exactly the levels that the replication test misses for lack of data.
- **Candidate:** when branches exist, add "transfers" to the evidence count. That is the core question (levels shared across branches) used as evidence. To be checked on data with false groups (HAR, X64 has them) before it is believed.

## X77. The careful option on four more sets never used in loop 5: **IT DOES NOT HOLD** (Kaggle `levels-dev-outpanel`, 09:34 to 09:50)
- **Data:** Raisin (UCI 850), Rice (545), Pen digits (81) and Vehicle silhouettes (149). All CC BY 4.0, from each page's licence link.
- **Run:** seeds 8101 to 8103; v1.3 with `agree=True, replicate=True, island_test='dip'`. `code/system/outpanel_kaggle.py`, `results/loop5/x77-outpanel.txt`.

| Set (classes) | All groups: classes, false (3 seeds) | Evidence ≥ 2: classes, false | What the kept groups are |
|---|---|---|---|
| Raisin (2) | 0/6, 0 | 0/6, 0 | nothing found |
| Rice (2) | 1/6, 5 | 1/6, 5 | two groups per seed, **80 to 97% one variety**, but short of Jaccard 0.8 |
| Pen digits (10) | 4/30, 17 | 3/30, 10 | some pure digits (4, 5, 6 at 88 to 98%); several mixed groups (13 to 45% one digit) |
| Vehicle (4) | 0/12, 16 | 0/12, 8 | mixed groups (35 to 40% one class); saab and opel cars are known to be hard to tell apart |
| **total** | **5/54, 38** | **4/54, 23** | |

**Reading (this corrects X61 to X75):**
1. **On fresh sets, evidence ≥ 2 removes 15 of 38 false groups, not 22 of 23.** The panel result was real for the panel, but it does not carry over. The panel was used to develop the evidence count, so this is exactly the overfitting that "tune on seen data, report on unseen data" exists to catch.
2. **The false groups here are of a different kind.** On the panel they came from feature weighting (removed by agreement). Here they are **stable but impure groups**: real tendencies (rice varieties at 85 to 97%) or mixed groups that every scale, half and test finds again. Evidence measures **whether a group is stable**, not whether it matches a label, and these groups are stable.
3. So part of the "false" count is the **strict scoring**, not the method: rice groups at 90% purity are close to the classes. A soft score would count some of them (X51), and it is the owner's call which is right.
4. **The honest summary of loop 5's main result:** the evidence count reliably ranks a level's **stability**. Whether stable means "matches a known class" depends on the data. On 4 of 5 fresh sets, the classes are not where the stable groups are.

## X79. Transfer as evidence on HAR (Kaggle `levels-dev-har5`, 09:50 to 10:05)
- **Data:** 10 people.
- **Run:** v1.3 with `agree=True, replicate=True, island_test='dip'`. A group "transfers" if it transfers mutually to at least 5 of the other 9 people. Real = matches any union of activities.
- `code/system/har_kaggle5.py`, `results/loop5/x79-har-transfer.txt`.

| Evidence | Real, transfers | Real, does not | False, transfers | False, does not |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 1 |
| 1 | 0 | 5 | 0 | 2 |
| 2 | 6 | 10 | 0 | **2** |
| 3 | 17 | 1 | 0 | 0 |
| **total** | **23** | 16 | **0** | 5 |

**Reading:**
- **No false group transfers** (0 of 5), while 23 of 39 real groups do. As in X78, transfer is the cleanest single signal seen on branch data.
- It also catches the 2 false groups that reach evidence 2.
- Its cost: 16 real groups are found in fewer than half the people (the person-specific fine level, X37).
- This is the core question working as a filter: **a level that holds across branches is real; a group found in one branch only may be real but local.**
- **Caution after X77:** 5 false groups is a small number, and HAR was used earlier in the loop (X34, X37, X52, X64). A fresh branch data set is needed before this is believed.

## X80. The four fresh sets rescored softly (Kaggle `levels-dev-outpanel2`, 10:05 to 10:15)
Same runs as X77 (identical groups), also scored with the soft score (≥ 70% pure and ≥ 50% caught) and the purity of every group. `results/loop5/x80-outpanel-soft.txt`.

| Set | Strict, all groups | **Soft, all groups** | Soft, evidence ≥ 2 |
|---|---|---|---|
| Raisin | 0/6 | 0/6 | 0/6 |
| Rice | 1/6 | **6/6** | **6/6** |
| Pen digits | 4/30 | 6/30 | 5/30 |
| Vehicle | 0/12 | 0/12 | 0/12 |
| **total** | **5/54** | **12/54** | **11/54** |

Of the 48 groups found, 11 are at least 80% one class.

**Reading:**
- **Rice is solved under the soft score**: both varieties on every seed, 80 to 97% pure. Its "false" groups in X77 were the strict rule's doing.
- Raisin and Vehicle are not found by any score: the method finds nothing (Raisin) or mixed groups (Vehicle).
- On pen digits, most groups are mixtures of digits.
- **So X77's verdict stands with a qualification.** About a third of the fresh-set "false" groups are near-class tendencies; the rest are true failures: mixed groups that are stable all the same.
- The evidence count barely changes soft results (12 → 11). On fresh data it does not separate good from bad groups.

## X81. Transfer as evidence on a fresh branch data set: Daily and Sports Activities (prediction written 10:06, before the run)
- **Data:** UCI 256, licence CC BY 4.0 (from the page's licence link). 8 people, 19 activities, 60 five-second segments per person and activity.
- **Features:** mean and sd of each of 45 sensor channels (90 features). 30 segments per activity per person (570 items per person).
- **Run:** v1.3 with `agree=True, replicate=True, island_test='dip'` inside each person. A group "transfers" if it transfers mutually to at least 4 of the other 7 people.
- **Real** = Jaccard ≥ 0.8 with an activity, or with a union of activities each at least 80% inside it (as `union_score`, under 90% of items).

**Predictions, fixed before the run** (development, not a locked test):

| | Prediction |
|---|---|
| P1 | Of the false groups, at most 20% transfer |
| P2 | Of the real groups, at least 40% transfer |
| P3 | Among transferring groups, at least 80% are real |
| P4 | Evidence ≥ 2 alone has a higher false share than "transfers" alone |

If P1 or P3 fails, transfer is not a reliable filter, and X78/X79 were data-specific.

**X81 result (Kaggle `levels-dev-dsa`, 10:16 to 10:24): INVALID, predictions not judged.**
- 5 of the 8 people gave **0 groups**; the other three gave 25 to 34.
- With 5 empty people, no group can transfer to 4 of the other 7, so P1 to P4 cannot be judged.
- Zero groups for 19 activities, including running against sitting, is a failure of the run or the method, not "no structure".
- Of the 121 groups found, 83 are real and 7 false (evidence ≥ 2: 54 real, 2 false). Those numbers are not the test.
- Diagnosis follows in X82. The predictions stay as written and will be judged on the corrected run.

## X82. Why DSA people gave 0 groups: E29 on fresh real data (Kaggle `levels-dev-dsadiag`, 10:24 to 10:31)
`code/system/dsa_diag.py`, `results/loop5/x82-dsa-diag.txt`. Persons 1 and 2 (0 groups in X81) and person 3 (31 groups).

| Person | sd scale (default) | **nn scale** | rank scale | node directions only | no directions |
|---|---|---|---|---|---|
| 1 | **0** | **29** (sizes 180, 60, 30, 30, 120, ...) | 28 | 0 | 0 |
| 2 | **0** | **34** (180, 120, 30, 90, ...) | 0 | 0 | 0 |
| 3 | 29 | 35 | 10 | 33 | 33 |

**Reading:**
- The default sd scale fails on 2 of these 3 people. The nearest-neighbour scale finds groups in all of them, with sizes in **multiples of 30**, the number of segments per activity: these are activities and unions of activities.
- The data has no missing values, and outliers are moderate (largest |z| 9 to 17).
- **This is E29 (X43) on fresh real data.** A few features (for example the sd of a sensor during running) separate activities strongly, and dividing by their sd caps that separation.
- **Strongest evidence yet that the nn scale should be the default.** It was weak on the panel (X74: equal over 3 seeds), but decisive here.

**Deviation, stated openly:** X81 is re-run with `scale='nn'` (X81b). This is a fix for a diagnosed failure, chosen after seeing the invalid run, not after seeing the transfer results. The predictions P1 to P4 are unchanged.

## X81b. Transfer as evidence on DSA with the nn scale: **ALL FOUR PREDICTIONS PASS** (Kaggle `levels-dev-dsa2`, 10:32 to 10:44)
- **Run:** same script as X81, but with `scale='nn'` (the X82 fix). `code/system/dsa_kaggle2.py`, `results/loop5/x81b-dsa-nn.txt`.
- **Groups per person:** 40, 12, 35, 33, 34, 40, 15, **0** (person 8 still empty; not diagnosed).

| Evidence | Real, transfers | Real, does not | False, transfers | False, does not |
|---|---|---|---|---|
| 0 | 1 | 3 | 0 | 3 |
| 1 | 25 | 49 | 0 | 19 |
| 2 | 37 | 29 | 0 | 4 |
| 3 | 14 | 25 | 0 | 0 |
| **total** | **77** | 106 | **0** | 26 |

**Predictions, written at 10:06 before any run:**

| | Prediction | Result | Verdict |
|---|---|---|---|
| P1 | at most 20% of false groups transfer | 0 of 26 (0%) | **pass** |
| P2 | at least 40% of real groups transfer | 77 of 183 (42%) | **pass, narrowly** |
| P3 | at least 80% of transferring groups are real | 77 of 77 (100%) | **pass** |
| P4 | evidence ≥ 2 has a higher false share than transfer | 4/109 (3.7%) against 0/77 (0%) | **pass** |

**Reading:**
- **First fresh-data result of loop 5 that held as predicted.** Across HAR (X79) and DSA (X81b), **0 of 31 false groups transferred**, against 100 of 222 real groups.
- **This is the core question working:** a level found in one branch and found again in most other branches is real. It is stronger than any single-branch evidence.
- **Its cost:** more than half of the real groups are person-specific and do not transfer. Transfer finds *shared* levels, which is what the core question asks for, not all levels.
- **Caveats:**
  - Development, not a locked test; the scale fix was chosen after the invalid X81 (stated in X82).
  - Person 8 gave 0 groups even with nn.
  - Both data sets are activity data with people as branches. A different kind of branch (sites, years, sources) is still needed.

## X83. Transfer across TIME: Gas Sensor Array Drift (predictions written 10:45, before the run)
- **Data:** UCI 224, 6 gases, 16 sensors (128 features), 10 batches recorded from 2007 to 2011. The sensors drift, so the same gas looks different in later batches.
- **Licence:** the page's licence link is CC BY 4.0, but its summary text says "excludes commercial use". The two disagree; our use is non-commercial student research, so either reading allows it.
- **Branches:** the 10 batches. Up to 50 items per gas per batch (some batches lack some gases).
- **Run:** v1.3 with nn scale, `agree=True, replicate=True, island_test='dip'`. A group "transfers" if it transfers mutually to at least 5 of the other 9 batches. "Real" as in X81.

**Predictions** (the same P1 to P4 as X81, so the result is comparable):

| | Prediction |
|---|---|
| P1 | at most 20% of false groups transfer |
| P2 | at least 40% of real groups transfer |
| P3 | at least 80% of transferring groups are real |
| P4 | evidence ≥ 2 has a higher false share than transfer |

**Expected risk, stated now:** drift is the known difficulty of this data, so P2 may fail. Real gas groups may not look alike enough across years to transfer. That would be a true limit: **levels shared across branches can only be seen if the branches are measured on the same scale.**

**X83 result (Kaggle `levels-dev-gas`, 10:45 to 10:52): P2 FAILS. Within single batches the method also fails, so this is mostly not a test of transfer.** `results/loop5/x83-gas.txt`.
- **Groups per batch:** 10, 7, **0**, 4, **0**, **0**, 4, **0**, 18, 2. Of 45 groups, only 12 are real (a gas or a union of gases). Four batches give nothing.

| Evidence | Real, transfers | Real, does not | False, transfers | False, does not |
|---|---|---|---|---|
| 0 | 0 | 1 | 0 | 6 |
| 1 | 0 | 3 | 0 | 17 |
| 2 | 0 | 4 | 0 | 8 |
| 3 | 0 | 4 | 0 | 2 |
| **total** | **0** | 12 | **0** | 33 |

| | Prediction | Result | Verdict |
|---|---|---|---|
| P1 | at most 20% of false groups transfer | 0 of 33 | pass |
| P2 | at least 40% of real groups transfer | **0 of 12** | **FAIL** |
| P3 | at least 80% of transferring groups are real | no group transfers | cannot be judged (counted as not passed) |
| P4 | evidence ≥ 2 has a higher false share than transfer | 10/18 against nothing | cannot be judged |

**Reading:**
1. **The first failure is inside the branches, before any transfer.**
   - Within a batch, 33 of 45 groups are false, and 4 batches give no groups.
   - A likely cause, not yet tested: each gas is measured at many concentrations (5 to 1000 ppmv), and concentration changes the sensor response more than the gas does. The strongest structure inside a batch is then "how much", not "which gas".
   - That is a different level from the one the labels name: **a real level that the labels do not record** (as the "moving / still" level on HAR, but here not checked).
2. **Transfer stays safe:** no false group transferred (0 of 33). Across HAR, DSA and gas, **0 of 64 false groups have transferred.**
3. **Its recall fails here:** no real group transferred either. Drift was the risk named before the run, and it cannot be told apart from cause 1 in this run.
4. **Honest summary:** transfer has never let a false group through (0/64 on 3 data sets), but it finds shared levels only when each branch's levels are found well and the branches are on the same scale.
5. **Next:**
   - (X84) Check the concentration explanation: inside batch 10, compare the groups with concentration bands.
   - Then try a per-batch correction for drift (centring each batch, the crossed rule from X35).

## X84. Gas or concentration? **Cannot be run** (10:58 to 11:03)
- **Version 1 crashed:** the parser expected "gas;concentration" in every row.
- **Version 2 showed why:** in all 10 batch files the first field is the gas label only. These files carry **no concentration** (0 of 13,910 rows have one), although the data page describes concentrations of 5 to 1000 ppmv.
- So the X83 explanation (concentration bands rather than gases) cannot be tested on this data. It stays a guess and is **not counted as a finding**.
- **Lesson:** I wrote the explanation into the log before checking the data could support it. In future: check that the needed field exists before naming a cause.
- X85 (drift correction) is re-sent alone.

## Research catch-up (11:00 to 11:06): the transfer test is known, and the literature version fixes our gas failure
The owner asked at 11:00 why there had been no research recently. They were right: X77 to X85 were experiments without a literature check, against the research-first rule. Card written: [C9-cross-branch-transfer](component-research/C9-cross-branch-transfer.md).

**What it found:**
- **Our transfer test is prior work:** Kapp & Tibshirani (2007), "Are clusters found in one dataset present in another dataset?", with the **in-group proportion (IGP)**.
  - Read from the abstract and the authors' R package manual; the paper itself is not licensed to us.
  - It classifies the new data with the old clusters and needs no clustering of the new data.
  - It gives each cluster a **p-value** against a luck model.
- **That fixes the X83 failure mode:** our test needs every branch to find its own levels, and 4 gas batches found none.
- **Candidate E32:** `transfer()` always scales by the sd, even when the levels were found with the nn scale (DSA, gas). By X82, the sd scale hides one-feature structure.
- **Next:**
  - X86 checks E32;
  - X87 builds an IGP-style transfer with a luck model, scored against the same P1 to P4, written before the run.

## X85. Gas: rank each sensor within its batch (drift correction) — **REJECTED** (Kaggle, 11:06 to 11:13)
- **Groups per batch:** 0, 0, 4, 12, 0, 10, 12, 10, 14, 0.
- **Quality:** 13 of 62 groups real (X83: 12 of 45), still **no group transfers**. Removing each sensor's monotone drift per batch does not help.
- **The real limit is inside the batches:** the system cannot find the gases within one batch. Transfer is not the first problem here.
- `results/loop5/x85-x86-gas.txt`.

## X86. E32: transfer with the nn scale instead of sd (same run)
- **Result:** identical tally on gas, because nothing transfers with either scale. **Inconclusive.**
- **Option added:** `transfer(..., scale=)`, default 'sd', unchanged. Smoke test on penguins: all 4 levels transfer under sd, nn and rank.
- **Still to test:** E32 needs a data set where transfer works (DSA) before anything is concluded.

## X87. In-group proportion transfer (after Kapp & Tibshirani 2007, card C9): predictions written 11:14, before the run
**Built:** `levels_v1.igp_transfer(XA, RA, XB, scale, B=99)`.
- Branch B does **not** find its own groups. B items take the group of their nearest A item.
- IGP = the share of those items whose nearest B neighbour is also in the group.
- p-value against B replaced by Gaussian data with B's mean and covariance (99 draws). A group holds if p < 0.05 and it has ≥ 5 items in B.

**Smoke test (penguins):** all 4 male levels hold in females (IGP 0.93 to 1.0, p ≤ 0.02). None hold when the female branch is replaced by Gaussian data.

**Run:** DSA (8 people) and gas (10 batches), nn scale, the same sampling and seeds as X81b and X83, so the groups are identical. A group "transfers" if it holds in at least half of the other branches. Also a **null control**: for each branch, how many of its groups "hold" in a Gaussian branch.

**Honest status:** both data sets were seen today (X81b, X83). This compares two transfer tests on the same groups; it is not a fresh-data test.

**Predictions:**

| | Prediction |
|---|---|
| P1 | at most 20% of false groups transfer (DSA and gas pooled) |
| P2 | DSA: at least 40% of real groups transfer (mutual transfer: 42%) |
| P3 | at least 80% of transferring groups are real (pooled) |
| P5 | gas: at least 25% of real groups transfer (mutual transfer: 0 of 12) |
| P6 | null control: at most 10% of groups hold in a Gaussian branch |

**X87 result (Kaggle `levels-dev-igp`, 11:14 to 11:37): P1 FAILS. The in-group proportion lets most false groups through.** `results/loop5/x87-igp.txt`. Groups are identical to X81b and X83.

| | DSA real | DSA false | Gas real | Gas false |
|---|---|---|---|---|
| groups | 183 | 26 | 12 | 33 |
| transfer by IGP (≥ half the other branches) | **163 (89%)** | **18 (69%)** | 8 (67%) | **21 (64%)** |
| mutual transfer, nn scale (X86 setting) | 62 (34%) | 0 | 0 | 0 |
| null control: holds in a Gaussian branch | 0 of 209 | | 0 of 45 | |

| | Prediction | Verdict |
|---|---|---|
| P1 | at most 20% of false groups transfer | **FAIL**: 39 of 59 (66%) |
| P2 | DSA: at least 40% of real groups transfer | pass (89%) |
| P3 | at least 80% of transferring groups are real | pass, narrowly (171 of 210, 81%) |
| P5 | gas: at least 25% of real groups transfer | pass (8 of 12) |
| P6 | at most 10% hold in a Gaussian branch | pass (0 of 254) |

**Traced to my adaptation of the luck model, not the paper (card C9):**
- I replaced **branch B's data** by Gaussian data. That asks "does B have *any* structure where A's group falls?", and in real branches it almost always does: 0 of 254 hold in a Gaussian branch, yet 66% of false groups hold in a real one.
- **Kapp & Tibshirani keep B's data** and permute the *centroids* within B's principal-component box. Their luck model asks "would a *random* group of the same kind hold together this well in this same B?"
- A false group, such as half of one activity, is a region of B. A random region of B holds together almost as well, so it should fail under their luck model but passes under mine.

**Side result, E32 confirmed:** with the nn scale, mutual transfer keeps 62 of 183 real DSA groups, against 77 with the sd scale (X81b). Both let 0 false groups through. So the sd scale in `transfer()` was not hurting; it was slightly better here. **E32 closed: not an error.**

**Next (X87b):** the luck model as in the paper. Keep B; draw random "groups" in B of the same size, each the m B items nearest a random point in B's principal-component box; p = the share of random groups whose IGP is at least the real one.

## X87b. IGP with the paper's kind of luck model (keep B; random regions of B): **REJECTED at the smoke test** (11:38 to 11:40)
- **Built:** `igp_transfer(..., null='region')`. A random group = the m B items nearest a random point in B's principal-component box.
- **Penguins smoke test, males → females, with a planted false group** (the male Adelie split in half along feature 1):

| Group | IGP | p, Gaussian luck (X87) | p, region luck (X87b) |
|---|---|---|---|
| Gentoo (61) | 1.00 | 0.02 | **0.12** |
| Adelie (107) | 1.00 | 0.02 | **0.08** |
| Chinstrap (34) | 0.93 | 0.02 | **0.31** |
| Adelie (73) | 1.00 | 0.01 | **0.11** |
| **planted false: half of Adelie (34)** | 0.80 | 0.39 | 0.84 |

**Reading:**
- The region luck model rejects the false half (good), but **it also fails all four real levels.**
- With only 3 species in B, a random region often lands on a whole species and is just as tight (IGP 1.0).
- **The IGP saturates at 1 for any tight group**, so it cannot tell "this group" from "some group".
- The paper's version classifies **all** of B against a full set of centroids, so random centroids cut the real clusters. A single-region version does not. **Nested groups do not fit the IGP as the paper defines it.**
- **Conclusion on X87/X87b:**
  - the IGP is a **lenient** test (it finds 89% of real levels, but also 66% of false ones);
  - mutual transfer is a **strict** test (0 false in 59, about 40% of real levels).
- **Proposal for the owner, matching decision (d):** report both as two tiers of "holds across branches", not one filter. Not built further.
- No Kaggle run: it failed on the easiest case.

## X88. Hennig–Lin luck model: one-hump margins (card C10). Predictions written 11:16, before the run
**Built:** `null='unicopula'`.
- A Gaussian copula with the data's rank correlation.
- Each continuous margin is a KDE widened until it has one hump; discrete margins are kept.
- Checked: a two-humped feature comes out one-humped; lognormal skew is partly kept (mean minus median 0.35 against 0.53 in the data).

**Controls:** `x88_null_ctl.py`, 3 repeats × d = 2 and 10, the default luck model (`auto`, Gaussian here) against `unicopula`.

| Family | What it is | Truth |
|---|---|---|
| skew | one lognormal population, 240 items | no groups |
| shapes | ring, curve, flat, flat-long (`data.empty`) | no groups |
| gauss | two Gaussian groups, 5 apart (`V.two`) | 2 groups |
| onefeat | two groups 6 noise units apart in feature 1 only, nn scale | 2 groups |

**Predictions:**

| | Prediction |
|---|---|
| Q1 | skew: false groups fall by at least half against the Gaussian luck model |
| Q2 | shapes: false groups do not rise |
| Q3 | gauss: real groups found stay within 1 of the default |
| Q4 | onefeat: real groups found stay within 1 of the default (the gap shows in one margin, which the one-hump smoothing must not copy) |

If Q3 or Q4 fails, the new luck model is too conservative, as `copula_luck` is on one-feature groups.

**X88 result (11:16 to 11:25):** `results/loop5/x88-*.txt`.

| Family / set | Default (Gaussian) luck | One-hump copula luck |
|---|---|---|
| skew (no groups) | 0 false | 0 false |
| **shapes (no groups)** | **40 false** | **12 false** |
| gauss (2 groups) | 10 real, 2 false | 10 real, 2 false |
| onefeat (2 groups, nn scale) | 12 real | 12 real |
| **real panel, seed 8101 (9 sets)** | **11/43 classes, 27 real, 8 false** | **7/43 classes, 16 real, 3 false** |
| of which digits | 3/10, 4 false | **0/10**, 0 false |
| of which wine | 3/3 | **1/3** |

| | Prediction | Verdict |
|---|---|---|
| Q1 | skew: false groups halve | **cannot be judged**: the Gaussian luck model already gave 0 on lognormal data |
| Q2 | shapes: false groups do not rise | **pass**, with a 70% drop (40 → 12) |
| Q3 | gauss: real groups within 1 | **pass** (identical) |
| Q4 | onefeat: real groups within 1 | **pass** (identical) |

**But on real data it is too conservative:** it loses 4 of 11 classes (wine, digits) to remove 5 of 8 false groups. Hennig & Lin report the same direction: their better luck model weakened the evidence (§3.7).

**Traced to a component (my adaptation, not the paper):**
- Widening a KDE's bandwidth h adds h² to the margin's variance.
- When a feature has two humps (the wine and digits classes), h must grow a lot before one hump remains, so the luck model becomes **much wider than the data**. A real split then looks ordinary.
- The paper's data (incomes, savings) had skewed margins, not two-humped ones, so they did not meet this.
- **X88b:** after smoothing, rescale each luck margin to the data's own mean and sd. Shape stays one-humped, spread matches.

## X88b. One-hump copula luck with the margins rescaled to the data's sd: predictions written 11:22, before the run
`null='unicopula', null_rescale=True` (variant `unicopula_rs`).

| | Prediction |
|---|---|
| R1 | shapes: at most 20 false (still at least half below the Gaussian luck model's 40) |
| R2 | gauss and onefeat: real groups within 1 of the default |
| R3 | real panel, seed 8101: at least 10/43 classes and at most 5 false (default 11/43, 8 false) |

**X88b result (11:22 to 11:25): REJECTED.** `results/loop5/x88b-*.txt`.

| | Default | One-hump (X88) | One-hump, rescaled (X88b) |
|---|---|---|---|
| shapes, false | 40 | 12 | **24** |
| gauss / onefeat, real | 10 / 12 | 10 / 12 | 10 / 12 |
| panel: classes | 11/43 | 7/43 | 10/43 |
| panel: false | 8 | 3 | **12** |

| | Prediction | Verdict |
|---|---|---|
| R1 | shapes ≤ 20 false | **fail** (24) |
| R2 | real groups within 1 | pass |
| R3 | ≥ 10/43 classes and ≤ 5 false | **fail** (10/43, but 12 false) |

**Reading:**
- Rescaling gives back the classes (wine, seeds 3/3) but also the false groups, now more than the default (glass, yeast, digits).
- **The variance inflation was not a bug: it was what made the luck model strict.** No setting of this one component gives both the X88 false-group drop and the default's classes.
- **Kept as an option, not a default:** `null='unicopula'` (the strict version, X88) is the most conservative luck model tested. On made-up shapes it cuts false groups 70%. On real data it keeps 7 of 11 classes, with 3 false.
- **Next idea, not yet run (X89):** report "passes the strict one-hump luck model" as a **label** (like `margins`), not as the gate. That fits decision (d): the evidence is shown, the user picks the strictness.

## X90. The missing baseline: spectral clustering on a kNN graph (card C11). Predictions written 11:33, before the run
Prompted by the owner's question (11:30) on how we differ from kNN-based clustering. `code/system/x90_spectral.py`.

| | Prediction |
|---|---|
| S1 | Real panel, seed 8101: spectral (eigengap k) finds **fewer** classes than ours (13 in X19), with **more** false groups (9 in X19) |
| S2 | One Gaussian (d = 2 and 10, 3 repeats): the eigengap picks k > 1 in at least half the cases (it has no luck model) |
| S3 | Ring: spectral keeps the ring whole (k = 1) more often than ours does |
| S4 | Spectral told the true k beats ours on classes (an upper bound with oracle knowledge) |

If S1 fails, a kNN-graph method beats ours on real data and our "calibration" claim needs rethinking.

**X90 result (11:33 to 11:37):** `results/loop5/x90-*.txt`.

**Real panel, seed 8101 (classes found / 43, false groups):**

| Set | Spectral, 10-NN, eigengap k | Spectral, log n NN | Spectral, **true k** (oracle) | **Ours v1.3** |
|---|---|---|---|---|
| iris | 0, 9 | 0, 9 | 1, 2 | 1, 0 |
| wine | 3, 0 | 3, 0 | 3, 0 | 3, 0 |
| cancer | 2, 0 | 2, 0 | 2, 0 | 1, 1 |
| digits | 4, 4 | 5, 7 | 5, 5 | 3, 4 |
| penguins | 0, 9 | 0, 7 | 3, 0 | 1, 0 |
| seeds | 2, 1 | 0, 12 | 2, 1 | 1, 0 |
| glass | 0, 10 | 0, 12 | 0, 5 | 0, 1 |
| ecoli | 1, 0 | 1, 7 | 1, 4 | 1, 0 |
| yeast | 0, 2 | 0, 3 | 0, 9 | 0, 2 |
| **total** | **12, 35** | 11, 57 | **17, 26** | **11, 8** |

**Made-up (3 repeats × d = 2 and 10):**

| Data | Spectral eigengap k | Ours |
|---|---|---|
| one Gaussian | d = 2: k = 10, 8, 11; d = 10: k = 1, 1, 1 | **0 groups in 6/6** |
| ring (no groups) | d = 2: k = 12, 10, 11; d = 10: k = 1, 1, 1 | d = 2: 8 groups each; d = 10: 2, 0, 0 |
| two Gaussians | d = 2: k = 10, 4, 11; d = 10: k = 2, 2, 2 | **2 groups in 6/6** |

| | Prediction | Verdict |
|---|---|---|
| S1 | spectral fewer classes **and** more false | **fail as written**: classes 12 against our 11 (one more); false 35 against 8 (four times as many) |
| S2 | one Gaussian: k > 1 in at least half | **pass** (3 of 6; ours 0 of 6) |
| S3 | ring: spectral keeps it whole more often than ours | **pass** (3 of 6 against our 2 of 6) |
| S4 | spectral with the true k beats ours on classes | **pass** (17 against 11) |

**Reading, for the owner's question:**
1. **Same class count, very different honesty.**
   - On real data the strongest kNN-graph method finds about as many classes as ours (12 against 11).
   - **It reports four times as many false groups (35 against 8).** The eigengap often picks 9 to 12 groups where there are 3 (iris, penguins, glass).
   - This is the difference in one number: **ours tests whether a split is real; the graph method has no such test.**
2. **In 2 features the eigengap fails completely** (8 to 12 "groups" in one Gaussian). In 10 features it behaves well, even on the ring. Ours behaves the same in both.
3. **Where kNN-graph methods are better:** given the true number of groups, spectral finds 17 classes against our 11.
   - Penguins 3/3 against 1/3 is the clearest case. It suggests the **graph's grouping is often better than Ward's**, and only the choice of how many groups is weak.
   - **Idea (X91):** our luck test on top of a kNN-graph split, instead of a Ward split. Spectral's grouping power with our calibration. This needs a research check first (is there a significance test for graph cuts?).
4. **Honest correction:** our baseline here is 11 classes, not the 13 of X19. X19 used the pre-E31 code, and the default was re-baselined at X70.

## X91. Our luck test on spectral (kNN-graph) splits (card C12). Predictions written 11:40, before the run
`code/system/x91_spectral_shc.py`:
- top-down splitting;
- each node split in 2 by spectral clustering (10-NN graph);
- statistic CI = within SS / total SS;
- the same spectral split on 30 Gaussian luck draws with the node's eigenvalues;
- Meinshausen bar, minimum node size 10, all features (no noise-edge directions).

Compared with ours (v1.3) and spectral with eigengap k (X90), on the 9-set panel (seed 8101) and made-up data (one Gaussian, ring, two Gaussians).

| | Prediction |
|---|---|
| T1 | One Gaussian: 0 groups in at least 5 of 6 cases (the luck test keeps its calibration with any split rule) |
| T2 | Panel: false groups at most 15 (between ours, 8, and spectral eigengap, 35) |
| T3 | Panel: classes at least 12 (at least as many as ours, 11) |
| T4 | Ring: fewer groups than ours (8 per 2-D ring) |

If T1 fails, the luck test is not robust to the split rule. If T3 fails, the graph's better grouping (X90 true-k: 17) does not survive being tested.

**X91 result (11:40 to 11:43):** `results/loop5/x91-*.txt`.

| Set | Spectral + luck test | Ours v1.3 (X90) | Spectral, eigengap (X90) |
|---|---|---|---|
| iris | 1, 0 | 1, 0 | 0, 9 |
| wine | **0**, 0 | 3, 0 | 3, 0 |
| cancer | **2**, 0 | 1, 1 | 2, 0 |
| digits | **0**, 0 | 3, 4 | 4, 4 |
| penguins | 1, 0 | 1, 0 | 0, 9 |
| seeds | 1, 0 | 1, 0 | 2, 1 |
| glass | **1**, 0 | 0, 1 | 0, 10 |
| ecoli | 1, 0 | 1, 0 | 1, 0 |
| yeast | 0, 0 | 0, 2 | 0, 2 |
| **total (classes / 43, false)** | **7, 0** | 11, 8 | 12, 35 |

| Made-up | Spectral + luck test | Ours |
|---|---|---|
| one Gaussian | **0 groups in 6/6** | 0 in 6/6 |
| ring, 2-D | 2 groups each | 8 each |
| ring, 10-D | 0 each | 2, 0, 0 |
| two Gaussians | 2 groups in 6/6 | 2 in 6/6 |

| | Prediction | Verdict |
|---|---|---|
| T1 | one Gaussian: 0 groups in ≥ 5 of 6 | **pass** (6/6) |
| T2 | panel false ≤ 15 | **pass, strongly: 0 false groups on all 9 real sets**, the first time any variant has had none |
| T3 | panel classes ≥ 12 | **FAIL** (7) |
| T4 | ring: fewer groups than ours | **pass** (2 against 8 in 2-D) |

**Reading:**
1. **The luck test kept its calibration under a completely different split rule.** No groups in noise, and no false groups on real data. That supports the luck model as the part that makes the system honest, separate from Ward.
2. **But it is too strict to be useful alone:** 7 classes, wine 0/3, digits 0/10.
   - **Likely cause, a mismatch inside my design:** the split is chosen by the graph's cut, but tested by CI (within/total sum of squares), a k-means quantity.
   - Spectral does not minimise CI, so its real splits look ordinary by CI. Gao et al.'s point is the reverse risk; this is a loss of power.
   - **X91b:** test with the graph's own quantity, the second-smallest eigenvalue λ2 of the normalised Laplacian (small means a clean cut).
3. **Shapes improve:** the 2-D ring gives 2 groups instead of 8. The graph follows the ring, so only one cut is significant.

## X91b. Spectral splits tested by λ2 (the graph's own cut quality). Predictions written 11:42, before the run
Same as X91, but the statistic is λ2 of the node's 10-NN graph normalised Laplacian, on the real node and on each luck draw. p = share of luck draws with λ2 at most the real one.

| | Prediction |
|---|---|
| U1 | one Gaussian: 0 groups in ≥ 5 of 6 |
| U2 | panel: classes ≥ 10 |
| U3 | panel: false ≤ 5 |

**X91b result (11:42 to 11:45): REJECTED.** `results/loop5/x91b-*.txt`. Yeast was still running at 11:45; no method finds any yeast class, so U2 is decided without it.

| | X91 (CI) | **X91b (λ2)** |
|---|---|---|
| panel classes (8 sets, yeast pending) | 7 | **7** |
| panel false (all 9 sets) | 0 | **8** (wine 1, digits 1, glass 2, yeast 4) |
| one Gaussian | 0 in 6/6 | 0 in 6/6 |
| ring | 2-D: 2; 10-D: 0 | 2-D: 2; 10-D: 2, 2, 0 |

| | Prediction | Verdict |
|---|---|---|
| U1 | one Gaussian: 0 groups in ≥ 5 of 6 | pass (6/6) |
| U2 | classes ≥ 10 | **fail** (7) |
| U3 | false ≤ 5 | **fail** (8, once yeast finished: 4 false) |

**Reading:**
- The test statistic was not the bottleneck. Matching it to the split rule adds false groups and no classes.
- Wine and digits stay at 0 classes under both statistics. **The loss is in the spectral 2-way split at the top:** it cuts along the graph's weakest link, which in wine and digits is not a class boundary, and the luck test rightly calls that cut ordinary.
- The X90 "true k" advantage (17 classes) came from cutting into k pieces at once, not from 2-way graph cuts.
- **Kept from X91:** the luck test is robust to the split rule (0 groups in noise under Ward, spectral-CI and spectral-λ2).
- **Not kept:** spectral splitting as the default.

## X92. Ours decides HOW MANY, the graph decides WHICH. Predictions written 11:46, before the run
**Idea from X90:**
- Spectral clustering told the true k finds 17/43 classes, but its own choice of k is poor (35 false groups).
- Ours chooses well when to stop (0 groups in noise), but its Ward boundaries are weaker.
- **Combined:** k = number of leaf groups in our tree (1 if none), then spectral clustering (10-NN) into k groups.
- No new mechanism, so no new card: it combines C11 (spectral) and our tested tree.
- `code/system/x92_ours_k_spectral.py`, panel seed 8101.

| | Prediction |
|---|---|
| V1 | classes ≥ 13 (ours 11, spectral eigengap 12) |
| V2 | false ≤ 12 (ours 8, eigengap 35) |

Made-up noise needs no run: when ours finds 0 groups, k = 1 and spectral reports nothing.

**X92 result (11:45 to 11:48), seed 8101:** `results/loop5/x92-*.txt`.

| Set | Leaves k (true) | Ours k + spectral | Ours tree |
|---|---|---|---|
| iris | 2 (3) | 1, 0 | 1, 0 |
| wine | 3 (3) | 3, 0 | 3, 0 |
| cancer | 2 (2) | **2**, 0 | 1, 1 |
| digits | 7 (10) | **4, 2** | 3, 4 |
| penguins | 2 (3) | 1, 0 | 1, 0 |
| seeds | 2 (3) | 1, 0 | 1, 0 |
| glass | 2 (5) | 0, 1 | 0, 1 |
| ecoli | 3 (5) | 1, 0 | 1, 0 |
| yeast | 2 (9) | 0, 2 | 0, 2 |
| **total** | | **13/43, 5 false** | 11/43, 8 false |

| | Prediction | Verdict |
|---|---|---|
| V1 | classes ≥ 13 | **pass** (13) |
| V2 | false ≤ 12 | **pass** (5) |

**Reading:**
1. **Better on both counts, by a small margin:** +2 classes and −3 false groups, from cancer and digits. One seed only; seeds 8102 and 8103 follow (X92b) before this is believed.
2. **The bigger finding is in the k column.** Ours says 2 where there are 3 (iris, penguins, seeds), 3 where there are 5, and 7 where there are 10.
   - The leaf count is too low on 7 of 9 sets. **Our main limit is stopping too early, not drawing boundaries badly.**
   - Spectral with the true k found penguins 3/3 (X90); with our k = 2 it cannot.
   - This points back at the **Meinshausen bar**: the deeper the node, the smaller its share of items, so the bar gets very strict (card C4, dev-instruments B1). That is the next component to research.
3. **The output is flat:** the nesting between levels is lost. A version that keeps the tree and only redraws the leaves with the graph would keep both. Not yet built.

## X92b. Same on seeds 8102 and 8103 (11:48 to 11:51)
`results/loop5/x92b-*.txt`.

| Seed | Ours k + spectral: classes, false | Ours tree: classes, false |
|---|---|---|
| 8101 | 13, 5 | 11, 8 |
| 8102 | 13, 6 | 12, 11 |
| 8103 | 11, 3 | 11, 4 |
| **3 seeds (129 classes)** | **37, 14** | **34, 23** |

**Reading:**
- The gain held on every seed: +3 classes and −9 false groups in total. The tree baseline matches X74/X75 exactly (34/129, 23 false), so the comparison is like for like.
- The leaf count k is too low on most sets in all three seeds. Stopping early is the main limit.
- **Status:** a candidate [experiment] option, "redraw the leaves with a kNN graph". It loses the nesting in this flat form.
- **Next:**
  - **X93, after research:** why does the tree stop early? The Meinshausen bar shrinks with node size (C4, B1). What do other hierarchical testing methods use?
  - **Later:** keep the tree and redraw only the bottom level with the graph.

## X93. Inheritance procedure instead of the Meinshausen bar (card C13). Predictions written before the run
`bar='inherit'` in levels_v1:
- run the descent at a flat 0.05 bar;
- then apply Goeman & Finos's inheritance (leaf weight = size) to the explored tree;
- keep only groups whose parent was rejected under inheritance.

Panel, 3 seeds (8101 to 8103), against the tree baseline (34/129, 23 false); made-up controls: one Gaussian, two Gaussians, ring.

| | Prediction |
|---|---|
| W1 | one Gaussian: 0 groups in ≥ 5 of 6 (error control still holds) |
| W2 | panel classes ≥ 37 over 3 seeds (more than the baseline's 34) |
| W3 | panel false ≤ 30 over 3 seeds |
| W4 | the leaf count rises on at least 3 of the 7 sets where it was below the truth |

**X93 result (11:54 to 11:58): REJECTED, but it found where the limit is.** `results/loop5/x93-*.txt`.

| Seed 8101 | v1.3 | Inheritance |
|---|---|---|
| panel classes | 11/43 | 11/43 |
| panel false | 8 | **11** (digits: +3 false groups, the only set that changed) |
| one Gaussian | 0 in 6/6 | 0 in 6/6 |
| two Gaussians | 2 in 6/6 | 2 in 6/6 |
| ring | same as v1.3 | same as v1.3 |

| | Prediction | Verdict |
|---|---|---|
| W1 | one Gaussian 0 groups | pass |
| W2 | classes ≥ 37 over 3 seeds | **fail**: identical to v1.3 on seed 8101 |
| W3 | false ≤ 30 over 3 seeds | not run on 3 seeds |
| W4 | leaf count up on ≥ 3 sets | **fail** (only digits changed, and only in false groups) |

**Deviation, stated:** I ran seed 8101 only, not 3 seeds. The diagnosis below shows the bar cannot be the cause, so a further 6 minutes of runs would not change the verdict.

**Diagnosis (penguins, every luck-test p logged):**

| Node | Size | p in noise-edge view, all-feature view | Needed |
|---|---|---|---|
| root | 333 | 2e-7, 1e-5 | ≤ 0.0125 |
| Gentoo | 119 | 0.060, 0.067 | |
| **Adelie + Chinstrap** | **214** | **0.275, 0.063** | ≤ 0.025 even at a flat bar |

- **The tree does not stop because of the bar.** It stops because the luck test cannot tell Adelie + Chinstrap apart from one Gaussian with the same eigenvalues.
- No multiple-testing rule can fix that: inheritance cannot give a node more than the total 0.05.
- This **corrects my X92 reading** ("the Meinshausen bar is next"). The early stop is the test's **power** on overlapping, elongated classes, the detection limit the system already reports (`limit` in find_levels).
- Spectral with the true k = 3 does separate them (X90) because it is told k. Spectral plus our luck test (X91) also gets 1/3 on penguins. So the weakness is real at the level of the test, not of Ward.
- **The open question is now power, not bar:** a more powerful single-node test against the same luck model. Candidates: the luck test with more draws (B) to sharpen p near 0.06 (cheap); a statistic matched to "two elongated groups"; projecting on the LDA-like direction of the split.
- **Next: X94**, the cheapest first: B = 200 at the penguins node, to see whether p ≈ 0.06 is Monte Carlo noise or real.

## X94. Is p ≈ 0.06 at the Adelie + Chinstrap node noise? Prediction written 11:59, before the run
Penguins, seeds 8101 to 8103, B = 200 instead of the default; every luck-test p logged.

| | Prediction |
|---|---|
| Y1 | at the 214 node, both views stay above 0.025 in all 3 seeds. Power, not noise |

**X94 result (11:59 to 12:01): Y1 pass.** `results/loop5/x94-*.txt`.

At the Adelie + Chinstrap node, with B = 200:

| Seed | Noise-edge view | All features | Needed |
|---|---|---|---|
| 8101 | 0.270 | 0.059 | ≤ 0.025 |
| 8102 | 0.310 | 0.061 | ≤ 0.025 |
| 8103 | 0.089 | 0.112 | ≤ 0.025 |

- p stays at about 0.06 or above with 200 draws, so it is not Monte Carlo noise.
- **Our statistic (Ward's split strength) has too little power against "two overlapping, elongated groups"**, compared with one Gaussian with the same eigenvalues.
- **Next: X95**, research a test built for exactly this alternative: the likelihood-ratio test of one Gaussian against a mixture of two, with a bootstrap null (McLachlan 1987). It uses the same luck model, but the statistic is the one designed for this case. scikit-learn's GaussianMixture is within the syllabus.

## X95. Mixture likelihood-ratio statistic in the luck test (card C14). Predictions written 12:03, before the run
`stat='gmm'`: same luck model, same Ward groups, same bar. The statistic is 2n × (log-likelihood, 2 Gaussians − 1), on the top 5 PCs. Seed 8101 panel, made-up gauss1/gauss2/ring (x93_ctl style), shapes and skew families (x88).

| | Prediction |
|---|---|
| Z1 | penguins: the Adelie + Chinstrap node passes (classes ≥ 2/3) |
| Z2 | one Gaussian: 0 groups in ≥ 5 of 6 |
| Z3 | panel classes ≥ 13 (v1.3: 11) |
| Z4 | panel false ≤ 12 (v1.3: 8) |
| Z5 | (harm expected) more false groups than v1.3 on the shapes and skew families |

**X95 result (12:03 to 12:05): REJECTED, decisively.** `results/loop5/x95-*.txt`.

| Seed 8101 | v1.3: classes, false | gmm: classes, false |
|---|---|---|
| iris | 1, 0 | 1, **4** |
| wine | 3, 0 | 3, **4** |
| penguins | 1, 0 | 1, **15** |
| seeds | 1, 0 | **3**, 6 |
| glass | 0, 1 | 1, **24** |
| ecoli | 1, 0 | 2, **21** |
| **6 sets** | **7, 1** | **11, 74** |

| Made-up | v1.3 | gmm |
|---|---|---|
| one Gaussian | 0 in 6/6 | 0 in 6/6 |
| ring 2-D, 10-D (r0) | 8, 2 | **18, 4** |

| | Prediction | Verdict |
|---|---|---|
| Z1 | penguins Adelie + Chinstrap passes | **fail**: penguins is still 1/3, now with 15 false groups |
| Z2 | one Gaussian 0 groups | pass |
| Z3 | classes ≥ 13 | not judged; the run was stopped once Z4 had clearly failed |
| Z4 | false ≤ 12 | **fail** (74 on 6 sets) |
| Z5 | more false groups on shapes | pass, seen on the ring; the shapes families were not run |

Digits and yeast were not run; the verdict did not depend on them.

**Reading:**
1. **It is calibrated only where the luck model is exactly true.** It is perfect on Gaussian noise. But real classes are not Gaussian (skew, discrete-ish measurements, curves), and the likelihood ratio detects **any** departure from one Gaussian. It splits single real classes again and again.
2. **The Ward statistic's "low power" is partly a strength:** it is blind to shape departures that are not separations. That is why v1.3 is clean on real data.
3. **The lesson on power (E35):** a more sensitive statistic will also be more sensitive to the luck model being wrong (E34).
   - Power on penguins needs a luck model closer to real one-class data (one-hump, skewed margins: C10 unicopula), **paired with** a powerful statistic.
   - **Next: X96**, gmm + unicopula. The research is already in C10 and C14.

## X96. gmm statistic with the one-hump-margin luck model (C10 + C14). Predictions written 12:06, before the run
`stat='gmm', null='unicopula'`. Same 6 sets, seed 8101.

| | Prediction |
|---|---|
| AA1 | false ≤ 20 on the 6 sets (gmm: 74; v1.3: 1) |
| AA2 | classes ≥ 8 on the 6 sets (v1.3: 7) |

**X96 result (12:06 to 12:08): MIXED.** `results/loop5/x96-*.txt`.

| Seed 8101 | v1.3 | gmm | **gmm + unicopula** |
|---|---|---|---|
| iris | 1, 0 | 1, 4 | 1, 6 |
| wine | 3, 0 | 3, 4 | 3, 3 |
| **penguins** | 1, 0 | 1, 15 | **3/3, 0 false**, the first variant to find all three species |
| seeds | 1, 0 | 3, 6 | 3, 4 |
| glass | 0, 1 | 1, 24 | 1, 17 |
| ecoli | 1, 0 | 2, 21 | 1, 22 |
| **6 sets (classes, false)** | 7, 1 | 11, 74 | **12, 52** |

| | Prediction | Verdict |
|---|---|---|
| AA1 | false ≤ 20 | **fail** (52) |
| AA2 | classes ≥ 8 | **pass** (12) |

**Trace:** the false groups sit in sets with **ties**: iris has 22 to 43 distinct values in 150 rows, glass has mostly-zero features, ecoli a two-valued feature. Penguins (54 to 163 distinct values) is clean. Addendum in card C14: snap the luck draws onto the data's value grid (X96b).

## X96b. gmm + unicopula + luck draws snapped to the data's ties. Predictions written 12:09, before the run
| | Prediction |
|---|---|
| AB1 | false ≤ 20 on the 6 sets |
| AB2 | classes ≥ 10 on the 6 sets |
| AB3 | one Gaussian: 0 groups in ≥ 5 of 6 |

**X96b result (12:08 to 12:09): REJECTED; my tie explanation holds only for iris.** `results/loop5/x96b-*.txt`.

| Seed 8101 | gmm + unicopula | + snapped to ties |
|---|---|---|
| iris | 1, 6 | 1, **2** |
| glass, ecoli | 1, 17; 1, 22 | unchanged |
| penguins, seeds, wine | 3/3 each; 0, 4, 3 false | unchanged |
| **6 sets** | 12, 52 | 12, 48 |

| | Prediction | Verdict |
|---|---|---|
| AB1 | false ≤ 20 | **fail** (48) |
| AB2 | classes ≥ 10 | pass (12) |
| AB3 | one Gaussian 0 groups | not run: rejected on AB1 first |

**Reading:**
- Ties explained iris's false groups (6 → 2), but **not glass's or ecoli's**. I named the cause from a feature count before testing it. The same lesson as X84: check a cause before naming it.
- Glass and ecoli's labelled classes are probably not one hump each in the joint sense (glass "building windows, float" against "non-float" are process labels). The mixture test finds real structure that the labels do not name, or departures from the model. **I cannot tell which from labels alone.**

**What stands after X93 to X96b:**

| Finding | Evidence |
|---|---|
| Our early stop is the test's power, not the bar (E35) | X93, X94 |
| A powerful statistic needs a realistic luck model, or real data fails | X95: 74 false |
| gmm + one-hump margins finds all 3 penguin species with 0 false groups, and seeds 3/3 | X96, a first |
| …but it adds false groups on glass, ecoli and iris | X96, X96b |

- **Kept as options, not the default:** `gmm_unicopula`, `gmm_uc_snap`.
- **A possible owner decision:** use it as a second opinion that **labels** deeper splits ("mixture-supported") instead of gating them, just as evidence labels work.

## X97. Label, not gate: do the evidence labels sort the mixture test's extra groups? Predictions written 12:11, before the run
`code/system/x97_extra_evidence.py`:
- run v1.3 and gmm + unicopula, both with `replicate=True, agree=True`;
- an **extra** group is a gmm + unicopula group with no v1.3 group at Jaccard ≥ 0.9;
- count real and false extras by evidence (0 to 3).

6 sets, seed 8101. No new mechanism, so no new card (it re-uses X61 evidence and C14).

| | Prediction |
|---|---|
| AC1 | among extras, evidence ≥ 2 keeps ≥ 50% of the real ones |
| AC2 | among extras, evidence ≥ 2 keeps ≤ 20% of the false ones |

If both pass, "extra groups with evidence ≥ 2" is a usable deeper tier.

**X97 result (12:11 to 12:13): both predictions PASS.** `results/loop5/x97-*.txt`.

Extra groups (found by gmm + unicopula, not by v1.3), by evidence:

| Set | Real extras (evidence) | False extras (evidence) |
|---|---|---|
| iris | none | 6 (all 0) |
| wine | 2 (2, 3) | 3 (0, 1, 1) |
| penguins | **2 (2, 2)**: Adelie and Chinstrap | none |
| seeds | 2 (1, 1) | 4 (0, 0, 0, 1) |
| glass | none | 16 (9 at 0, 5 at 1, **2 at 2**) |
| ecoli | none | 22 (20 at 0, 2 at 1) |
| **total** | **6; 4 at ≥ 2 (67%)** | **51; 2 at ≥ 2 (3.9%)** |

| | Prediction | Verdict |
|---|---|---|
| AC1 | evidence ≥ 2 keeps ≥ 50% of the real extras | **pass** (4 of 6) |
| AC2 | evidence ≥ 2 keeps ≤ 20% of the false extras | **pass** (2 of 51) |

**Candidate rule (deeper tier):** report v1.3's groups as now, **plus** extra groups from the mixture test that carry evidence ≥ 2, labelled "deeper, mixture-supported".
- On these 6 sets this adds 4 real groups (penguins becomes 3/3) and 2 false.
- One seed and 6 sets only. **X97b:** seeds 8102 and 8103 and the made-up controls before believing it.

## X97b. Same on seeds 8102 and 8103, plus made-up controls (12:14 to 12:21)
`results/loop5/x97b-*.txt`.

| Seed | Real extras: total, at evidence ≥ 2 | False extras: total, at evidence ≥ 2 |
|---|---|---|
| 8101 | 6, 4 | 51, 2 |
| 8102 | 5, 4 | 40, 3 (glass 3) |
| 8103 | 6, 4 | 41, 3 (glass 2, iris 1) |
| **3 seeds** | **17, 12 (71%)** | **132, 8 (6.1%)** |

- **Penguins: Adelie and Chinstrap are real extras at evidence 2 on all 3 seeds.**
- The real extras at ≥ 2 are always penguins (2) and wine (2). The seeds extras sit at evidence 1.

| Made-up (4 cases each; ring 3 of 4 finished) | v1.3 groups | Extras | Extras at evidence ≥ 2 |
|---|---|---|---|
| one Gaussian | 0 | 0 | **0** |
| two Gaussians | 2 | 2 (one case) | **2, false**: sub-splits of a true Gaussian in r1 d2 |
| ring | 8, 2, 10 | 6, 0, 7 | 1, 0, 1 |

**Verdict:** AC1 and AC2 hold on all 3 seeds. The candidate rule ("v1.3 groups plus mixture extras with evidence ≥ 2, labelled *deeper*") adds, on these 6 sets over 3 seeds:
- **+12 real groups**, with penguins 3/3 on every seed;
- **+8 false groups**, against about 1 false per seed for v1.3 on these sets.

On made-up data it adds 2 false sub-splits in 1 of 4 two-Gaussian cases and 1 per 2-D ring. **The deeper tier is noisier than the main tier** (precision 12/20 = 60%, against v1.3's about 90%+). That is why it is a separate, labelled tier.

- **Status:** candidate [experiment], **owner decision (h)**: whether to show a labelled "deeper" tier.
- **Not yet scored:** digits, cancer and yeast (slow), and the fresh 4-set panel (X77-style).

## X98. The deeper tier on the 4 fresh sets (Kaggle). Predictions written 12:22, before the run; sent to Kaggle `levels-dev-outpanel3` at 12:22
`code/system/outpanel_kaggle3.py`:
- Raisin, Pen digits, Vehicle, Rice (CC BY 4.0, as X77/X80), 3 seeds each;
- v1.3 against v1.3 + deeper tier (mixture extras with evidence ≥ 2);
- default one-hump island test, as in X97.

| | Prediction |
|---|---|
| AD1 | of the false extras, ≤ 20% reach evidence ≥ 2 |
| AD2 | the tier adds ≥ 1 class over the 12 runs |
| AD3 | the tier adds ≤ 12 false groups over the 12 runs (≤ 1 per run) |

**X98 stopped at the owner's request (13:39), no result.** The owner asked "how much time x98 will take" (13:29); my estimate was 1½ to 3 hours in all, with no way to see progress (Kaggle shows printed output only after a run ends). The owner then said "stop x98".
- The run had been going 77 minutes. Predictions AD1 to AD3 are **not judged**; nothing was fetched.
- Kaggle's cancel call (`CancelKernelSession`) needs a run-session id, and no public call returns it for a notebook name (checked 13:39: status returns only the state; pull returns the notebook id 154011246 and version 1). The official command-line tool has the same gap. So the run is stopped from the Kaggle web page by the owner, not by `kaggle_run.py`.
- **Attempts to stop it (13:40 to 14:32):** the Chrome extension was not connected at 13:40, 13:45, 14:01, 14:10 and 14:32. At 14:11, at the owner's suggestion, `CancelKernelSession` was tried with the notebook id 154011246: Kaggle answered 403 "Permission 'kernelSessions.cancel' was denied" (either not the session id, or the token may not cancel). No further ids were guessed. Deleting the notebook through the API was offered; waiting on the owner. Still running at 14:32.
- **It finished by itself.** Status "complete" at 19:16 (the last "running" check was 14:32; the laptop was asleep or the session idle in between, so the finish time is unknown, after 14:44). Not fetched: the owner had asked to stop it, so the owner decides whether its output is read. If it is read, AD1 to AD3 are judged exactly as written at 12:22, and the record says it was read after a stop request.
- **Root cause of the wasted run: the rule-7 breach.** Without a stand-in run I had no time per seed, so the run's length was unknown when it was sent. Next time: time one seed of one set first, and cut the run to fit.

**X98 result (fetched 19:20 with the owner's "continue", after their 13:39 stop request; the run took 7,990 s = 2 h 13 min on Kaggle): AD3 FAILS.** `results/loop5/log-kaggle-levels-dev-outpanel3.txt`.

| Set (3 seeds each) | v1.3: classes, false | v1.3 + deeper tier: classes, false | Extras (kept at evidence ≥ 2) |
|---|---|---|---|
| Raisin (2 classes) | 0/6, 0 | 0/6, 0 | 208 (0) |
| Rice (2) | 1/6, 5 | 2/6, 5 | 99 (1) |
| Pen digits (10) | 4/30, 17 | 7/30, 33 | 154 (22) |
| Vehicle (4) | 0/12, 16 | 0/12, 19 | 113 (3) |
| **total** | **5/54, 38** | **9/54, 57** | 574 (26) |

Extras by truth: real 10 (7 at evidence ≥ 2: 70%, 95% CI 35 to 93%); false 564 (19 at evidence ≥ 2: 3.4%, CI 2.0 to 5.2%). Precision of the kept tier: 7 of 26 (27%, CI 12 to 48%). Intervals are Clopper-Pearson.

| | Prediction (12:22) | Result | Verdict |
|---|---|---|---|
| AD1 | ≤ 20% of false extras reach evidence ≥ 2 | 19 of 564 (3.4%) | **pass** |
| AD2 | the tier adds ≥ 1 class over the 12 runs | 5 → 9 (+4: Rice 1, Pen digits 3) | **pass** |
| AD3 | the tier adds ≤ 12 false groups | 38 → 57 (+19; Pen digits +16) | **FAIL** |

**Reading:**
- The evidence filter does its job on the extras (only 3.4% of false ones pass, as on the panel: 6.1%). But the mixture test makes so many extras on fresh data (574 against 149 on the panel over 3 seeds) that even 3.4% is 19 false groups.
- The tier's precision on fresh sets is 27%, against 60% on the panel (X97b). **The panel result did not carry over in full, as with X77.**
- It does add real classes: 4 more, on Rice and Pen digits.
- **Status of I17 / owner decision (h):** the deeper tier is not safe as shown. If kept, it needs a stricter rule (for example evidence 3, or a cap per node); that would be a new experiment with its own predictions.
- **Cost:** 2 h 13 min, mostly the mixture runs (about 11 to 13 minutes per seed). A stand-in timing would have shown this (rule 7).

## Open ideas, in the order I'll try them
1. ~~A better separation measure~~ (X5, done: whitened kept as an instrument). Was: a better separation measure for correlated features (the distance in the within-group-whitened space, Mahalanobis).
2. ~~k-way splits~~ (X3, rejected; retry with a calibrated tail, X3c).
3. ~~Directions chosen by a test~~ (X6, done: 'both' is the best so far).
4. ~~More real data sets~~ (X4: 4 added; glass, 20 Newsgroups still to do). Was: (seeds, glass, penguins, ecoli, yeast, 20 Newsgroups), checking each licence first and running them on Kaggle.
5. Bootstrap stability of each kept group as a third label, or as a gate.
6. The tree: Ward on node directions versus bisecting k-means.
7. ~~What are the false groups~~ (X7, done). Was: what are the "false" groups inside planted boxes? If the boxes are not Gaussian, these may be real non-Gaussian structure, not errors (check the data maker).
8. A calibrated tail (a count p over 200+ draws) for k-way splits (X3c).
9. ~~Stability label~~ (X9, promising). Was: 2-feature flat and ring false finds: try a stability label (bootstrap) and see whether it separates them from real groups.
10. ~~Planted data with realistic ratios~~ (X10, done). Was: planted data with realistic scale ratios (1.5, 2) instead of 4 (E26), and every variant re-checked on it.
11. Glass (fix the download path) and 20 Newsgroups (licence check first), via Kaggle.
12. **Seed robustness (X13):** run v1.1 and 'both' on the real panel with 5 seeds. If wine flips, the luck test with 50 draws is too noisy near the bar.
13. **A luck model that is not one Gaussian but also does not erase real groups** (the C4 bottleneck): e.g. a null fitted to each half's own shape (a mixture null: accept a split only if one non-Gaussian blob explains the node worse than two). Or a unimodality test (dip test) along the projected line: a ring or flat cloud is unimodal along any line, two groups are bimodal.
14. Dip test along the projection (Hartigan's dip; implement in NumPy, as there is no SciPy version, or use the 'bimodality amplitude' from a kernel density).
15. **Connectivity label:** do the two halves share a chain of near neighbours (a kNN graph path crossing the cut through dense points)? Count the cut edges in a mutual-kNN graph relative to what a random cut of the same sizes would give. A ring cut has 2 thin bridges, two groups have none, one Gaussian cut has a wide bridge.
16. Hartigan's dip test (calibrated against the uniform, the least favourable unimodal) along the projected line, without holding out half: use the luck draws to calibrate the selection effect.
17. **Split-half replication (the 'cross-validated' part of the core question):** split each real set's items in two random halves, run v1.3 on each, carry one half's groups to the other with nearest-centre assignment, and count which groups reappear. Do real classes replicate more than false groups?
18. Nuisance factor removal without knowing it: can the system find a factor that blurs levels (e.g. sex) by itself? A first try: if the top split is a tendency that does not replicate, try analysing inside each half for levels that do.
19. ~~Chance baseline~~ (X33: the mutual rule, chance 14%). Was: a chance baseline for cross-branch transfer (X32's 35%): compare each group's transfer Jaccard against the Jaccards obtained after carrying it with randomly rotated feature spaces, or report the transfer as 'Jaccard of the best match' with its rank among random groups of the same size.
20. One-feature-groups control family (E29) in validate_v1.py; then re-score nn scale. Also: a scale from the 25% quantile of each feature's sorted gaps, or the median of both scales, to keep shapes calm.
21. Run both scales and report both trees with a cross-scale transfer (groups found under both scales = strongest evidence), using transfer() with the same items.
22. 'Survives changes' as one evidence count: agreement across scales + replicated + island; check on the HAR and penguin branch data; check a third change (average linkage instead of Ward) as another 'reasonable change'.
23. Text: keep only posts far from the centre (TF-IDF norm after SVD, or 'typicality'), or use longer posts (>= 100 words), and re-run 20NG; also try SVD 10.
