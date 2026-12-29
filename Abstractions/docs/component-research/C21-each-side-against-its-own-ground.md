# C21. Judge each side of a split against flat ground of its own dimension (research card, 2026-12-22 23:36)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Tag: [experiment]. Components: **number of groups**, **levels**, and the **luck model** (branches B, E, F, H). Aimed at E45 (thin groups cut up), E47 (tails) and E43. Follows [C19](C19-excess-mass-number-of-groups.md) and [C20](C20-levels-on-the-new-tree.md); ideas I26 and I27.

## Sources and how each was read
| Source | How read |
|---|---|
| Felzenszwalb & Huttenlocher 2004, "Efficient graph-based image segmentation", *IJCV* | [passages: §3.1, the comparison rule and its size term; statements of theorems 1 and 2] |
| Morvan et al. 2017, "Graph sketching-based space-efficient data clustering" (DBMSTClu), arXiv 1703.02375 | [passages, through a page summary: definitions 4.1 to 4.4, stopping rule, limits] |
| Galluccio et al. 2009, "Initialization free graph based clustering", arXiv 0909.4395 | [passages found by word search]: a Poisson luck model for the threshold on a shortest-path tree |
| Levina & Bickel 2004, "Maximum likelihood estimation of intrinsic dimension", *NIPS* | [search summary]: formula, and a later comment that inverses should be averaged |
| Gionis et al. 2005, "Dimension induced clustering", *KDD*; Allegra et al. 2019, arXiv 1902.10459; "Cluster trees on manifolds", arXiv 1307.6515 | [search summary] |
| Zahn 1971, inconsistent edges | [search summary]; the exact formula was not found |

## 1. Same component elsewhere
- **Felzenszwalb & Huttenlocher:** there is a border between two pieces if the edge joining them is long compared with the **longest edge inside** at least one piece. Small pieces need stronger evidence. The strength is a constant k that the user sets.
- **DBMSTClu:** compares the same two lengths, and cuts as long as a weighted average improves. It finds the number of groups alone. Single stray points become groups. No luck check in what was read.
- **Local dimension:** the idea that density alone is not enough and the local dimension is needed as well is published (Gionis et al.).

## 2. What we measured before choosing (made-up data only: `code/ex/try5.py`, `try5b.py`, `try5c.py`)
**Contrast c** = log(joining edge / the 90% point of the edges inside a side), smaller side counts. The 90% point instead of the longest, so that stray points do not hide a border.
- Its luck value hardly depends on the shape: at 1,500 points the 95% point is .12 to .32 for flat, Gaussian, skewed, heavy-tailed and ring data. Thin lines are the exception: .5 to .9.

| Finest level right, of 10 sets | z (EX3) | c, bar from flat data | c, bar from a line |
|---|---:|---:|---:|
| 9 round groups, sd .15 / .2 | **10 / 10** | 10 / 1 | 0 / 0 |
| 25 round groups | **10** | 5 | 0 |
| Whole rings / whole bars | 0 / 0 | 0 / 0 | **10 / 10** |
| Broken rings / broken bars | 0 / 5 | 0 / 6 | 3 / 3 |
| No groups: one curve / one ring | 4 / 1 | 10 / 10 | 10 / 10 |
| No groups: the other five kinds (of 50) | 48 | 42 | 50 |

**z is right for filled groups and wrong for thin ones; c against a line is right for whole thin ones and weak for filled ones.**
- **Local dimension** from the 20 nearest neighbours: lines and thin curves .9 to 1.3, filled groups 1.8 to 1.9, a sheet in 3 features 1.8, filled 3 features 2.6.

## 3. The design
Each side of a split gets the dimension its own points have (inverse averages, rounded). **Dimension 1:** c must beat luck on a line. **2 or more:** z must beat luck on flat ground of that dimension. A split is kept only if **both** sides beat their own ground.
One minute version: are both sides real, compared with bumps on a road if the side is a road, and bumps on a field if it is a field?

## 4. The check question, and what we expect to go wrong
Right piece? It repairs the known fault of EX3 without giving up what worked.
- **A thick ring** looks filled close up (dimension 1.9) but is long and thin from afar; z will still cut it. **Expect false groups on the one-ring data.**
- Broken curves: c against a line found only 3 of 10. Fine pieces of thin curves stay hard.
- The estimate of dimension is rough for small sides and in 10 features.
- c, z, the 90% point and the 1.5 border were chosen on made-up data like the data that will test levels. The 32 benchmark sets are the more independent check.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX5 | The design of section 3, with and without the extra contrast test (own-strict) | 13 and 14 of 32 (always-H 14); pool 17, p = .38; false groups 5 and 2 of 35. Levels exact 55% round, 51% shapes | Local dimension cannot see that a thick group is long. In the lost sets the splits fall in two clear bunches of contrast: .06 to .13 (likely the false ones) and .45 to 2.1, so contrast deserves a bigger part. The factor 2 for levels is wrong: true jumps were 1.6 to 2.0 on broken bars |
