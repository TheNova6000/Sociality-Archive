# C12. How to test a split found by a graph method (research card, 2026-12-22 11:40)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Component: the **split rule** (currently a Ward tree, C2) under our luck test (C4). Question from X90: spectral clustering on a kNN graph groups better than Ward when told the right k (17 against 11 classes), but has no test for whether a split is real. Can our luck test be put on graph splits?

## Sources and how each was read
| Source | How read |
|---|---|
| Gao, Bien & Witten, "Selective inference for hierarchical clustering", *JASA* 2022/2024, doi 10.1080/01621459.2022.2116331, open access (PMC11036349) | **Introduction and related work read in full** (PMC text); the method sections were not read |
| Chen & Witten, "Selective inference for k-means clustering", 2022/23 (PMC10805457) | **Abstract only** (OpenAlex) |
| Liu, Hayes, Nobel & Marron 2008 (SigClust); Kimes et al. 2017 | Cited inside Gao et al. as the "goodness-of-fit / bootstrap null" family; Kimes was read earlier (C4) |
| von Luxburg 2007 | Card C11 |

## What they say
1. **Testing the clusters you just found with an ordinary test is invalid** (Gao et al. §1, Fig. 1). Clustering makes the groups differ even in pure noise, so the test is "extremely anti-conservative".
2. **Splitting the data does not fix it** (Fig. 2). They cluster one half, assign the other half with a **3-nearest-neighbour classifier**, and test that half. It is still anti-conservative, because the assignment again uses the data.
   - Relevance to us: our `replicate` label and `transfer()` both assign by nearest neighbour. They are reported as **labels**, not tests with a stated error rate, and that must stay so.
3. **Two valid families exist:**
   - (a) **Selective inference:** condition on the clustering having happened. Exact, but worked out per algorithm (hierarchical; k-means in Chen & Witten). Not available for spectral clustering, as far as these sources say.
   - (b) **Goodness-of-fit with a bootstrap luck model** (SigClust, Kimes 2017, Hennig & Lin C10). The **whole procedure, including the clustering, is rerun on luck data**. Any clustering method works, provided the identical method runs on every luck draw. **Ours is in this family.**

## Consequence for X91
A spectral split is tested validly by family (b):
- split the node with spectral clustering into 2 (10-NN graph);
- compute the **2-means cluster index** CI = within-group sum of squares / total sum of squares (SigClust's statistic; small means well split);
- do **exactly the same** on each luck draw (Gaussian with the node's eigenvalues, as now);
- p = the share of draws with CI at most the real one.

Then descend as now (Meinshausen bar, min size 10). This is a new split rule under the same luck test, not a new test.

**Expected cost:** spectral clustering on every luck draw is about 50 times slower per node than Ward. Draws: B = 30.

## What the experiments showed (written back 2026-12-22 12:58; figures from the [ledger](../Results-Ledger.md#loop-5-one-row-per-experiment-written-2026-12-22-from-1237-one-by-one-from-the-log), all development)

| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| X91 | Our luck test on spectral 2-way splits, CI statistic; T1 to T4 written before | 7/43 classes, **0 false on all 9 sets**; one Gaussian 0 in 6/6; 2-D ring 2 groups (ours 8). T3 (≥ 12 classes) fails | The bootstrap-null family (redo the split on each luck draw) keeps its calibration under a different split rule, as this card expected. Power is lost |
| X91b | Graph's own statistic λ2 | 7 classes, 8 false; U2, U3 fail | Matching the statistic to the split rule did not help; the loss is the 2-way spectral cut at the top |

**Not tried:** the selective-inference family (Gao, Bien & Witten 2022). Their test is for k-means/hierarchical splits with known variance; it remains a candidate.
