# C101. Every part has its own spread

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch the differentiation term. *Watch out:* own spreads make it easier to invent groups; the price and the test on empty data are the point.

Opened 2026-12-27 14:59. The owner: *"Yes, plan it"*. Idea I142, from EX45 ([C100](C100-real-movement.md)): on real people the ladder reached .62, a textbook mixture .81.

## 1. The suspicion, checked by formula
The ladder gives all parts **one common spread**. Lying still is tight, running is wide. Two equal groups, spreads 1 and s, a distance apart; bits gained an item (the name costs up to 1):
| Apart, s | common spread | own spread |
|---|---|---|
| 4, s = 1 | 1.16 | 1.16 |
| 4, s = 2 | .69 | .85 |
| 4, s = 4 | **.28** | **.82** |
| 6, s = 4 | **.52** | **1.06** |

One wide part hides the tight one. Own spreads give much of it back, and nothing changes when the spreads are equal.

## 2. Why the textbook mixture finds groups everywhere (it did in 80 of 80 copies)
It has own spreads, **but it takes the columns as independent.** Five columns that move together: it believes that cutting one bell in the middle saves **3.65 bits** an item. A name of one bit can never save more than one. Every column counts the same news again. It also ignores the past. *Formula; the link to EX45 is our reading, not tested on its own.*
So: take the own spread, leave the independence.

## 3. The change
**a) Differentiation.** Each part gets **one number more: how tight it is.** Its spread is this number times the common shape.
> gain = ½ m log₂ det(T given P) − [ ½ m log₂ det(S) + ½ r Σ mᵢ log₂ sᵢ ]

S = common shape given the past, sᵢ = tightness of part i, r = directions, mᵢ = its steps. With all sᵢ = 1 it is the old equation.
**b) Price.** ½ log₂ mᵢ for every part's number, less the one of the whole; and 1 bit to say which of the two pictures is used. The shorter description wins, so equal spreads lose at most that bit.
**c) Pulling back** uses the same number: distance from a tight middle weighs more. A part may not be tighter than a twentieth of the common spread, else a few equal items look infinitely good (a known fault).
*Why not a whole own shape for each part?* Nine parts in eight directions would cost about 960 bits, more than all their places (640).

## 4. Sources
| Source | What it gives | Read |
|---|---|---|
| Teixeira and others 2026, 2612.11344 | with own spreads the likelihood has no upper limit for any sample; a common spread repairs it. Hence our floor | [abstract] |
| Feng and McCulloch 1994, pmid 7786997 | the number of groups with unequal spreads is a hard, open testing problem | [abstract] |
| Baudry, Raftery and others 2010, PMC2953822 | BIC cuts one group that is no bell into several bells | [abstract] |
| Fox and others 2009, 0905.2592 | state models with a free number of states make too many and switch too fast; a "sticky" price helps. Our price of a change does this work | [abstract] |
| Punzo and others 2014, 1405.0377 | a family between one common spread and all free; ours, "same shape, own size", is one of its members | [abstract] |

**Not ours:** all of these parts.

## 5. EX46: plan, made-up data first
The 16 people of EX45 are now seen; they judge nothing any more. Real data come back with **new** people, only if this passes.
**Data, fresh seed 8407, 40 sets each:** the twelve kinds of before, and three new ones with **unequal** spreads: `wide`, `wide1`, `wide2` (as `easy`, `medium`, `medium2`, but in every slow state one fast state is half as wide and one twice as wide).
| Arm | What |
|---|---|
| ONCE | Abstractor |
| OWN | the ladder of EX44 |
| GAIN | own spread in the gain only |
| **WIDE** | own spread in the gain and in pulling back |

**Marks, set by the owner's yes 2026-12-27 15:00, before any run; they do not move**
| Mark | |
|---|---|
| **S1** | WIDE invents in at most **4 of 40** sets of each of `white`, `memory`, `walk`, `wave`, `trend` |
| **S2** | on the three unequal kinds the fit of the fast states is above OWN (whole 95% interval above 0) |
| **S3** | on the six equal kinds it is not lower than OWN by more than .02 (whole 95% interval) |
| **S4** | at most **18** boxes on average over the nine kinds with groups |

`bursts` is reported; it will likely get worse (OWN: 9 of 40), since calm and burst do differ in spread.
**Predictions:** S1 65%, S2 80%, S3 75%, S4 85%; all four 40%.
**Pre-mortem:** (1) in a walk a few blocks may look tight by chance. (2) The start is still Ward, which likes parts of equal width and cuts the wide one. (3) The number is counted in the directions of the middles only; two states at one place that differ only in spread stay unseen. (4) If S2 passes, that is on data made to have this very fault; it says nothing yet about people.

## 6. What we learned and what it changes
| We learned | Change |
|---|---|
| one wide part hides a tight one | own spread, one number a part |
| treating columns as independent invents groups | kept out |
| the 16 people are used up | next real test needs others |

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| formulas, 2026-12-27 | does own spread help? | 4 apart, one 4 times wider: .28 to .82 bits | the plan |
| EX46, trial | faults and time | 30 sets in 63 s, no faults; no verdict | goes on |
| **EX46**, 600 sets | own spread | **passed, all four marks:** 0 of 200 invented, small groups of unequal width +.058, equal ones unchanged. **Cost, no mark:** big groups -.049 on unequal data, `bursts` 25 of 40 | gain and price kept; the pulling back with own spread only after the loss of the big groups is understood |
