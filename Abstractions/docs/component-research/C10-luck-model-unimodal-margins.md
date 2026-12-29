# C10. A luck model that keeps everything except groups (research card, 2026-12-22 11:15)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Component: the **luck model** (null) used by the split test (C4, C4b). Error classes it bears on: shape artefacts passing as groups (X62: 7 of 50 ring, curve and flat shapes reach evidence ≥ 2) and skewed real data.

## Source and how it was read
| Source | How read |
|---|---|
| Hennig & Lin, "Flexible parametric bootstrap for testing homogeneity against clustering and assessing the number of clusters", *Statistics and Computing* 25, 2015, doi 10.1007/s11222-015-9566-5, open access (Springer) | **Read in full: sections 1 to 3.7** (pages 1 to 8 of 13, from the publisher's PDF). Sections 4 and 5 (time series, spatial) not read. |

## What it says
1. **A test of "no groups" is only as good as its luck model.** The luck model should copy **every feature of the data that does not count as grouping**: correlations, discrete margins, point masses (their example: 7,434 people with zero savings), and dependence over time or space. Otherwise "not Gaussian" gets reported as "grouped" (§1, §3.3).
2. **For continuous features, the margins are the subtle part (§3.3):**
   - Copying the empirical margin is wrong, because a margin with two humps and a gap **is** group evidence.
   - Using a Gaussian margin is also wrong, because skew is then reported as groups.
   - **Their choice:** a **unimodal** margin.
3. **How (§3.4 to 3.5):**
   - a latent Gaussian with the data's correlation (a Gaussian copula);
   - each feature is mapped through a fitted margin G_j;
   - for continuous features, G_j is a **kernel density estimate whose bandwidth is widened** in steps of 1/20 of the default until the density has **one mode**;
   - discrete margins and point masses are kept as they are.
4. **Their result (§3.7):** the better luck model lowered the evidence for groups compared with the Gaussian one. The Gaussian had been **over-optimistic**.

## Ours against theirs
| Our luck model | What it keeps | What it gets wrong, by this paper |
|---|---|---|
| `gauss_luck` (default for continuous data) | eigenvalues only | skew and heavy tails look like groups → **shape artefacts** |
| `copula_luck` (discrete data; the 'margins' label) | empirical margins + rank correlation | a two-humped feature is copied into the luck model → **real one-feature groups are explained away** (the E29 kind) |
| **Hennig–Lin unimodal copula** (new) | rank correlation + each margin smoothed to one hump | neither problem. Remaining risk: a real group that shows in no single margin is still tested only by correlation |

## Plan (experiment X88, [experiment])
- **Build:** `unicopula_luck(Y)`, selected with `null='unicopula'`.
  - For each feature: a Gaussian KDE (Silverman bandwidth h0), widened by h0/20 until unimodal on a grid of 256 points, at most 200 steps.
  - The inverse CDF is taken on the grid.
  - Then the copula step as in `copula_luck`.
  - Features with ≤ 10 distinct values keep their empirical margin, as in the paper.
- **Score:**
  - **made-up controls:** x62 families gauss, shapes and planted. Shape artefacts should drop; real groups should stay;
  - **real panel:** classes and false groups against the default.
- **Predictions, written before the run:** see the log, X88.

## What the experiments showed (written back 2026-12-22 12:58; figures from the [ledger](../Results-Ledger.md#loop-5-one-row-per-experiment-written-2026-12-22-from-1237-one-by-one-from-the-log), all development)

| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| X88 | `null='unicopula'` (one-hump margins); Q1 to Q4 written before | Shapes false 40 → 12; made-up real groups unchanged; real panel 11/43, 8 false → 7/43, 3 false (digits 3 → 0, wine 3 → 1) | Strict: false groups fall, but real classes go too |
| X88b | Margins rescaled to the data's sd | Shapes 24 false (R1 fail); panel 10/43, 12 false (R3 fail) | Rejected: the variance inflation was what made it strict |
| X96 | unicopula paired with the mixture statistic (C14) | 6 sets: 12 classes, 52 false; **penguins 3/3 with 0 false** | Useful as a partner to a powerful statistic, not alone |

**Traced to my adaptation, not the paper:** widening a two-humped margin's KDE until it has one hump makes the luck model much wider than the data. Hennig & Lin's data had skewed margins, not two-humped ones. Kept as an option.
