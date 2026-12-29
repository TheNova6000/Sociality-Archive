# A12: How well does v1.3, not told k, do on the Gagolewski battery, and which component causes each failure?

Written 2026-12-22 13:16, before any score on this battery was computed. **A development baseline: not locked, and no test data.** Card: [C15](../../docs/component-research/C15-one-partition-from-a-tree.md).

## Question
On the field's standard battery, without being told the number of groups, how many sets does v1.3 solve, and for each set it misses, which component is responsible?

## Where it comes from
The owner, 2026-12-22: run our system on the benchmark, then keep a target; classify the errors and trace them back to architectural decisions and components. Survey 13, target T1.

## What was already seen
- No data file of the battery was opened. Set names, sizes and numbers of groups were read in the paper's Table 2, and published average scores in Table 4 (card C15).
- System v1.3 and its known weakness on rings and curves (E14, E34).

## Method
- System: `levels_v1.find_levels` at its defaults, unchanged, except `island=False` (a label; since E31 labels cannot change the groups).
- **One partition: leaves.** Each item takes its deepest kept group; if nothing is kept, all items are one group. Second view: the first split only.
- Score: adjusted Rand index (AR), the largest over the set's reference labellings. Noise points (label 0) stay in the data and are left out of the score, as in the paper.
- "Solved" means AR ≥ 0.95. Mean AR is over sets.

## Data
- Suite v1.1.0, the paper's 61 sets. Kaggle downloads it; licence AGPL-3, data for research use.
- **Split drawn before any score**, by family, so near-copies stay together (seed 20261222):
  - **Development, 32 sets:** target, engytime, chainlink, atom, twodiamonds; a1 to a3, s1 to s4; ring, ring_noisy, ring_outliers, parabolic; square, chameleon t4, t5, t8; labirynth, stripes, windows, mk1 to mk4, graph, isolation, x1 to x3.
  - **Held out, 29 sets:** the rest. The program refuses to load them.
- Seed 8101 for all sets; also 8102 and 8103 where n ≤ 1,500. Rates use seed 8101; the others show how much luck draws matter.

## Baselines, on the same sets
- **Not told k:** HDBSCAN (scikit-learn defaults; noise points given to the nearest group), HDBSCAN with smallest group 1% of n, Gaussian mixture + BIC, k-means + silhouette, Ward + Calinski-Harabasz, spectral with eigengap (largest gap, and largest relative gap). k is searched from 2 to 60 (mixture and spectral from 1).
- **Told k (upper reference):** the published partitions of Genie (G = 0.3) and Lumbermark, and Ward.
- Baselines get the paper's preprocessing (one common scale); ours standardises each feature, which is part of our system (C0).

## How each failure is traced (rule fixed now)
For the reference labelling with our best AR, J = the mean over true groups of the best Jaccard with **any** node of a full tree (noise left out).

| Class | Rule, first match wins | Component |
|---|---|---|
| F0 solved | AR ≥ .95 | |
| F1 scale | J < .9 in our Ward tree, ≥ .9 in Ward on the common scale | C0 |
| F2 builder | J < .9 in both, ≥ .9 in single, average or complete linkage | C2 |
| F3 no tree holds it | J < .9 in all of them | C1 or C2 |
| F4 stops early | the tree holds it, and we return too few groups | C4 power, C7 |
| F5 splits too far | the tree holds it, and we return too many or the same number | C4 luck model |

## Predictions (32 development sets, seed 8101)
- **P1.** v1.3 solves 2 to 8 sets.
- **P2.** v1.3's mean AR is .35 to .60.
- **P3.** Genie, told k, has a mean AR of .78 to .92 and solves 14 to 22 sets.
- **P4.** The best method not told k solves more sets than v1.3, and it is one of the HDBSCAN settings.
- **P5.** Builder failures (F2) are the largest class: 9 to 18 of the failed sets.
- **P6.** Of the failures where the tree does hold the answer, splitting too far (F5) outnumbers stopping early (F4).
- **P7.** On a1 to a3 and s1 to s4 (round groups), v1.3's mean AR is ≥ .70.

## Pass marks
None for A12: it is a baseline. The loop's target, set by the owner at 13:22 before any score, is 99% of sets solved without k ([loop plan 5](../../docs/loop-plan-5-target-2026-12-22.md)).

## What each outcome means
- F2 largest: the next component to research is the tree builder (C2).
- F5 largest: the luck model (C4) or the read-out (C15) comes next.
- F4 largest: the power of the luck test (E35) comes next.
- P4 fails (we lead the methods not told k): suspect the scoring first; check it a second way.

## Critic / pre-mortem: how could this be wrong?
1. **Leaves punish a correct tree.** A right level followed by one extra split loses AR. So the first-split view and J are reported next to it.
2. **The best of several labellings favours methods with many outputs.** We give one partition per run, and all methods get the same rule.
3. **Published partitions may be in another row order or for another data version** (they were made for v1.2.0; compound's labels changed there, and it is in the held-out half). Check: Genie's scores must match its published quality; if P3 fails low, suspect this first.
4. **Baselines run badly.** HDBSCAN's noise points would sink it, so they go to the nearest group. Its smallest group size is the known sensitive setting, so two are run.
5. **32 sets are few, and related.** The families a, s, ring, mk, x and chameleon are not independent. Intervals treat sets as independent and are therefore too narrow.
6. **Exploring on 32 sets will overfit them** in later loop steps. The 29 held-out sets are for one locked run.
7. **The trace has no class for "both".** If the builder fails and we also split too far, only the builder is named. The number of groups returned is stored for every set.

8. **A baseline that is weak through my set-up.** Found on the stand-in at 13:17, before the real run: the largest-gap rule returned 12 groups on 4 clean blobs. The eigenvalues were right (checked against a dense solver), so it is the rule. The relative-gap version was added so that the spectral baseline is not run at its worst.

## Cost
Kaggle, about an hour, mostly the 7 sets with 6,000 to 9,000 items. One run on made-up stand-ins here first (rule 7).
