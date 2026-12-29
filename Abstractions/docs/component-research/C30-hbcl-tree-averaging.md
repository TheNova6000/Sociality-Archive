# C30. What HBCL gives us: averaging over every way to cut a tree (research card, 2026-12-23)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

**Why:** the owner pointed to their own systems, HBCL and Bay's Experiment Lab, and asked how to use them here. They also said a language model is not the right tool for a linear-algebra system. **Agreed: we take the mathematics, not the word predictor.** State: research, no plan and no build yet.

## Sources and how each was read
| Source | How read |
|---|---|
| HBCL (`Year 2/Term 1/Hiearchical Bayesian Context Latice-research`, read-only): README, `Recursive-Switching-Theorem.md`, `Math-Foundations.md` §5, headers of 12 code files | [full, passages, headers] |
| Bay's lab: `docs/System.md`, hypotheses, `memory.py` and `blackboard.py` (first part) | [passages] |
| Heller & Ghahramani 2005, "Bayesian hierarchical clustering", ICML | [sections 1 to 3 read] |
| Lhéritier & Cazals 2019, k-d tree + switching, NeurIPS, arXiv 1901.07662 | [abstract and introduction] |
| Bayesian rose trees; exact sums over trees (arXiv 2002.11661) | [search summary] |

## 1. The same formula in both worlds
**Context tree weighting** (HBCL, `estimators/ctw.py`; Willems et al. 1995): for a node *s* of the tree

    P(s) = ½ · P_one(s) + ½ · P(left) · P(right)

**Bayesian hierarchical clustering** (their equation 2): for a node *k* of a clustering tree

    P(k) = π · P_one(k) + (1 − π) · P(left) · P(right)

Same recursion. In words: *either everything below this node is one group, or it is split, and then each side is asked the same question.* One pass from the leaves to the root adds up **every possible way of cutting the tree**: exponentially many, at the cost of one visit per node.

## 2. What that gives our system
| Our problem | What the recursion gives |
|---|---|
| number of groups (6 of 15 failures) | not chosen: every cut is weighed, and the best or the average is read off |
| "no groups" | the probability that the root is one group |
| levels | the probability of each node being a group. With a zoom knob on the evidence (a power β), the best cut moves from coarse to fine; cuts that last over a range of β are candidates for levels. *This last step is our idea, not from these papers.* |
| explaining an answer | each number is the probability of a named statement, as in HBCL |

**It fits what we have:** we already build trees (Ward, Lumbermark, HDBSCAN) and today decide each split alone. This decides them together.

## 3. Other parts of HBCL and the lab
| Part | Possible use | Verdict |
|---|---|---|
| Switching between experts, with a bound against the best one | weigh several trees or methods | later; needs each method to give probabilities of the same points |
| Evidence gate: trust an expert by how much evidence it has here | trust density methods less with few points or many features | near to EX11's judge; compare later |
| Nearest contexts vote | neighbours vote "same group?" | same idea as C29 |
| Brown clustering (merging by mutual information) | grouping words or categories | **we already own an information-based clustering method**; for text, not for points |
| Session memory as a graph, with forgetting | news over time: claims, causes, beliefs | for the main Sociality project, not the battery |
| Word prediction itself | none for tables of numbers | not used |

## 4. The check question, and what may go wrong
*Is this the right piece?* Yes for "which cut", no for "which tree": a bad tree stays bad.
1. **The model of "one group" decides everything.** With a Gaussian, a ring is many groups. It needs a node model for shapes: the hard part, still to be researched.
2. **HBCL already met the main trap:** mixing nodes that did not see the same data gave "probabilities" above 1. Both sides of the formula must be densities of exactly the same points in the same units. Test: the sums must agree with brute force on tiny data.
3. **The tree is built from the same points,** so evidence for splits is too kind. Our luck test stays necessary.
4. The prior π sets the usual number of groups; it must be fixed before testing.
5. HBCL's own theorem note says: "derived, not yet reviewed", and safe is not the same as useful.

## 5. Added 2026-12-23 04:18: a candidate for "one group of any shape"
**Bayesian Blocks** (Scargle 2001, arXiv math/0111128) [sections 1 to 6 read]. For a region with N points and volume V, whatever its shape:

    P(region has one even density) = N! (V − N)! / (V + 1)!        V counted in smallest cells

Only N and V matter, so it can stand in the place of P_one in the recursion. Scargle also names averaging over all models as an option.
**Open problems, to settle before a plan:**
1. *Even density is not the same as one group.* A Gaussian group is several blocks around a peak. Needed: "one hump" = blocks that fall away from one centre.
2. *Volume with many features:* cells around points cannot be computed there; a volume from neighbour distances with the local dimension (as in EX5) is a substitute with its own errors.
3. *Volumes come from the same points,* which favours splitting. Check on flat data first.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
