# C13. The stopping bar: Meinshausen against the inheritance procedure (research card, 2026-12-22)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Component: **C7 search control**, the bar each node's p-value must beat. The problem comes from X92: on most sets our tree ends with fewer leaf groups than the true number of classes. It stops too early.

## Sources and how each was read
| Source | How read |
|---|---|
| Goeman & Finos, "The inheritance procedure: multiple testing of tree-structured hypotheses", *Stat. Appl. Genet. Mol. Biol.* 11(1), 2012, doi 10.1515/1544-6115.1554 | **Abstract** (OpenAlex). The paper is closed |
| Kuerban, "A tutorial on the inheritance procedure…", MSc project, Simon Fraser University, 2013 (summit.sfu.ca/item/13455, copyright held by the author; read only, nothing reused) | **Chapter 3.1 read**: the procedure, quoted there directly from Goeman & Finos p. 4; the heir function and the worked examples |
| Meinshausen 2008, as used by Kimes 2017 | Card C4/C7 |

## What they say
- **Meinshausen's rule (ours now):** a node is tested at α × (its share of the items) and only if its parent was rejected. When a branch finishes, whether it has run out of nodes or failed, **its share of α is wasted.**
- **Inheritance procedure** (Goeman & Finos, abstract: "a uniform improvement over a recently proposed method by Meinshausen"; it keeps family-wise error control):
  1. Give the root α and every other node 0.
  2. Reject every node whose p ≤ its α.
  3. A rejected node passes its α to its **heirs**, in proportion to weight. A node's weight is the sum of the weights of the leaves below it.
     - The heirs are its unrejected children, if any exist; otherwise its parent.
     - A rejected parent passes the α straight on, down into any branch that still has an unrejected node (an "extinct clade" has none).
  4. Repeat until nothing changes.
- **Effect:** α from a branch that is fully rejected flows to its sibling and cousin branches. Those can then pass at a looser bar. This is exactly our case: a clear class at the top gets "used up", and its α is lost under Meinshausen.

## How it maps onto our system
- Node = a group in our tree; hypothesis = "this group is one population" (our luck test); p = the node's luck-test p times the number of views/statistics (the Bonferroni we already use).
- Leaf weight = **group size**, so at the start the bar is the same as Meinshausen's. All of the gain comes from recycling.
- Nodes too small to test (< 10 items) are not hypotheses.
- **Implementation without new tests:** any node inheritance could reject has p ≤ 0.05, since no node's α can exceed the total. So run our descent once with a flat bar of 0.05 to find every candidate node, then apply the procedure to that tree after the fact.

## Risk
- Family-wise error control holds under the conditions in Kuerban ch. 3.1.3 (monotonicity, single step), proved for **fixed** trees. Our tree is built from the data, the same caveat as Meinshausen inside Kimes.
- **The made-up noise controls are the check:** one Gaussian must still give 0 groups.

## What the experiments showed (written back 2026-12-22 12:58; figures from the [ledger](../Results-Ledger.md#loop-5-one-row-per-experiment-written-2026-12-22-from-1237-one-by-one-from-the-log), all development)

| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| X93 | `bar='inherit'`; W1 to W4 written before; seed 8101 only (deviation stated) | Classes identical to v1.3; false 8 → 11 (digits). Penguins Adelie + Chinstrap node p 0.275 and 0.063, above even the flat 0.025 | Rejected: the bar is not what stops the tree. No multiple-testing rule can give a node more than 0.05 |
| X94 | B = 200 at that node, 3 seeds | p about 0.06 to 0.31 on every seed | The early stop is test power (error E35), not Monte Carlo noise |

**Status:** the card's method was correctly built, but it answers a question that was not our bottleneck. The X92 reading that sent us here was wrong (corrected in the log).
