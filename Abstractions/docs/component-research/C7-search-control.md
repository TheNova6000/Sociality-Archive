# Research card: C7, search control (how the tree is walked), for E3 (loop 3 task R1)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Written 2026-12-22 before building R1. Extends [C8-level-evidence](C8-level-evidence.md). Labels as in that card.

## The job
Decide **which nodes get tested**, and what stops the walk. Now: top-down from the root; a node is tested only if its parent passed **all** checks (Kimes p below the Meinshausen bar **and** the border check), so one failed border stops everything below it (E3, round 7b: species 2 is a perfect branch under a top split whose border is only 1.4 to 1.7).

## Same component elsewhere

| Method | What gates going down | What decides "keep" | Read |
|---|---|---|---|
| Kimes et al. 2017 | Significance only (p < α(N_j−1)/(N−1)), parent must pass | The same test | [source] |
| Meinshausen 2008 | Significance only; the bar shrinks with subtree size; this is what makes the family-wise error control valid | The same test | [resolved]; the rule as quoted in Kimes [source] |
| sc-SHC (Grabski et al. 2023) | Significance only, with the representation re-computed inside each node | The same test | [passage] |
| CHOIR (Petersen et al. 2025) | Builds the **whole** tree top-down first, then prunes **bottom-up** by a permutation test; the most similar clusters are compared first | The pruning test | [passage] |
| pvclust (Suzuki & Shimodaira 2006) | No gate: every node gets its own bootstrap p | Each node alone | as described in Kimes [source] |

## Other ways to do the same job
1. Gate on significance only, and treat other checks as **labels** (Kimes, sc-SHC).
2. Build everything, prune bottom-up (CHOIR).
3. Test every node independently with a multiplicity correction (pvclust-like, Bonferroni).

## Is our component the right one?
No. **Every method we found gates the descent on significance alone.** None uses a shape or border check as a gate. Ours mixes "is there evidence of more than one population here?" (the right gate; it is what the Meinshausen error control assumes) with "is the border clean?" (a property of a box, not a reason to stop looking below it). The error control argument (Meinshausen, Theorem 1 as used by Kimes) is about the significance test only, so dropping the border from the gate does **not** weaken it.

## Chosen change for R1
Gate = Kimes p below the Meinshausen bar (parent must pass). Each kept half gets a **label**: **bordered** (the split passes the round 8 width check and lasting ≥ 0.7) or **borderless**. Rejected for now: CHOIR's bottom-up pruning (needs a different test, R2), pvclust-style independent tests (loses the error control).

## Read while R1 runs (different approaches)
Pending: GMYC (Pons et al. 2006) method details for R5.

## What the experiments showed (written back 2026-12-22 19:26; from the loop plans' status tables and the [ledger](../Results-Ledger.md), all development)

| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| Loop 3 R1 | The chosen search change | P1 weakly held (frog species 1/0/0/0 → 2/1/1/1); P2 failed (bordered false on empty data 6.1 → 15.5% at d = 2); P3, P4 held | Border label only meaningful above non-Gaussian splits; new errors E14, E15 |
| Loop 5 X2, X6 | Flat bar against the Meinshausen bar | Flat bar adds false groups (digits 13); "both views" kept the Meinshausen bar (v1.3) | The size-scaled bar earns its place (X7: only the flat bar makes real false cuts) |
| Loop 5 X93 | Inheritance procedure (card C13) | No gain; the limit is test power | Search control is not the bottleneck |
