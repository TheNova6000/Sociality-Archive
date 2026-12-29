# The tree: the maths of abstraction

> **Guide.** *What:* The mathematics, with one worked example. *Use it when* you study or explain the maths. *Watch out:* check examples by hand after a change.

Date: 2026-12-21. Everything here uses sets, relations, matrices and trees: Year 1–2 discrete maths, linear algebra and DSA.

## 1. A level is a partition
Take the set of articles **X**. A *level* says which articles count as "the same thing" at that level.
- "Same thing" must be an **equivalence relation**: reflexive (a ~ a), symmetric (a ~ b ⇒ b ~ a), transitive (a ~ b and b ~ c ⇒ a ~ c).
- An equivalence relation is the same as a **partition** of X: groups that don't overlap and cover everything.

| Level | "Same thing" means | Group is called |
|---|---|---|
| 0 | the same article | article |
| 1 | the same text, copied | bundle |
| 2 | the same happening | event |
| 3 | happenings that continue each other | story |

**Transitivity is the hard part.** Our similarity scores are pairwise and not transitive: a ≈ b and b ≈ c doesn't make a ≈ c. Every grouping method is a way of forcing transitivity. Taking all chains (a ≈ b ≈ c ⇒ one group) is **connected components**, which is **single linkage**, which is **Kruskal's minimum spanning tree stopped early** (Gower & Ross 1969). In code: union-find.

## 2. Levels nest: the refinement order
Partition P is **finer** than Q (P ≤ Q) when every group of P sits inside one group of Q. Example: bundles ≤ events, because copies of one text report one happening.
- All partitions of X, ordered by "finer than", form a **lattice**: any two have a coarsest common refinement (meet: intersect the groups) and a finest common coarsening (join: merge overlapping groups until stable).
- Our ladder is a **chain** in that lattice: P₀ ≤ P₁ ≤ P₂ ≤ P₃.

## 3. A chain of partitions is a tree, and a tree is an ultrametric
Draw every group as a node, and connect each group to the group above that contains it. A chain of nested partitions becomes a rooted **tree** (a dendrogram): leaves are articles, the height of a node is its level.

Now define a distance between two articles:

> d(a, b) = the lowest level at which a and b are in the same group.

This d is an **ultrametric**: besides the usual distance rules it obeys the *strong triangle inequality*

> d(a, c) ≤ max( d(a, b), d(b, c) )

In words: if a and b are the same event, and b and c are the same event, then a and c are the same event. Johnson (1967) showed the two are the same object: every dendrogram gives an ultrametric and every ultrametric gives a dendrogram. **So the whole abstraction tree can be stored as one n × n matrix of levels**, and cutting the tree at height h gives the partition "d(a, b) ≤ h".

How tree-like is real data? Build a tree from measured distances, read off the tree's own distances (the *cophenetic* distances), and correlate the two: the **cophenetic correlation** (Sokal & Rohlf 1962; `scipy.cluster.hierarchy.cophenet`). 1.0 means the data is perfectly a tree.

## 4. The same thing as matrices
For a partition of n items into k groups, the **membership matrix** H is n × k with H[i, g] = 1 when item i is in group g. Each row has exactly one 1.
- **Same-group matrix:** S = H Hᵀ (n × n). S[i, j] = 1 when i and j share a group. After sorting items by group, S is block-diagonal, which is what transitivity looks like.
- **Nesting:** bundles ≤ events exactly when there is a 0/1 matrix M (bundles × events, one 1 per row) with H_event = H_bundle · M. The whole tree is a product of such matrices: H_story = H_bundle · M_be · M_es.
- **Going up = multiplying by Hᵀ.** If v holds a number per article, Hᵀv holds the total per group.
- **Nesting check:** C = H_bundleᵀ H_event counts, for each bundle, its articles in each event. Levels nest exactly when every row of C has one non-zero entry.

### Worked example (made up, shaped like our data)
| Article | Paper | Text | Bundle | Event | Story |
|---|---|---|---|---|---|
| a1 | The Hindu | PTI copy | B1 | E1: HC allows by-election | S1: Khairatabad by-election |
| a2 | Telangana Today | same PTI copy | B1 | E1 | S1 |
| a3 | Siasat | own report | B2 | E1 | S1 |
| a4 | Hans India | own report | B3 | E2: nominations open | S1 |
| a5 | Telangana Today | own report | B4 | E3: no new Nipah cases | S2 |

Matrices:
```
H_bundle (5×4)   M_be (4×3)   M_es (3×2)
a1 1 0 0 0       B1 1 0 0     E1 1 0
a2 1 0 0 0       B2 1 0 0     E2 1 0
a3 0 1 0 0       B3 0 1 0     E3 0 1
a4 0 0 1 0       B4 0 0 1
a5 0 0 0 1
```
- Articles per event = column sums of H_bundle·M_be = (3, 1, 1).
- **Independent texts per event** = column sums of M_be = (2, 1, 1). E1 has three articles but only two independent texts, because a1 and a2 are one copy. This is the rule "copies aren't confirmations" ([Rules](../../documentation/Rules.md) §3), and it is just counting at the bundle level instead of the article level.
- Papers per event: with O the article × paper 0/1 matrix, (H_eventᵀ O > 0) summed per row gives E1 → 3 papers.

Ultrametric (levels: 0 article, 1 bundle, 2 event, 3 story, 4 nothing shared):
```
     a1 a2 a3 a4 a5
a1    0  1  2  3  4
a2    1  0  2  3  4
a3    2  2  0  3  4
a4    3  3  3  0  4
a5    4  4  4  4  0
```
Check one triple: d(a1, a4) = 3 ≤ max(d(a1, a3), d(a3, a4)) = max(2, 3) = 3. ✓

## 5. Choosing and scoring a tree
- **One cut, one threshold.** 012 cuts an average-link tree at similarity 0.30. Kleinberg (2002) proved that no flat grouping rule can have all three of: *scale invariance* (multiplying every distance by a constant changes nothing), *richness* (any grouping is reachable by some distances) and *consistency* (pulling group members closer and pushing groups apart changes nothing). Any single cut gives one of them up.
- **Whole tree, no cut.** Carlsson & Mémoli (2010) showed that when the output is a tree instead of one partition, the impossibility goes away: under their axioms single linkage is the unique method, and it is stable under small changes to the distances. **The catch:** single linkage *chains* (a≈b≈c≈d joins a and d even when they are far apart), which is exactly the "follow-ups joined days later" failure we found in [deep-dive-miranda](../../documentation/1-ds-math/1c-events/deep-dive-miranda.md). Our fix, fading similarity with time, changes the distances rather than the method.
- **Scoring a whole tree.** Dasgupta (2016): cost(T) = Σ over pairs w(i, j) · (number of leaves under the lowest common ancestor of i and j). Similar pairs should meet low in the tree. Finding the best tree is NP-hard; splitting top-down gives an approximation.
- **Where to cut.** Information-based rules choose the level where extra detail stops paying for itself: minimum description length (Rissanen 1978); the agglomerative information bottleneck (Slonim & Tishby 1999) builds a tree by merging documents that lose the least information about their words.

## 6. When it is not a tree
A tree forces every item to have exactly one parent. News breaks that:
- **One article, two events:** a "news in brief" round-up.
- **Sub-events:** a festival contains a procession (HiEve, Glavaš et al. 2014).
- **Partly the same:** Hovy et al. (2013) separate full identity, non-identity and **quasi-identity** (membership and sub-event relations).
- **Facts are shared, not split:** one claim ("50 stab wounds") appears in many articles, and one article holds many claims. Articles × facts is a many-to-many relation; its natural structure is a **concept lattice** (Formal Concept Analysis, Ganter & Wille 1999), not a tree.

So the general object is a **partial order** (a directed acyclic graph of "is part of"), and the tree is the special case where every node has one parent. Plan: keep the tree as the main structure because it is simple, fast and testable, and record exceptions as extra "also part of" links. How often exceptions happen is an open question ([A03](../experiments/A03-not-a-tree.md)).
