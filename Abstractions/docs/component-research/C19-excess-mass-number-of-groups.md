# C19. How many groups: keep a split only if both sides rise above the valley more than luck gives (research card, 2026-12-22 22:38)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Tag: [experiment]. Component: **number of groups**, and "no groups" (branches B and F). Aimed at E43 (8 sets with the right cut in the tree, another taken) and E42 (groups in empty data). Follows [C18](C18-lumbermark-without-k.md) and [C16](C16-tree-builder-for-shapes.md).

## Sources and how each was read
| Source | How read |
|---|---|
| Stuetzle 2003, "Estimating the cluster tree of a density by analyzing the minimal spanning tree of a sample", *J. Classification* | [passages: §3 runt pruning, §3.1, example thresholds, end notes] |
| Stuetzle & Nugent 2010, "A generalized single linkage method for estimating the cluster tree of a density", *JCGS*, doi 10.1198/jcgs.2009.07049 | [passages: §5 excess mass, §6 start, §7 on the threshold] |
| Tepper et al. 2011, "Meaningful Clustered Forest", arXiv 1104.0651 | [passages: §2.2, §2.3] |
| Chaudhuri et al. 2014, "Consistent procedures for cluster tree estimation and pruning", arXiv 1406.1546 | [passages: §7 pruning rule and intuition] |
| Hartigan & Mohanty 1992, "The RUNT test for multimodality" | [search summary]; its critical values were **not found** |
| Uniform as the hardest one-hump case for the dip test (Hartigan & Hartigan 1985) | [search summary, from the diptest package page] |

OpenAlex was out of its daily budget; not used.

## 1. Same component elsewhere
- **Runt size** (Hartigan & Mohanty, used by Stuetzle): break all tree edges as long as this one or longer. The runt size is the smaller of the two pieces it joined. Large on both sides means two humps.
- **Runt excess mass** (Stuetzle & Nugent): the same, but each side counts only the points that **rise above the valley** between them. In their example it separates real splits from bumps better than size.
- **Their gap, in their words:** "It would be desirable to have an automatic method for determining an appropriate value for the threshold. We do not yet have such a method."

## 2. Different components for the same job
| Way | For | Against |
|---|---|---|
| **Runt excess mass, cut-off from luck data** | Simple, any shape, can say "no groups" | Needs a luck model |
| Tepper: edge lengths against a random background | Made for these trees, controls false finds | Its own background is uniform in a box; any dense lump is then "a cluster", also one single group. Not our question |
| Chaudhuri: rejoin pieces that meet slightly lower down | Proven, does not depend on size | Has a setting with no rule for its value |
| Kpotufe & von Luxburg 2011, arXiv 1105.0540 [passages, 2026-12-23 11:15]: the same idea on neighbour trees | The paper gives a value with a guarantee | **The guarantee is empty at our sizes** (our calculation, research log 2026-12-23 11:15) |
| Gap between cuts (EX2) | One line | 15 of 32, and never says "no groups" |

## 3. What we copy, and what is ours
**Copied:** runt excess mass. With our tree, density at a point is taken from the distance to its 5th neighbour, c. At an edge of length w in d features, one side with points i has excess mass = sum of (1 - (c_i / w)^d). The value of the split is the smaller side.
**Ours (not found in the sources):** the cut-off is the 95% point of the **largest** value over the whole tree when the data are **uniform**, with the same number of points and features. A flat density has no hump at all, so every bump in it is luck. That uniform is the *worst* one-hump case is known for the dip test in one feature; for this measure it is **our assumption**.
**One minute version:** two hills are real if both stand higher above the pass between them than bumps on flat ground ever do.

## 4. The check question, and what we expect to go wrong
Right piece? It answers both open questions (how many, and none) with one number per split, and its groups are nested, so they are levels.
- **Thin curves** (one ring, stripes): a line of points breaks more easily than a filled square, so the square is too kind a luck model. **Expect false groups on the one-ring data.**
- Humps inside a labelled group are real humps: it may find more groups than the labels (another level, not an error of the test).
- Touching groups without a pass between them cannot be found (s3, s4).
- Small groups in small sets may not beat the cut-off.

## Addition, 22:40: the published measure needs a repair before it can be tested against luck
Measured on made-up data only (`code/ex/try3.py`, 40 flat sets per size), before any benchmark score:
- On flat data the largest excess mass **grows with the number of points**: about 9 to 13% of n in 2 features, 5 to 7% in 3. So with a luck cut-off no group smaller than that can be found. With 25 made-up groups of 80 points it finds 2 to 8.
- **Why:** excess mass is a *total*. A large flat piece also "rises" a little above the edge that breaks it, and the total adds this up over all its points.
- **Repair (ours):** compare the side's *average* with that of flat ground, and scale by the root of its size, as for any mean: **z = (r0 - mean of (c_i / w)^d) x sqrt(points)**, the smaller side counts. r0 is the usual average on flat ground (.65 in 2 features, .68 in 3).
- On flat data the 95% point of z hardly grows (2 features: .96, .90, 1.12, 1.17 for 250 to 2,000 points). With it all 25 groups are found, in both tests, and one Gaussian, one skewed group and one long group stay one group (one draw each).
- One minute version: is each hill higher, on average, than flat ground would be, given how many points we measured it with?

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX3 | z (ours) and em (published), cut-off from flat data | z 9 to 10 of 32, em 11, always-H 14; false groups on empty data 5 of 35 (all single rings) against 30 | Good at "no groups"; bad at counting groups that are thin or curved. The luck model has to follow the shape of the data (E45). 100 luck sets are too few for a steady cut-off |
