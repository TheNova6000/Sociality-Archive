# C29. Same group or not? Learning on the neighbour graph (research card, 2026-12-23, prepared while EX11 runs)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

**Component:** proposer (5 failures: s2, s3, s4, graph, mk3), and with it number of groups, "no groups" and **levels**. **State:** research done, no design fixed, nothing built. A log entry with predictions comes first.

## Sources and how each was read
| Source | How read |
|---|---|
| Xing et al. 2021, Hi-LANDER, *ICCV*, arXiv 2107.01319 | [method, results and limits, through a page reader] |
| ACTGNN 2025, arXiv 2501.18112 | [through a page reader] |
| Little, Maggioni & Murphy 2020, path distances, *JMLR*, arXiv 1712.06206 | [first half, through a page reader; experiments on real data not seen] |
| AuToMATo, C26; SigMA and Burman & Polonik, C27; TabClustPFN and TabK, C28 | see those cards |

## 1. Who has built this?
**Hi-LANDER** (made for sorting photos of faces by person):
1. Each item is joined to its 10 nearest neighbours.
2. A small graph network gives every edge a chance p that both ends belong together, and every item a density: how much of its surroundings is "its own".
3. Each item takes **one** edge: to a denser neighbour with p above a bar, the best one. No such neighbour: it is a peak.
4. Connected pieces become single points, and the same network is used again on them. It stops when no edge is added.

- **Number of groups:** nobody gives it; it is where the joining stops.
- **Result:** trained on faces with about 37 pictures each, it works on data with about 800 each: F-score .22 → .70 against the earlier network. Their data, not ours.
- **Limits they state:** worse when the data differ much from the training data; the fineness comes from the training labels; the bar was tuned per field (.8 for faces, .1 for species).

**ACTGNN** answers only "are there groups at all?", learned from made-up data alone. In 2 features right on 78% (Hopkins 63%); in 30 features 100%. Only k-means-like groups; 5 layers; code not public when read.

**Path distances:** the length of a path is its longest step. Points of one winding group are near, however far apart. *Fails where a dense bridge joins two groups.* A gap between eigenvalues gives the number of groups under conditions they prove.

## 2. Why this could fit us better than a table transformer
| We need | Table transformer (C28) | Learning on the neighbour graph |
|---|---|---|
| winding shapes | hard: cells first, rows later | natural: only neighbours count |
| more than 10 or 15 groups | not possible | no limit |
| "one group" | not possible | comes out if everything joins |
| **levels** | no | **each round of joining is a possible level** |
| any kind of data | tables | anything with a distance |
| turning, moving, size | learned at best | cannot matter, if edges are measured relative to their surroundings |

**It is our hills with a learned rule.** `peaks.py` (AuToMATo) joins each point to its densest neighbour and keeps a hill by one bar from new draws. Here the bar is replaced by a learned chance from many measures.

## 3. A first version without a network (idea, to be fixed in the plan)
- **Pieces first:** start from the hills of `peaks.py`, uncut. Few pieces, so little to learn on and fast.
- **Question for each pair of touching hills:** same group? Measures, all relative: depth of the dip against both peaks (Burman & Polonik), the lower prominence, width of the contact, sizes, density of both, local dimension, direction of both at the contact, how the longest path step compares inside and between, share of new draws in which they join.
- **Learner:** the same kind of forest as EX11, trained on `worlds.py`.
- **Join** the surest pair, measure again, go on. Stop below one half. The order of joins is a tree; long pauses are candidates for levels.

## 4. The check question, and what may go wrong
*Right piece?* For s2, s3, s4 only if their groups are peaks at all. AuToMATo's hills with the best number reach .94, .70, .62 there: **hills alone do not solve s3 and s4**, whose groups overlap; a mixture fits them better. For graph and mk3: .41 and .83. So this aims at shapes and levels first, not at overlap.
- An early wrong join cannot be undone.
- With k = 10 a bridge of a few points joins groups (the path paper's warning). Measures of the contact's *width* are meant for that.
- What "one group" means is taught by our makers, as fineness was by their photos.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
