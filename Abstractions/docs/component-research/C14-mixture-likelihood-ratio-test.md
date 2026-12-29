# C14. A test with power against "two overlapping groups": the mixture likelihood-ratio test (research card, 2026-12-22 12:01)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Component: the **statistic** inside our luck test (C4). Problem E35: at the penguins Adelie + Chinstrap node, Ward's split strength gives p ≈ 0.06 to 0.3 against one Gaussian with the node's eigenvalues (X94, B = 200). The test lacks power on overlapping, elongated classes.

## Sources and how each was read
| Source | How read |
|---|---|
| McLachlan, "On bootstrapping the likelihood ratio test statistic for the number of components in a normal mixture", *JRSS C* 36(3), 1987, doi 10.2307/2347790 | **Abstract only** (OpenAlex; closed). About 918 citations |
| Kimes et al. 2017 (C4); Hennig & Lin 2015 (C10) | Read earlier |
| scikit-learn `GaussianMixture` | Library; used as documented (`score` = mean log-likelihood per item) |

## What they say
- The natural statistic for "one normal" against "a mixture of two normals" is the likelihood ratio, −2 log λ.
- **Its usual χ² null does not hold for mixtures** (regularity conditions fail), so **its null must be found by the bootstrap**: simulate from the fitted single normal, refit both models each time, and compare. This is the parametric bootstrap, the same principle as our luck test (C4, C10, C12).
- **Fit with our system:** our luck model *is* the fitted single Gaussian, with the node's eigenvalues. Only the statistic changes: from Ward's top-split strength to 2n × (mean log-likelihood with 2 components − with 1), both full covariance.
  - Ward's statistic favours round, well-separated groups.
  - The likelihood ratio is built for any two Gaussians, including elongated overlapping ones, so it should have more power on penguins.

## Choices (stated, not from the sources)
- **Fit on the node's top min(d, 5) principal components.** Full covariance in 64 dimensions on 50 items is singular. The projection is redone on every luck draw, so the test stays valid. Our luck model is rotation-invariant, so nothing is lost by rotating.
- **The groups still come from Ward's split.** Only the yes/no decision changes. If that is wrong (the Ward split is not the mixture's split), it will show as wrong groups in the score.

## Expected risk
- The test also fires on **one skewed or curved group**, since two Gaussians fit a skewed shape better than one. That is the E34 shapes problem, so the made-up shapes and skew controls (x88 families) must be run.

## Addendum (12:09, after X95/X96): ties
- **My reasoning, not from a source:** the likelihood ratio gains from a component sitting on tied values, as in iris (measured to 0.1 cm), glass (mostly zeros) and ecoli (a two-valued feature). Continuous luck draws have no ties, so real data looks "split" for a reason unrelated to groups.
- **Fix, by the parametric-bootstrap principle** (C12 family b; McLachlan's bootstrap refits on data generated like the real data): **snap each luck draw onto the node's own value grid.** Each feature with fewer distinct values than n/2 goes to its nearest observed value, so the luck data has the same ties.
- This is development only, an [experiment].

## What the experiments showed (written back 2026-12-22 12:58; figures from the [ledger](../Results-Ledger.md#loop-5-one-row-per-experiment-written-2026-12-22-from-1237-one-by-one-from-the-log), all development)

| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| X95 | `stat='gmm'` with the Gaussian luck model; Z1 to Z5 written before | 6 sets: 11 classes, **74 false** (v1.3: 7, 1); penguins still 1/3 | Rejected decisively: as the expected-risk section warned, it is calibrated only where the luck model is exactly true (E34, E35) |
| X96 | gmm + unicopula (C10) | 12 classes, 52 false; penguins 3/3 with 0 false | Power needs a realistic luck model as a partner |
| X96b | + luck draws snapped to ties (the addendum above) | 48 false; only iris improved (6 → 2) | The ties addendum held only for iris |
| X97, X97b | Its extra groups as a labelled "deeper tier" (evidence ≥ 2) | 3 seeds: 12 of 17 real extras kept (71%, CI 44 to 90%); 8 of 132 false kept (6.1%, CI 3 to 12%) | Useful as a label, not a gate; owner decision (h). X98 checks it on fresh sets |
| X98 | The deeper tier on 4 fresh sets (Kaggle, 3 seeds) | 574 extras; 19 of 564 false kept (3.4%), 7 of 10 real kept; +4 classes, +19 false; AD3 fails | On fresh data the mixture test makes so many extras that the filter's small leak still adds many false groups; precision 27% against 60% on the panel |
