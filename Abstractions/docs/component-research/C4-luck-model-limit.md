# Research card: C4, the luck model and the detection limit (loop 3 task R4, errors E13 and E19)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Written 2026-12-22 before R4. Labels as in [C8-level-evidence](C8-level-evidence.md).

## The problem
- Kimes's limit (80% found) sits at a distance of 5 to 6 noise units, 4 to 10 times the spectral bound (R0).
- The frog species sit at 3 to 4 units (R3).

## Same component elsewhere
- **SigClust** (Liu et al. 2008) and **soft thresholding** (Huang, Liu, Yuan & Marron 2015, J. Comp. Graph. Stat., PMC4706235) [abstract; method from memory].
  - The null is one Gaussian, and **the choice of eigenvalues decides the power.**
  - **Sample eigenvalues** (what we use, as Kimes) include the cluster signal. A real split inflates the top eigenvalue, the null becomes just as stretched, and the test turns conservative.
  - **Hard threshold:** λ̃ = max(λ, σ_N²), with background noise σ_N from a robust spread (MAD) of all entries.
  - **Soft threshold:** λ̃ = max(λ − τ, σ_N²), with τ chosen so that the total variance is kept. This lowers the inflated top eigenvalues.
  - Huang et al. report soft thresholding as less conservative than "sample" and less anti-conservative than hard thresholding.
- **Shen, Bhamidi & Liu 2023** [abstract]: SigClust on multidimensional scaling, for high dimension and low sample size.
- **Dalmaijer, Nord & Astle 2020** (arXiv 2003.00381, power for cluster analysis) [abstract].
  - Simulations: power needs a separation of about Δ = 4 with about 20 per group.
  - **Fuzzy clustering and finite mixture models are more powerful at Δ = 3.**
  - For us: the frogs at 3 to 4 are exactly at that edge. A **Gaussian mixture with BIC** is a different component for the same job.

## Fewer directions
- The spectral bound grows like (d/n)^¼, so keeping only the directions that rise above noise lowers the limit.
- A standard rule (spiked covariance; Marchenko–Pastur edge) [memory]: keep the eigenvalues above σ_N²(1 + √(d/n))².

## Candidates for R4
| Luck model / representation | Expected |
|---|---|
| sample eigenvalues (current) | Conservative |
| hard threshold | Most power; risk of false finds on non-Gaussian shapes |
| soft threshold | Between the two |
| PCA to the directions above the noise edge, then sample eigenvalues | Lower limit when d is large |
| Gaussian mixture + BIC (sklearn) | Reported more powerful at Δ = 3 (Dalmaijer 2020); no tree; overlaps C8 |

## What the experiments showed (written back 2026-12-22 19:26; from the loop plans' status tables and the [ledger](../Results-Ledger.md), all development)

| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| Loop 3 R0 | Detection limit (Kaggle `levels-dev-limit`) | L1 to L4 held; round 8 could not find two groups 8 apart at d 10 and 22 (Kimes finds them from 5) | New errors E11, E12, E13 |
| Loop 3 R4 | Fewer directions; SigClust soft and hard thresholds | Directions above the noise edge lower the limit 5 → 4 at d ≥ 10 with no added false finds; soft and hard add false finds; mixture + BIC rejected. Nothing reaches the frogs' 3-unit species | The noise-edge directions were kept (system v1); the limit stays |
| Loop 5 X22, X23, X88 | One-hump, tail-matched and one-hump-margin luck models | X22 too weak (5/43 classes); X23 the opposite of predicted (more false); X88 fewer shape artefacts but loses classes | No luck model tried keeps both power and calibration; see C10 |
| Loop 5 X93, X94 | Why the tree stops early | The test lacks power at the penguins Adelie + Chinstrap node (p 0.06 to 0.31) | This card's limit is the main open limit (E35, H21) |
