# Research card: C8b, a calibrated "change of process" test (loop 3 task R2)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Written 2026-12-22 before R2. Extends [C8-level-evidence](C8-level-evidence.md) and [C7-search-control](C7-search-control.md). Labels as in those cards.

## Why this and not the classifier test first
The owner's rule asks "is this the right component?" before building.
- **CHOIR's classifier test** (train on the two clusters, compare accuracy with permuted labels) is anti-conservative unless the clustering is redone on each null set, or the data are split. CHOIR itself leaves count splitting off by default [passage].
- **Calibrated the Kimes way** (re-cluster the null data), the classifier test is just one more statistic for "not one Gaussian". It inherits Kimes's problem: rings and curves count as structure (survey 12: 30% empty false).
- **Data thinning** splits one data set into independent parts. For Gaussian data it needs the noise variance to be known (Neufeld et al.; Dharamshi et al. 2023, "Generalized data thinning using sufficient statistics") [abstract]. We do not know it, so it is not usable as is.
- **Post-clustering difference tests** (Gao, Bien & Witten 2022; the 2022 arXiv 2210.13172) give valid p-values for "the means differ" [abstract]. "The means differ" is true for a cut ring too, so this does not answer our question either.

**What separates a real level from a cut shape is not "the two halves differ"; it is that the split is a change of process.** Between groups, the split is much taller than the splits inside each half. Inside a shape, split heights shrink smoothly with depth.
- This is the idea behind **GMYC** (Pons et al. 2006, species delimitation): find the depth where branching switches from "between species" to "within species" [resolved; method from memory].
- It is also the idea behind our **lasting** check (log of the split height over the taller half's split height). That check uses a fixed threshold of 0.7, chosen by hand in round 8.

## The candidate component
**Calibrated lasting.** The lasting ratio of a split is compared with the same ratio on one-Gaussian luck data that has the node's eigenvalues and is re-clustered (Kimes's null, applied to a second statistic).
- `splits.study` already computes this p-value: it is `p[0][1]` in every saved node record of rounds 4 to 8. Nobody has used it as a rule yet.
- A one-peak-luck version exists as well: `p[2][1]`.

## Same component elsewhere
- GMYC / PTP: a likelihood switch between two branching processes along the tree [resolved].
- Mojena 1977: stop where a merge height jumps above the mean plus k standard deviations of the earlier heights [memory].
- Our V2 level spectrum (merge energies): it found the planted levels but was not calibrated.

## Risks, said before the result
- In a Gaussian, the halves of a split are half-Gaussians, which split again fairly tall. In a ring, the halves are arcs, which also split tall. The lasting ratio may not separate a ring from a Gaussian.
- With unequal halves, the taller half's split dominates the ratio.

## What the experiments showed (written back 2026-12-22 19:26; from the loop plans' status tables and the [ledger](../Results-Ledger.md), all development)

| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| Loop 3 R2 | Calibrated lasting (GMYC-like) | Removes shape false finds (rings 94 → 3%, spirals 66 → 0%); node by node finds only 14 to 18% of planted boxes (E16); frogs 0 species | Right signal, wrong place to apply it; led to C8c |
| Loop 5 X8, X10 | Flattening groups that do not last | Planted false 135 → 37 but real digit classes lost; realistic ratios confirm (E26) | A trade, not adopted |
