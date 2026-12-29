# C103. Two ways of pulling back, and the shorter description wins

> **Guide.** *What:* Card of one component: cause, repair, plan, result. *Use it when* you touch the pulling back of stray items. *Watch out:* the repair was found on the sets of EX46; only fresh sets can judge it.

Opened 2026-12-27 15:43. The owner: *"Time data first"*. Repairs the cost found in EX46 ([C101](C101-own-spread.md)): with own spreads the big groups fitted .049 worse on data of unequal spread.

## 1. Where the big groups are lost (look46, labels used, sets of EX46)
Top of the ladder, exactly three parts asked:
| | wide1: slow states torn | bits saved | wide2: torn | bits saved |
|---|---|---|---|---|
| Ward's start | .083 | -221 | .070 | -90 |
| pulled back, one common spread | **.022** | **376** | **.010** | **514** |
| pulled back, own spreads | .092 | 296 | .080 | 371 |
| the true names | 0 | 375 | 0 | 484 |

**Who is misplaced with own spreads?** Almost only items of the **wide** states: 3,921 of 4,412 in `wide1`, 3,589 of 3,827 in `wide2`.
**Why:** high up, a part still holds several states, so it looks wide. Everything far from its own middle then seems to belong to the widest part. Own spreads are right low down, where a part is one state, and wrong high up, where it is a mixture.
*Guess before the look:* this (65%), and that the equation itself would prefer the common way there (50%). Both came.

## 2. The repair
At every number of parts **both** ways of pulling back are tried, and **the shorter description wins**. No new number, no rule about levels: the equation that judges the cut also judges the names. It costs one more bit at most to say which way was taken, which is already paid for in C101.

## 3. Sources
The principle is minimum description length itself (Grünwald and Roos 2019, 1908.08484 [passages, C95]). The jump model that pulls back: Bemporad 2018, 1711.09220 [passages, C97]. Spreads that are fitted wrongly move the middles and the names: Serov and others 2026, 2605.02448 [abstract]. No new search was needed: the cause was found in our own numbers.

## 4. What the saved sets say (a clue: same sets, seen)
| First cut of the ladder | common | own | **the shorter** |
|---|---|---|---|
| wide1: sets with more than a tenth torn, of 40 | 0 | 6 | **0** |
| wide2 | 0 | 8 | **0** |
| walks divided, highest height | 0, .92 | 0, .90 | 0, .92 |
| `bursts` divided | 30 | 25 | 31 |

## 5. EX48: plan. One change
**Data:** the fifteen kinds of EX46, fresh seed **8409**, 40 sets each. Arms: ONCE (Abstractor), OWN (EX44), WIDE (EX46), **BEST** (the shorter of the two).
**Marks, set by the owner's yes 2026-12-27 15:52, before any run; they do not move**
| Mark | |
|---|---|
| **T1** | BEST invents in at most **4 of 40** sets of each of `white`, `memory`, `walk`, `wave`, `trend` |
| **T2** | **big groups** on the three unequal kinds: not lower than OWN by more than .01 (whole 95% interval) |
| **T3** | **small groups** on the three unequal kinds: above OWN (whole 95% interval above 0) |
| **T4** | on the six equal kinds neither big nor small groups lower than OWN by more than .02 (whole 95% intervals) |

`bursts` is reported; it stays bad (about 30 of 40).
**Predictions:** T1 90%, T2 80%, T3 90%, T4 90%; all four 65%.
**Pre-mortem:** (1) two tries at every step give luck one more chance; the highest walk stood at .92. (2) A wrong way may save more bits by chance in small boxes. (3) The first number of parts that pays is still taken, even if a later one is better.
**If it passes:** the ladder is frozen as it is and goes to **new people**, whom nobody here has seen.

## 6. What we learned and what it changes
| We learned | Change |
|---|---|
| a mixture of groups looks like one wide group | own spreads must earn their place at every cut |
| the marks of EX46 did not watch the big groups | T2 does |

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look46 | why do big groups lose? | wide states are drawn into the widest mixture | the repair |
| EX48, trial | faults and time | 30 sets in 83 s, no faults; no verdict | goes on |
| **EX48**, 600 fresh sets | the shorter of two | **passed, all four marks:** 0 of 200 invented, big groups +.001, small ones +.052 on unequal data, equal data unchanged. Beside them: `bursts` 36 of 40 | **kept; this is the ladder now.** Next: new people; bursts |
