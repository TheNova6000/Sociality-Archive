# C9. Do levels found in one branch hold in another? (research card, 2026-12-22 11:01)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Written **after** loop 5 had built and used `transfer()` (X31 to X83). That breaks the research-first rule; the owner pointed this out at 11:00. This card catches up.

## Sources and how each was read
| Source | What it is | How read |
|---|---|---|
| Kapp & Tibshirani, "Are clusters found in one dataset present in another dataset?", *Biostatistics* 8(1):9–31, 2007 (online 2006), doi 10.1093/biostatistics/kxj029 | Exactly our question: is a cluster found in data set A reproducible in an independent data set B? | **Abstract** (OpenAlex record W2131027833); full text not licensed to us. The method's definition is from the authors' R package manual (below). |
| clusterRepro R package 0.9, CRAN manual (Kapp & Tibshirani; GPL-2) | Their implementation | **Read in full** (5 pages), cran.r-project.org/web/packages/clusterRepro/clusterRepro.pdf |
| Tibshirani & Walther, "Cluster validation by prediction strength", *JCGS* 14(3), 2005, doi 10.1198/106186005x59243 | Clustering seen as a prediction problem: does a split learned on one half predict the other half? | **Abstract only** (OpenAlex W2018821242) |
| Hennig & Lin, "Flexible parametric bootstrap for testing homogeneity against clustering", *Stat. Comput.* 2015, doi 10.1007/s11222-015-9566-5 | Luck models fitted to the data that keep its non-cluster features | **Abstract only** (OpenAlex search result); open access, not yet read |

## What the in-group proportion (IGP) is (from the package manual)
1. Take the **centroids** of A's clusters.
2. **Classify every item of B** to the nearest centroid (they use Pearson correlation).
3. For each group of B items formed this way, the **IGP** is the proportion of its items whose **nearest neighbour in B** is classified to the same group.
4. **Luck model:** the centroids are permuted many times "within the box aligned with the principal components" of the data; each time B is reclassified and the IGPs recomputed. The real IGP is compared with these to give a **p-value for each cluster**.

## Ours against theirs
| | Our `transfer()` (X31) | Kapp & Tibshirani IGP |
|---|---|---|
| Does B need its own levels? | **Yes**: B is clustered separately, and A's group must match a B group (Jaccard ≥ 0.7, both ways) | **No**: B is only classified with A's centroids |
| What counts as "holds" | the same group is found again in B | B items given to the group mostly have their nearest B neighbours in it too |
| Luck model | none per group (chance rate measured once on made-up data: 7 to 14%) | **per-cluster p-value** from permuted centroids |
| Nested groups | works for any group | written for a flat set of clusters |
| Scale | each branch standardised by its own sd, **even when the levels were found with the nn scale** | correlation |

## What this explains in our results
1. **X83 (gas):** 4 of 10 batches gave no groups, so nothing in them could be matched, and no real group transferred. **The IGP does not need B's own groups**, so it would still test A's gas groups in those batches. Our design made transfer depend on the weakest step, finding levels in every branch.
2. **0 false groups transferred in 64 (X79, X81b, X83).** Requiring a match both ways is strict. That explains why false groups never transfer, and also why recall is only 42 to 45%.
3. **A likely inconsistency (candidate E32):** `transfer()` standardises with the sd even when `find_levels` used `scale='nn'` (DSA, gas). By X82, the sd scale is exactly what hides one-feature structure, so transfer may be failing on structure that the levels were found with. To be checked.

## What to try (experiments X86 onward, all [experiment])
- **X86, E32 check:** `transfer(..., scale=)` uses the same scale as `find_levels`. Re-score DSA (X81b) and gas (X83).
- **X87, IGP transfer:** a variant `transfer(method='igp')`, adapted to nested groups:
  - B items take the group of their nearest A item (as now);
  - IGP = share of those B items whose nearest B neighbour is also in the set;
  - luck model: the same carry onto Gaussian data with B's mean and covariance (our C4 luck model), giving a p-value per group.
  - No clustering of B is needed.
  - Score it on HAR, DSA and gas, with the same P1 to P4 as X81, written before the run.
- **Read later:** Hennig & Lin 2015 (open access), for whether our Gaussian luck model should keep more of the data's shape.

## What the experiments showed (written back 2026-12-22 12:58; figures from the [ledger](../Results-Ledger.md#loop-5-one-row-per-experiment-written-2026-12-22-from-1237-one-by-one-from-the-log), all development)

| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| X78 | Mutual transfer + evidence, penguins by sex, 3 seeds | 24 of 24 group-direction pairs transfer; small female Chinstrap (29) transfers though its evidence falls to 1 | Transfer does not need large groups |
| X79 | Transfer on HAR, 10 people | false 0 of 5 transfer (95% CI 0 to 52%); real 23 of 39 | Clean, but small and seen data |
| X81b | Transfer on DSA, nn scale, P1 to P4 written before | false 0/26 (CI 0 to 13%); real 77/183 (42%, CI 35 to 50%); all four predictions pass | First fresh-data result that held as predicted |
| X83 | Transfer across time (gas batches) | P2 fails: 0 of 12 real groups transfer; 4 batches find no groups | The limit is inside the branches, before transfer |
| X86 | E32: `transfer()` with nn instead of sd | Inconclusive on gas (nothing transfers); option `scale=` added | E32 still open there |
| X87 | IGP with Gaussian luck replacing B | P1 fails: 39 of 59 false groups transfer (66%); real DSA 89% | **My adaptation was wrong**, not the paper: the paper keeps B and permutes centroids |
| X87b | IGP with region luck (keep B) | All 4 real penguin levels fail (p 0.08 to 0.31) | IGP saturates at 1 for any tight group; nested groups do not fit the IGP as published |

**Status of this card:** mutual transfer is the strict tier (0 false in 64 over HAR, DSA and gas; 95% CI 0 to 6%), and IGP is the lenient tier. Showing both is owner decision (d). Hennig & Lin (2015) was read later, for C10.
