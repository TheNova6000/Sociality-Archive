# C20. Levels on Lumbermark's tree: which zoom levels last longer than luck? (research card, 2026-12-22 23:00)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Tag: [experiment]. Component: **levels** (branch H, the core question). Follows [C18](C18-lumbermark-without-k.md) and the agreed definition of a level ([research-plan](../research-plan.md)).

## Sources and how each was read
| Source | How read |
|---|---|
| Bot, McInnes & Aerts 2025/2026, "Persistent Multiscale Density-based Clustering" (PLSCAN), arXiv 2512.16558v2 | [passages: §4.1 to §4.5, Table 1, §6.1, §6.3] |
| fast_hdbscan documentation, PLSCAN page | [passages, through a page summary] |
| Our A09: levels on round made-up data | own result, [ledger](../Results-Ledger.md) |
| EVoC user guide; Ge & Tibshirani, "Weakest link pruning of a dendrogram", arXiv 2212.05367; "Adaptive cut", arXiv 2512.08741 | [search summary] |

## 1. Same component elsewhere: PLSCAN
- It asks our question: **over how wide a range of zoom does a grouping survive?** Zoom is the smallest group size allowed.
- A group appears when nothing inside it is big enough to split it any more, and disappears when it becomes too small itself. **Its lifetime is the difference of those two sizes.** The lifetimes of all groups at one zoom are added. Each peak of that sum is a **layer**.
- Result: mean AR .72 against .58 for HDBSCAN over 17 real sets, best single layer.
- **Not tested by its authors, in what I read:** whether several layers match several true levels, and what it does on data with no groups. Their own limit: two strong sides can hide smaller groups.

## 2. Different components for the same job
| Way | For | Against |
|---|---|---|
| **A09's rule on the new tree** (main) | Our own tested rule: a level is a cut that lasts longer than the longest in luck data. Can say "none" | Tested only on round groups with Ward's tree |
| A09's rule on Ward's tree | 94.6% exact on round levels (test) | Ward cannot follow shapes (C16) |
| PLSCAN layers | Published, follows shapes | No luck check, so it does not say how many layers are real |

## 3. Proven implementations
A09 shows that the rule works on round groups. EX2 shows that the tree holds shapes, but that its longest gap is unsteady far down. **The luck bar is what EX2's gap rule lacked.**

## 4. The check question, and what we expect to go wrong
Right piece? For levels, yes: one tree, nested cuts, one luck test for all of them.
- One stray long gap in the shortest-path tree can fake or hide a cut; Ward averages over many points and is steadier on round groups. **Expect the new tree to lose on round data.**
- Luck data are one Gaussian and one flat box. A single thin ring is neither (E45), so false levels there are likely.
- PLSCAN will find the levels and extra ones.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX4 | A09's luck rule on both trees, and PLSCAN layers | Shapes: tree holds 80 of 80 (Ward 0), rule exact on 46%; false levels 32 of 100. PLSCAN: all levels among its layers on 65 of 140, layers on every empty set | The tree is right for levels, the length of one edge is the wrong measure. Tails make long edges. PLSCAN needs a luck check before its layers can be called levels |
