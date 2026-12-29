# Research plan: Resolving the Abstraction Problem Across Hierarchical Data Structures

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Started 2026-12-21. This file says how we work and which question comes next. Results live in each experiment file.

## The problem
Any algorithm can build a tree from any data, even noise. **Which levels of the tree are really there, where are they, and what does each forget?**

The rules behind the loop are in [LAB-RULES.md](../LAB-RULES.md).

## Working definition of a level (agreed with the owner, 2026-12-22)
**A level (an abstraction) is a property of a collection, never of a single item. It counts only if it can be told apart from a named luck model past a threshold fixed before the result is seen.** Anything below the threshold is *not measurable by this method*; that is not the same as *not real* (frog families are real in evolution but not visible in the calls).

| Part of the threshold | Question | Current form |
|---|---|---|
| Collection | Big enough to be a group? | Size ≥ 5; nodes with ≥ 10 items are tested |
| Beyond luck | Unlikely under the named luck model? | Kimes test, 5%, Gaussian luck (also flat, one-peak) |
| Clear border | Separated, not just denser? | Gap with width check (round 12: gap5, width 2.0, under test) |
| Stable | Survives zooming? | Lasting ≥ 0.7 |
| Repeats | Holds on new data or another branch? | Regroup test (T3); A11 later |

Every claim names its luck model. Next measurement: a **detection limit**, mapped on made-up data: the smallest group and weakest separation the rule can still see, by number of items and features (one point known: A10 round 5, groups under about 20 items are missed). Reports then say what could not have been seen ([Ideas-Queue](Ideas-Queue.md) I15).

## The loop
1. **Question.** One sentence, from a survey or from the last result.
2. **Develop.** Try designs on *development* data (its own random seeds). Everything tried is logged, including what failed.
3. **Lock.** Write the exact method, data, pass marks and what we already saw. Record a fingerprint (SHA-256) of the code.
4. **Confirm.** Run once on fresh seeds. No changes after seeing the result.
5. **Report.** Pass or fail, with uncertainty, next to simple baselines.
6. **Learn.** What the result says about the problem, and the next question.

Exploratory findings are labelled exploratory. A failed test stays failed; a new idea gets a new number.

## Dimensions of the problem space
What can vary, and so what a claim must state:

| Dimension | From easy to hard |
|---|---|
| Separation | boxes far apart → touching |
| Depth | 0, 1, 2, 3 levels |
| Features | 2 → many |
| Items | many → few |
| Shape of empty data | round blob → stretched, flat, skewed, ring |
| Structure | tree → several views → overlapping |
| Time | fixed → changing |
| Completeness | all features → one missing |

## Parts that can be swapped
| Part | Choices |
|---|---|
| Tree builder | single, complete, average, Ward linkage; annealing |
| Strength of a level | how long the grouping lasts as we zoom |
| Luck model (null) | Gaussian with the same covariance; flat box; both |
| Decision | raw strength; strength compared with luck at the same number of boxes |

## Stages
| Stage | Question | Experiment |
|---|---|---|
| 1 | Zoom only: can we find real levels, and say "none"? | A09 |
| 2 | Several views of the same data | later |
| 3 | Levels over time | later |
| 4 | Did a level drop something it still needed? (survey 6 §11) | later |
| 5 | Real data | A10 (frogs, loop 3), system v1 to v1.3 (loops 4, 5: 9-set panel, 4 fresh sets, Zoo, HAR, DSA, gas). **Development, done 2026-12-22** ([loop-5 log](experiment-log-loop5.md)) |
| 6 | Same levels across branches (the core question) | A11 draft; loop 5 X31 to X34, X78 to X87: mutual transfer lets 0 of 64 false groups through. **Development** |
| 7 | Benchmark target: 99% of the Gagolewski battery without k (owner, 13:22) | A12 (sent 19:24), then [loop plan 5](loop-plan-5-target-2026-12-22.md) |

A stage starts only when the one before it has an answer, pass or fail. (2026-12-22: stage 1 passed with A09 on 2026-12-21; stages 2 to 4 were skipped in favour of real data at the owner's direction during loops 3 to 5; they remain open.)

### How the definition table is applied today (updated 2026-12-22 19:35, system v1.3)
| Part of the threshold | Form in v1.3 | Evidence |
|---|---|---|
| Collection | Nodes with ≥ 10 items tested; groups ≥ 5 | unchanged |
| Beyond luck | Kimes-style test against a Gaussian with the node's own eigenvalues, in the node's directions **and** all features; Meinshausen bar | X6, X13, X19, X24 |
| Clear border | Now a label, not a gate: **island** (one-hump test) or tendency | X26, X27 |
| Stable | Label **replicated** (both random halves find it) and **agrees** (found under sd and nn scales); evidence count 0 to 3 | X28 to X30, X53, X55, X61 to X77 |
| Repeats | `transfer()`: mutual nearest-neighbour carrying to another branch | X31 to X33, X78 to X87 |
