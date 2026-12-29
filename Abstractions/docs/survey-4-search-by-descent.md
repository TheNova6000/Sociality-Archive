# Survey 4: can gradient descent search for abstractions, over time?

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-21. Continues [survey-3](survey-3-general.md). The idea: make boxes soft, define a loss, go downhill, and let different abstractions appear; then follow them over time.

How each source was read: **[passages]** selected full-text passages; **[abstract]** abstract or search summary only; **[inference]** our own reasoning, not from a source. Nothing was read in full. "I found none" means none in these searches.

## 1. Verdict
| Piece | State |
|---|---|
| Soft boxes + a zoom knob T, boxes split as T falls | Known since 1990 (§2) |
| Gradient descent directly on trees | Known since 2019 (§3) |
| Finding several different groupings of the same data | Known (§4) |
| Following groups over time | Known (§5) |
| Near decomposability used for clustering | Known since 2010 (§6) |
| **All of these in one method, able to answer "no level here", tested in several fields** | **I found none** (§8) |

## 2. The zoom knob: deterministic annealing
Loss F = detail lost − T × (spread of the soft memberships). High T: one box. Lower T: boxes split at critical values.

- [Rose, Gurewitz & Fox 1990](https://doi.org/10.1103/PhysRevLett.65.945) [abstract] and [Rose 1998](https://doi.org/10.1109/5.726788) [cited in the papers below]: derive the critical temperatures at which clusters split.
- **The split rule.** For squared distance, a box with covariance C is stable while λmax(C) < T/2, so it splits at **T = 2·λmax(C)**, along the top eigenvector. Stated in [Srivastava et al. 2018](https://arxiv.org/abs/1811.00102) and [Bayati et al. 2026](https://arxiv.org/abs/2611.22000) [passages].
- **Persistence.** Srivastava et al. score a grouping by how long it lasts: v(k) = log β_k − log β_(k−1), with β = 1/T. In their examples both 3 super-groups and 9 sub-groups last long: two levels in one dataset.
- [Bonnaire et al. 2021](https://arxiv.org/abs/2010.07955) [passages]: closest to "find all the levels". On made-up data it recovers 3 large groups, then 10 small ones, and reads off their sizes. Only the first split is computed exactly; later ones are approximate.
- [Still & Bialek 2003](https://arxiv.org/abs/physics/0303011) [abstract]: with limited data there is a lowest useful T. Below it you fit noise.

### A split alone proves nothing
The rule T = 2·λmax(C) uses only the spread of the data. **One shapeless blob also has a spread, so it also splits** [inference from the rule]. This corrects our earlier claim that "a split is the boundary". Bonnaire et al. show the difference: after a real split the box's size drops ("bounce"); a split inside one true cluster does not drop that way and the curve crosses the line. So the evidence for a level is:
1. a long stretch without splits, **and**
2. longer than the longest stretch in structure-free data of the same size and spread.

Srivastava's rule picks the k with the largest v(k), so by itself it always names a winner; it has no answer "none" in the passages read.

The order of splits also depends on feature scaling: multiply one feature by 10 and it splits first [inference]. Scaling is part of "what may be forgotten" and must be declared.

## 3. Gradient descent on hierarchies
- [Chierchia & Perret 2019](https://arxiv.org/abs/1905.10566) [passages]: fits an **ultrametric** (our tree) by gradient descent. Performs about as well as Ward's method. No guarantee of the best answer.
- [Monath et al. 2019](https://doi.org/10.1145/3292500.3330997) [title only] and [Chami et al. 2020](https://arxiv.org/abs/2010.00402) [abstract]: place a tree in hyperbolic (curved) space and descend. Chami et al. prove the best soft answer is close to the best tree.
- [HyperTree 2026](https://arxiv.org/abs/2612.02190) [abstract]: scales this to large image sets.
- [Saxe, McClelland & Ganguli 2019](https://arxiv.org/abs/1810.10531) [passages]: **the closest match to "gradient descent over abstraction over time".** When a deep linear network learns from hierarchical data, it learns broad distinctions first, then finer ones, in sudden stages. The timing is set by the singular values of the data. A shallow network learns them nearly all at once. So the *training history* itself can show the levels.

**Honest note:** annealing is usually run with repeated averaging steps (EM, like soft k-means), not plain gradient descent. Both go downhill on the same loss. Start with the averaging version: simpler, no step size to tune.

### Getting stuck
[Jin et al. 2016](https://arxiv.org/abs/1609.00978) [abstract]: even with well-separated groups, random starts reach a bad answer with probability approaching 1 as the number of groups grows. So **two runs that differ are not two abstractions**; one may just be stuck. Starting from high T reduces dependence on the start, but does not remove it in general.

## 4. Finding different abstractions of the same data
- [Niu, Dy & Jordan 2014](https://doi.org/10.1109/TPAMI.2013.180) [abstract]: finds alternative groupings one after another, each in its own subspace.
- [Wang et al. 2019 (MISC)](https://arxiv.org/abs/1905.04191) [abstract]: looks for statistically independent subspaces, then groups inside each.
- [Leiber et al. 2023 (AutoNR)](https://arxiv.org/abs/2312.11952) [passages]: the same letter images group by letter, by colour, or by marked corner. Finds the number of views and groups by shortest description, without being told. Each view gets a flat grouping, not a ladder. It allows a "noise space" with no groups, so it can say "nothing here" for a subspace.
- [Witten & Tibshirani 2010](https://doi.org/10.1198/jasa.2010.tm09415) [title only]: learning feature weights for clustering.

Best rule for "different": two groupings are different when knowing one tells you little about the other (low mutual information).

## 5. Over time
- [Chakrabarti et al. 2006](https://doi.org/10.1145/1150402.1150467) [title only] started "evolutionary clustering"; later work commonly adds a penalty for changing too fast ([Xu et al. 2011](https://arxiv.org/abs/1104.1990) [abstract]).
- [Bayati et al. 2026](https://arxiv.org/abs/2611.22000) [passages]: gives an exact condition for when shifting data must cause a **split or a merge** at a fixed T, using the same λmax rule. This is the maths of "order → disorder → order" at one zoom level. Their labels and T are fixed; they don't search for levels.

**Trap** [inference]: starting each month from last month's boxes, or adding a smoothness penalty, makes boxes look stable because we pushed them to. Always run each month from scratch too, and compare.

## 6. Near decomposability
- [Simon & Ando 1961](https://doi.org/10.2307/1909285) (exists; described through the papers below): strong links inside blocks, weak links between. Blocks settle inside first, then move as units.
- [Meyer & Wessell 2010](https://arxiv.org/abs/1008.1758) [passages]: runs the theory backwards, watching how a random walk settles to find the blocks. They warn that ordinary Euclidean and cosine similarities bunch in the middle and often do not give a nearly decomposable matrix; they combine many clusterings instead.
- [Sinha & Poria 2011](https://arxiv.org/abs/1110.2906) [abstract]: in a model network with nested modules, there are as many separate time scales as levels.
- [Shpak et al. 2004](https://arxiv.org/abs/q-bio/0403030) [abstract]: for some evolutionary systems the condition is hard to meet. **It is a property to test, not a law about all data.** (So "theorem" applies to systems that already have the block structure.)

## 7. The method, corrected
1. Declare the features and their scaling.
2. Anneal from high T down; record every split and how long each grouping lasts.
3. Do the same on structure-free data with the same size and covariance, many times. Keep only stretches longer than those.
4. To find another view: penalise mutual information with views already found, and repeat steps 2 and 3.
5. Per time window: run from scratch **and** from last window's boxes. Report a split or merge only if both agree.
6. Cross-check with a second route: eigenvalue drops of the random walk (§6). Two routes agreeing is stronger than one.

## 8. What would be new
I found none that does steps 2 to 5 together. The nearest are Bonnaire (levels, one view, no time), Leiber (many views, no levels, no time) and Bayati (time, no search for levels). The honest claim is "a combination with a proper no-level answer, tested across fields", not a new kind of maths.

## 9. First test (proposal, not locked, not run)
All made-up data, NumPy only, no neural network.

| Data | Right answer |
|---|---|
| 3 nested levels | finds all 3 |
| one round blob | **0 levels** |
| evenly spread points | **0 levels** |
| one stretched blob | **0 levels** (catches the λmax trap) |
| two independent groupings (colour × shape) | 2 views |
| 3 levels, one box splits at month 6 | split found at month 6 |

Draft marks, to be agreed: right on ≥ 90% of planted sets; false levels on ≤ 5% of empty sets. Compare against average linkage with the gap statistic ([Tibshirani et al. 2001](https://doi.org/10.1111/1467-9868.00293) [known]). If the simple baseline does as well, we use the baseline.

## 10. To read in full
1. Bonnaire et al. 2021. 2. Srivastava et al. 2018 (short, close to our syllabus: eigenvalues of a covariance matrix). 3. Saxe et al. 2019, section 2.
