# C100. Real movement: does the ladder hold outside data we made?

> **Guide.** *What:* Card of one component: data, fair scoring, plan, result. *Use it when* you test a ladder on recordings of people. *Watch out:* labels tell what a person was asked to do, not everything that is in the data.

Opened 2026-12-27 14:47. The owner: *"Real movement data"*. Follows [C99](C99-the-price-of-a-place.md): EX44 passed, but on data from our own makers.

## 1. The data
| | PAMAP2 | MHEALTH |
|---|---|---|
| People | 8 used (the ninth recording is very short) | 10 |
| Sensors | wrist, chest, ankle | wrist, chest, ankle |
| Activities | up to 12: lying, sitting, standing, ironing, vacuuming, stairs up and down, walking, Nordic walking, cycling, running, rope jumping | 12: standing, sitting, lying, walking, stairs, bends, arms, knees, cycling, jogging, running, jumps |
| Speed | 100 a second | 50 a second |
| Order | one long recording a person, with "other" in between | the same |
| Licence | CC BY 4.0, doi 10.24432/C5NW2H | CC BY 4.0, doi 10.24432/C5TW22 |
| Size | 656 MB | 72 MB |

**Never used in this lab.** (HAR and Daily Sports were, so they are left out.) Kaggle downloads them itself, nothing comes to the laptop.

## 2. What others found
| Source | What it gives | Read |
|---|---|---|
| Lai and others 2024, E2USD, 2402.14041 | states without labels on PAMAP2 are hard: agreement (ARI) .33 for the best, .31 Time2State, .30 TICC; seven methods, several with neural networks | [passages] |
| Chavelli and others 2026, TSB-SEG, 2611.03039 | 26 methods, 592 series: no method wins everywhere, tuning decides much; most cut states into too many pieces; **"states can be mixed or hierarchical", which benchmarks hardly count** | [passages] |
| Banos and others 2014, PMC4029702 | windows of 1 to 2 seconds are the best trade | [abstract] |
| Prichard and Theiler 1994 | copies that keep the memory and lose the states | [abstract, C93] |

## 3. From recording to table, fixed before any look
One row = **2 seconds**. For each body place and direction: mean acceleration (posture), log of its spread and log of the spread of turning (how strongly it moves). 27 columns for PAMAP2, 24 for MHEALTH. Gaps are filled by a straight line. A row counts for the score only if 90% of it has one label; "other" is seen by the ladder but not scored. *The logarithm is there because spreads are not bells, their logs nearly are.*

## 4. EX45: plan
**Question:** does the ladder of EX44 find people's activities, and stay quiet when there are none? **Nothing in the ladder is changed.**
| Arm | What |
|---|---|
| ONCE | Abstractor as it is |
| **OWN** | the ladder of EX44, unchanged |
| **KNOWN** | Ward cut at the **true** number of activities (and one more for "other"): a rival that is told the answer's size |
| BIC | textbook rival: a mixture of 1 to 30 bells, the number chosen by BIC; reported only |

**Data without states:** 5 copies of every person's table with the same memory and the same ties between columns, but no states.
**Trial:** the first person of each set, for faults and time. **These two people are left out of the full run**, so it has 7 + 9 = **16 fresh people** and 80 copies.

**Marks, set by the owner's yes 2026-12-27 14:49, before any run; they do not move**
| Mark | |
|---|---|
| **R1** | OWN invents groups in at most **8 of 80** copies |
| **R2** | fit of the activities not lower than Abstractor's by more than .03 (whole 95% interval over people) |
| **R3** | at most **40** boxes a person on average (12 activities; a perfect tree has about 12 to 22) |
| **R4** | the finest boxes agree with the activities no worse than KNOWN by more than .05 (ARI, whole 95% interval) |

**Predictions:** R1 90%, R2 40%, R3 40%, R4 35%; all four 10%.
**Pre-mortem:** (1) one activity is not one bell: walking changes with speed, "lying" with every turn of the arm; the ladder may cut these, and rightly so, yet the labels call it wrong. (2) Abstractor makes many boxes, and among many boxes a good one is easy to find; this favours it in R2, so R3 and R4 stand beside. (3) Sitting and standing look alike, for every arm. (4) Only 16 people: the intervals are wide. (5) Columns of one body move together; the equation counts each column's place in full.
**Why R4 is not against Abstractor:** in the self-check with made-up recordings Abstractor found **no** groups at all where four are plain, at 120 and 480 rows. One direction held 62% to 68% of the spread, and its luck then splits as well as the data. Movement may have such a direction ("moves strongly"). Beating a method that stays silent would prove little.
**Published ARI (about .33) is no mark:** other windows, other columns, other handling of "other".

## 5. What we learned and what it changes
| We learned | Change |
|---|---|
| EX44 passed on our own makers only | real recordings, nothing re-tuned |
| real data cannot be drawn afresh | trial people are kept out of the verdict |
| boxes were too weakly marked in EX43 | R3 and R4 punish needless pieces |

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| EX45, trial | faults and time, 2 people who do not count | no faults, 49 s; no verdict | goes on |
| **EX45**, 16 fresh people | real movement | 0 of 80 copies invented; activities +.170 better than Abstractor; 14.9 boxes; **R4 not passed:** -.065 (-.140 to -.003) behind the rival that is told the number | **not passed**, 3 of 4; not in the library. Kept: the ladder carries over to real recordings. First suspect: one common spread for all parts |
