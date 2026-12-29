# C97. The ladder both ways: pulling stray items back, and judging a box by its best division

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-27. The owner: *"a recursion of both decomposability high and low just like i explained the first day order and disorder"*, then *"do the research and continue the implementation"*. Repairs [C96](C96-two-forces-one-equation.md), section 9.

*Names since 2026-12-27 14:01 ([survey 14](../survey-14-the-two-forces.md)): order = **differentiation**, ties torn = **integration**, price = **boundary cost**, height = **decomposability**.*

## 1. Why EX42 missed real groups: my first reason was mostly wrong
In C96 I wrote that a cut looks poor because it is judged alone. Checked with exact formulas (endless data, true groups, 20 draws of the centres; nothing simulated), two past steps:
| Height of the true | easy | medium | hard | easy2 | medium2 | hard2 |
|---|---|---|---|---|---|---|
| first cut: one slow state against two | 1.73 | 1.67 | **1.50** | 1.94 | 1.66 | 1.25 |
| three slow states at once | 2.30 | 2.17 | 1.83 | 2.55 | 2.15 | 1.56 |
| nine fast states at once | 2.44 | 1.64 | 1.18 | 2.68 | 1.80 | 1.24 |

So a **clean** first cut passes 1 everywhere, even alone. The trial measured .47 to .67 on `hard`. The cut itself was not clean.

**The cause: stray names.** Two places 4 apart, seldom left, a share of the steps named wrongly (formula):
| Steps with a wrong name | 0 | 1% | 3% | 5% |
|---|---|---|---|---|
| height | **2.0** | **.96** | .40 | .23 |

Each stray step looks like a jump out and a jump back: two changes are paid that never happened. Ward does not know the order of time, so it makes such strays whenever groups touch.

## 2. The repair: the same two forces, one level lower
**a) Pull stray items back.** Each step gets the name that costs least: *distance from the middle of its box* **plus** *the price of a change*. Solved exactly from first step to last and back again (dynamic programming); then the middles are taken anew; five rounds at most. The price of a change is not chosen by us: it is −log₂ of how often changes happen.

**b) Judge a box by its best division.** A box is one whole only if **no** division of it into 2, 3, ... 9 parts has a height above 1. All parts are counted together, in the space spanned by their middles. The smallest number of parts that pays is taken, then the same inside. Going down asks *can it be divided?*; the best division tells the box above *it should have been*.

> **height = (order − ties torn) / price**, now for k parts:
> order − ties = ½ m log₂( det T given the past / det W given the past )
> price = m · ( H(c) + c · log₂(k − 1) ) + (k − 1) · ½ d log₂ n &nbsp;&nbsp; *(c = share of steps with a change)*

**Why the best of many cuts is no cheat (better than C96, section 4):** the names are paid for in full before the data are described. So names and data together are one message, and a message cannot be shorter on average than the true whole allows, **however the names were found.** What remains inexact: the price for the place of the middles, and the picture of the whole as a bell.

## 3. Sources
| Source | What it gives | Read |
|---|---|---|
| **Bemporad, Breschi, Piga, Boyd 2018, Fitting Jump Models, 1711.09220** | alternate: middles, then the best row of names by dynamic programming; without a price for jumps it is k-means; hidden Markov models are a special case. **This is our step a)** | [passages] |
| Cortese and Pievatolo 2025, 2509.26029; Shu 2024, 2402.05272 | such models in use; the price of a jump is chosen by hand or by testing. **Ours comes from the bits** | [abstract] |
| Willems, Shtarkov, Tjalkens 1995, context tree weighting, doi 10.1109/18.382012 | at every node of a tree: whole or divided, weighed recursively, in bits | [abstract] |
| Veness and others 2012, 1211.0587 | the same for pieces of a series | [abstract] |
| Blundell, Teh, Heller 2012, Bayesian Rose Trees, 1203.3468 | boxes with any number of parts, better than two always | [abstract] |
| Pruning a decision tree from below (Breiman 1984) | whole or divided, decided on the way up | [known, not re-read] |

**Not new:** a) and b) each. **Not found** in these four searches: the price of a jump and the yes or no from one and the same bits, on every level of a tree.

## 4. What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| 1% stray names halve the height | formula | pull stray items back |
| my reason in C96 was a guess and mostly wrong | formula | **sums first, reasons later** |
| three parts at once stand higher than the first cut | formula | up to nine parts are tried |
| nothing was invented in 12 empty sets | EX42, trial | the line stays at 1; it is not moved |
| the price of the place weighs much for seldom changes | formula: 3.3 without, 1.5 with | stays; it is honest |

## 5. EX43: plan
**Question:** does the ladder both ways find the real groups as well as Abstractor, and still invent none?
**Data:** the twelve kinds of EX41, fresh seed **8404**, 40 sets each.
| Arm | What | Tells |
|---|---|---|
| ONCE | Abstractor as it is | |
| TWO | EX42's version | the step before |
| HOLD | with a), two parts only | does pulling back do it alone? |
| **BOTH** | with a) and b) | candidate |

**Marks, set by the owner's yes 2026-12-27 14:05, before any run; they do not move**
| Mark | |
|---|---|
| **F1** | BOTH invents in at most **4 of 40** sets of each of `white`, `memory`, `walk`, `wave` |
| **F2** | fit of the fast states not lower than Abstractor's by more than .03 (whole 95% interval) |
| **F3** | at most **24** groups on average where 16 are true |
| **F4** | fit of BOTH above TWO, whole 95% interval above 0 |

**Predictions:** F1 60%, F2 40%, F3 75%, F4 90%; all four 25%. By the formula `easy` to `hard2` can all be found in principle; the start from Ward may be too poor on `hard` and `hard2`. HOLD does most of the work.
**Pre-mortem:** (1) pulling back makes tidy blocks out of anything smooth; in walks a block is cheap to name, so F1 is the risk. (2) Inside a slow state little data is left, and two past steps in up to eight directions eat it. (3) The start is still Ward. (4) If the smallest paying number is two, a true three-way box is cut in two steps; the fit does not mind.
**Cost:** more than EX42 because of a); to be seen in the trial.

EX40 to EX42 were three misses. Rule 8 (stop and talk) was kept: the owner heard the reasons and decided to go on.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| formulas, 2026-12-27 | why EX42 missed real groups | clean cuts pass 1 everywhere; 1% strays halve the height | the repair a) |
| EX43, trial | faults and time | 24 sets in 29 s, no faults; no verdict | goes on |
| **EX43**, 480 sets | ladder both ways | F1 passed (0 of 160 invented; Abstractor 93), **F2 not passed** (-.027, down to -.036), F3 and F4 passed | **not passed, not in the library**; no invented groups in time data is kept as a finding; the lower level is lost too often |
