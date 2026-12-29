# Research card: C8c, one switching height across the whole tree (loop 3 task R5, the fix for E16)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Written 2026-12-22 before R5. Labels as in [C8-level-evidence](C8-level-evidence.md).

## The same component elsewhere
- **GMYC** (Pons et al. 2006; revised by Fujisawa & Barraclough 2013, Systematic Biology 62:707, PMC3739884) [passage, abstract].
  - The tree is broken into the **waiting times between branching events**.
  - One **threshold time** is fitted across the whole tree. Above it, branching follows a between-species process (Yule). Below it, it follows k within-species processes (coalescent).
  - The fit is tested by likelihood against the null that **the whole clade is a single population**.
  - Fujisawa & Barraclough found the **single-threshold version beats the multiple-threshold version** on simulations, and argue this may be a fundamental limit of the evidence.
  - Accuracy depends mainly on **population size relative to divergence time**: in our words, spread inside groups against distance between groups (our order/disorder ratio).
- **Reid & Carstens 2012** (Bayesian GMYC; PMC3503838) [passage]: "the parameter of primary interest is a threshold parameter". Recent, rapid divergences make it fail. For us, that means shallow levels.
- **PTP** (Zhang et al. 2013, PMC3810850) [abstract]: the same switch, but using numbers of substitutions instead of times. It does better than GMYC when species are close together.
- **Mojena 1977** [memory]: cut where a merge height jumps.
- **Our V2 level spectrum**: it found the planted levels 8/8 but was not calibrated (round blobs also showed drops).

## Translation to our tree
- Sort the Ward merge heights from the top: h1 ≥ h2 ≥ … .
- Cutting into k groups uses the top k − 1 merges as "between" merges.
- The **switch statistic** is G(k) = log(h_{k−1} / h_k): the lowest between-merge over the highest within-merge.
- A k-way level that a binary tree spreads over 2 + 2 merges shows up as one large G(k). The root alone does not show it, which was E16.
- **Calibration, Kimes style:** compare max over k of G(k) with the same maximum on one-Gaussian luck data that has the node's eigenvalues and is re-clustered. Taking the maximum over k pays for choosing k.
- If it passes, cut at the best k. Then repeat inside each group for nested levels, with the Meinshausen bar on group size.

## Is this the right component?
It is the only design we found that answers E16 directly, and it is proven in a field (species delimitation) where the question is our question: one population or several, with no guaranteed gap.

Its known weakness, from GMYC: closely spaced levels. For us, that means shallow levels and the frogs' close species. Rejected: multiple thresholds (worse in Fujisawa & Barraclough); a full likelihood model of waiting times (needs a branching model that our Ward trees do not have).

## What the experiments showed (written back 2026-12-22 19:26; from the loop plans' status tables and the [ledger](../Results-Ledger.md), all development)

| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| Loop 3 R5 | Whole-tree switch, calibrated | Planted 75 to 78% at d ≥ 5 (S1 narrowly failed); empty false 15 to 25% (S2 failed); borderless found (S3 held); frogs 0 (S4 failed). Bug E17 (p floor) fixed | Not adopted; main job moved to C1 / C2 (E18) |
