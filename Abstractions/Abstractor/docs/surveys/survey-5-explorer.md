# Survey 5: the explorer (a method that moves through the space of abstractions)

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

2026-12-21. Continues [survey-4-search-by-descent.md](survey-4-search-by-descent.md).

How each source was read: **[sections]** = main sections read, not the whole paper; **[passages]**; **[abstract]**; **[title only]**; **[inference]** = my own reasoning. "I found none" means none in these searches. No experiment was run.

## 1. Verdict

| Question | Answer |
|---|---|
| Is "a space of abstractions you can move through" a real idea? | Yes. Built in 2011 (a person steers) and 2023 (an algorithm searches). |
| Is the explorer itself new? | **No.** Information Lattice Learning is already close to it. |
| What did I not find? | One method that searches automatically, finds levels, follows them over time, **and** checks its finds against luck. |
| Biggest danger | Searching many groupings always turns up a good-looking one. |

## 2. The two closest relatives

### Grimmer & King 2011: a map of groupings, steered by a person
[Paper](https://doi.org/10.1073/pnas.1018067108) [sections]
- Runs many clustering methods on one dataset. Each result is **one point**; similar groupings sit close together. A person moves around the map, and points in between are made by blending nearby groupings.
- Distance is the **variation of information**. They prove it is the only one that fits their three axioms.
- Size of the space: only 13 documents can be grouped in 27,644,437 ways. Trying everything is impossible.
- They argue a fully automatic version is infeasible, because "insightful" depends on the user and has no formula. **This is the strongest objection to our plan.**
- Our reply [inference]: we do not claim to find "insightful" boxes. We claim something smaller and testable: boxes that hold up better than chance, given a declared set of features. A person still judges usefulness.

### Information Lattice Learning (ILL), Yu, Evans & Varshney 2023: an algorithm that climbs
[Paper](https://doi.org/10.1613/jair.1.14277) [sections]; [2026 follow-up](https://arxiv.org/abs/2606.19366) [passages]
- An abstraction is a partition; all partitions form a lattice. Same starting point as ours.
- It builds candidate partitions first, from simple built-in ideas (order, sum, remainder, symmetry), **before seeing data**.
- Then it searches from the coarsest up. Each step adds the simple rule that explains the biggest remaining gap ("project" down, "lift" back up, compare).
- It uses the *antichain* rule: do not keep two abstractions where one is just a finer copy of the other.
- Result: from 370 chorales it explicitly recovered 66% of a music theory curriculum.
- They say that if no simple rule exists, ILL will show it. But a text search of the full paper found no mention of noise, statistical significance or a null model, so I found no test of whether a rule beats luck.
- 18 of the 23 topics it missed involve deeper structure **over time**.

### Side by side

| | Grimmer & King | ILL | Ours (plan) |
|---|---|---|---|
| Who steers | a person | greedy algorithm | algorithm |
| Candidates come from | existing clustering methods | built-in rules, no data | the data, by annealing |
| Several different views | yes | yes | yes |
| Levels | not the focus | order in the lattice | main goal |
| Change over time | no | weak point | later stage |
| Check against luck | suggests held-out data | none found | required |

## 3. A rival for step 1
[Bertoni & Valentini 2007](https://pmc.ncbi.nlm.nih.gov/articles/PMC1892076/) [sections]: projects the data randomly many times, clusters each copy, and keeps the numbers of groups that stay stable, using a chi-squared test. It can report **several levels at once**.

Two gaps: it starts at k = 2, so "one group only" is never an option; and its test asks "are these groupings equally stable?", not "is there any structure?". So it may report levels in empty data [inference; our test would check this]. **It must be a baseline**, beside average linkage + gap statistic.

[Kimes et al. 2017](https://doi.org/10.1111/biom.12647) [abstract]: significance testing for hierarchical clustering. Also a candidate baseline.

## 4. How to stay curious: quality diversity
Plain descent finds one answer. **Quality diversity** keeps an *archive*: the best answer of each different kind.
- [MAP-Elites, Mouret & Clune 2015](https://arxiv.org/abs/1504.04909) [title only]: the basic version, a grid with the best solution in each cell.
- [Differentiable QD, Fontaine & Nikolaidis 2021](https://arxiv.org/abs/2106.03894) [passages]: does it **with gradients**. One gradient improves the score, others push towards variety. This is the closest match to "gradient descent that finds *different* abstractions".
- [Cully & Demiris 2017](https://arxiv.org/abs/1708.09251) [abstract]: a common framework.

I searched for quality diversity applied to clustering and found none. That makes it a possible new piece, or a sign I missed it.

For us [inference]: grid axes = number of boxes × which features are used; score = how long a grouping lasts. A small grid can simply be filled by trying every cell. **Add QD only if the grid becomes too big**.

## 5. Building abstractions out of abstractions
- [DreamCoder, Ellis et al. 2020](https://arxiv.org/abs/2006.08381) [abstract]: solves problems, compresses the solutions into reusable concepts, and repeats, building layers.
- [Balogh 2026](https://arxiv.org/abs/2603.25975) [passages, single-author preprint]: the same idea on **events**. Compression alone finds about 11 basic event types (change of place, owner, feeling, want), and types learned on one dataset work on another. Relevant to box 3, "same event pattern". Caution: the before/after states came from a hand-made converter that already contains categories like location and possession, so part of the result may be built in [inference].

## 6. The luck trap
[Gao, Bien & Witten](https://arxiv.org/abs/2012.02936) [passages]: cluster pure noise into 3 groups, then test whether the groups differ. Ordinary tests say "yes" far too often. **Splitting into training and test halves does not fix it**, because the test points are still assigned to groups by their position.

This corrects a common reflex, including mine: "just hold out data" is not enough. What to do:
1. Make structure-free data of the same size and covariance.
2. Run the **whole explorer** on it, with every view and every zoom level.
3. Record the *best* score it finds there. Repeat many times.
4. Keep a real find only if it beats 95% of those best scores.

Because step 3 uses the best of the whole search, it covers "we looked in many places". It is only as good as the choice of structure-free data [inference].

[Gagolewski et al. 2022](https://arxiv.org/abs/2208.01261) [abstract]: many standard cluster-quality scores favour groupings that match experts poorly. So choose the score on made-up data and lock it.

## 7. The explorer, version 0

| Part | Choice |
|---|---|
| Position | (features used, zoom T, time window) |
| Moves | zoom; drop or combine features; next window |
| Compass | annealing loss (survey 4) |
| Memory | list of kept groupings; skip any with small variation of information to one already kept |
| Redundancy | several finer copies count as one ladder, not several finds (from ILL) |
| Reality check | section 6 |
| Output | a map of ladders per view, or **"none"** |

Build in stages; each must pass before the next: **(1)** zoom only, **(2)** several views, **(3)** time, **(4)** real data.

## 8. What we may honestly claim
- Not: "a new kind of maths" or "the first method to explore abstractions".
- Possible, if tests pass: "an explorer whose finds, including *none*, are checked against the luck of its own search, and followed over time".
- Useful even if it fails: how often existing methods report levels in data that has none.

## 9. Change to the proposed first test
Keep survey 4 §9, and add: Bertoni & Valentini as a second baseline; the section 6 check on the whole search. Still not locked, not run.

## 10. To read in full
1. ILL 2023, sections 4, 5 and 10. 2. Grimmer & King 2011 (short). 3. Gao, Bien & Witten, section 1.
