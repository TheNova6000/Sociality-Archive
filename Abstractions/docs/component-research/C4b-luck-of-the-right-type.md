# Research card: C4b, a luck model of the right data type (loop 4 task Q2, error E21)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Written 2026-12-22 before Q2. Labels as in [C8-level-evidence](C8-level-evidence.md).

## The fault
R7 showed the fault (E21). On Zoo (101 animals, yes/no traits with many duplicate rows), the Ward tree is right: cut by Calinski–Harabasz it gives ARI 0.87. But our Gaussian luck model stops the descent after one split.

## Same component elsewhere
- **SigClust** (Liu, Hayes, Nobel & Marron 2008, JASA) and **Kimes 2017**: one Gaussian with the data's eigenvalues [resolved; source read for Kimes].
- **sc-SHC** (Grabski et al. 2023) [passage]. Its key step is to replace the Gaussian with **a realistic one-population model of the data type**: counts, with natural and technical variation and gene correlation. The authors argue that the wrong null over- or under-calls.
- **Dichotomized Gaussian** (Emrich & Piedmonte 1991, The American Statistician; Macke et al. 2009, Neural Computation) [resolved; method from memory].
  - One population of yes/no vectors = one correlated Gaussian, seen through a threshold per feature.
  - It matches each feature's share of "yes" and the correlations between features.
  - For yes/no data, this is the direct translation of Kimes's "one Gaussian".
- **NORTA / Gaussian copula** (Cario & Nelson 1997; the reference did not resolve in OpenAlex, **unverified**). The same idea for any mix of feature types:
  1. turn each feature into normal scores of its ranks;
  2. estimate their correlation;
  3. draw correlated Gaussians;
  4. map each back through the feature's own empirical distribution.

## Other components for the same job
| Option | Note |
|---|---|
| Independent features with matched yes/no shares (column shuffles) | Ignores correlation, so any correlation looks like structure: anti-conservative |
| Latent class analysis + BIC | The mixture approach for yes/no data. Our R4 mixture + BIC over-split one Gaussian at small n, so it is likely to over-split here too |
| **Gaussian copula with empirical margins** | One population with the right margins and the right correlation. **Chosen.** It falls back to the Gaussian null when the data are Gaussian |

## Limits said in advance
- Normal scores of yes/no features underestimate the latent correlation (no tetrachoric correction). The null is then a little too independent, which leans anti-conservative.
- Duplicated rows are kept as they are.

## What the experiments showed (written back 2026-12-22 19:26; from the loop plans' status tables and the [ledger](../Results-Ledger.md), all development)

| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| Loop 4 Q2 | Copula luck model on the Zoo failure | Removes ring, curve, flat-long and skewed false finds; identical on Gaussians; but erases groups that show along one direction (E22); Zoo 1 → 2 of 6 | Right idea, wrong margins |
| Loop 5 X2 | Copula luck model everywhere, real panel | 0 classes on every real set | Rejected on real continuous data |
| Loop 5 X88, X96 | One-hump-margin copula (Hennig & Lin, card C10) | Fewer shape artefacts; loses classes alone; with the mixture statistic finds penguins 3/3 | The successor of this card is C10 |
