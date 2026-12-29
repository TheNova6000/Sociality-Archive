# C16. A tree builder for curved, long and uneven groups (research card, DRAFT, 2026-12-22 13:52)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Tag: [experiment]. Component **C2** (tree builder), with **C4** (the luck test that fits it). Written while X98 ran (rule 1b.3), **before** the A12 result. **It is only built if A12 shows that builder failures (F2) matter.** Older notes on this: ideas I2 and I19, cards C11 and C12, error E14.

## Sources and how each was read
| Source | How read |
|---|---|
| Gagolewski et al. 2024, doi 10.1007/s00357-024-09483-1 | [passages: §2.3, Algorithm 3 (Genie), §3.4, Table 4] |
| Gagolewski 2026, Lumbermark, arXiv 2604.07143 | [passages: §3.1, Algorithm 1, §3.2, Table 3] |
| Kim, Chen, Balakrishnan, Rinaldo & Wasserman, "Statistical inference for cluster trees", arXiv 1605.06416 | [passages: abstract, bootstrap and pruning lines of §3 to §5, found by word search] |
| Chaudhuri, Dasgupta, Kpotufe & von Luxburg, "Consistent procedures for cluster tree estimation and pruning", 2014, arXiv 1406.1546 | [passages: abstract, related work, pruning lines of §7, found by word search] |
| Stuetzle 2003 (runt pruning), doi 10.1007/s00357-003-0004-6; Campello et al. 2015, doi 10.1145/2733381 | [title only]; [abstract] |

## 1. Same component elsewhere
| Builder | Idea | Told k? | Known result |
|---|---|---|---|
| Ward (ours) | Merge what adds least spread | no, a full tree | Relative mean AR .35 on Graves, .53 on WUT (Lumbermark's Table 3) |
| Single linkage | Merge the closest pair | no, a full tree | Follows shapes; one stray point spoils it. Kim et al. note it is inconsistent when d > 1 |
| **Genie** (G = .3) | Single linkage, but when group sizes become too unequal the smallest group must merge | no, a full tree; k only cuts it | 35 of 61 solved |
| **Lumbermark** | Cut the longest edges of a density-adjusted spanning tree, but only where both sides are large enough; ignore the tree's leaves | the cutting needs k | Slightly better than Genie |
| HDBSCAN | Single linkage on density-adjusted distances | no | Poor when cut at the given k in both tables; its own read-out was not scored there |

**Genie and Lumbermark both give nested trees.** So k is only needed to stop, and stopping is what our luck test does.

## 2. Different components for the same job
- **A graph cut (spectral):** tried in X90 to X92b. Better groups when k is known, but it loses the nesting.
- **Our luck test on another tree:** X91 tried it on spectral splits and lost power. The lesson: **the statistic must fit the builder**. Kimes's spread ratio measures round groups, so it cannot see that a ring and its centre are apart.

## 3. Proven implementations of "stop without k, with a guarantee" on such trees
- **Kim et al. 2016:** draw a density tree, use the bootstrap to get an error bar t for the density, and **remove every branch shorter than 2t**. They prove the bootstrap error rate does not depend on the number of features when the smoothing width is fixed. In their simulated examples, every leaf left after pruning was a real group.
- **Chaudhuri et al. 2014:** reconnect groups that join again at a slightly lower density. Proven to remove false groups and keep clear ones, but the tuning value must be chosen.

## 4. The check question: is this the right component?
**Candidate, if A12 agrees:** Genie's or Lumbermark's tree, stopped by a luck test whose statistic measures a **gap in density** instead of spread. Two ways to test it:
- (a) our own frame: the size of the longest valid edge against the same quantity in luck data;
- (b) Kim et al.'s bootstrap branch length.

**Doubts to settle first:**
- In (a), what is "one population" for a curved group? A Gaussian is wrong for it, which is error E34 again. (b) avoids this, because it needs no model of a single group.
- (b) works on the density, so touching groups with no dip between them (X27's "tendencies": wine, seeds) will be lost. It may have to stand **beside** the Ward tree, not replace it.
- Genie and Lumbermark are written in AGPL packages. Installing needs the owner's yes; writing the algorithm ourselves from the paper does not.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| A12 | The Ward tree on the 32 battery sets | 13 of 30 failures are builder failures (F2): another linkage tree holds the answer and Ward does not | The condition for building this card is met. Genie and Lumbermark trees now also serve as proposers in C17 |
