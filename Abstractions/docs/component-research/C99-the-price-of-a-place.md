# C99. The price of a place: every part pays for its own size

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch the boundary cost of the ladder. *Watch out:* the repair was found on the sets of EX43; only fresh sets can say if it works.

Opened 2026-12-27 14:27. The owner: *"Yes, find out"* (where the small groups of EX43 are lost). Repairs [C97](C97-the-ladder-both-ways.md).

## 1. Where the small groups are lost (look43, 720 true slow boxes, labels used)
| Step | Boxes lost there |
|---|---|
| a poor start by Ward | 1 |
| pulling stray items back | 0; it repairs wrong names from 13% to 1% (medium, medium2), from 25% to 3% (hard, hard2) |
| **the equation: even the TRUE names stand below 1** | **315 of 720**; of these 225 in `hard` and `hard2` |
| two parts taken where three are true | 351; mostly harmless, the rest is opened one step later (`easy`: fit .96). How many are lost for good was not counted |

*Guess before the look:* equation 45%, start 35%. The first was right, the second wrong.

**Why the equation is too strict:** inside a slow state (about 400 items, 20 columns, three parts) the names cost about 200 bits, and **the place of the new parts about 173**. The gain is 300 to 380.

## 2. Where the price was wrong
To write down a middle one needs about ½ log₂(items) bits a column: more items, a sharper middle, more digits. We let **every part pay for the size of the whole box**. But a part's middle is only as sharp as **its own** items make it.

> before: (k − 1) · d/2 · log₂ n
> **now: d/2 · ( log₂ n₁ + log₂ n₂ + ... + log₂ n_k − log₂ n )**

The last term is the one middle that the undivided box had to write anyway. *Example:* 400 items, 20 columns, three equal parts: 173 bits before, **125** now.

## 3. Sources
| Source | What it gives | Read |
|---|---|---|
| **Teklehaymanot, Muma, Zoubir 2018, 1710.07954** | derives the price q · Σ log N_m, with N_m the items of each group; the old price is stronger for finite data, the two meet for endless data. **This is our repair** | [passages] |
| Zhao 2014, doi 10.1109/TCYB.2014.2298401 | "hierarchical BIC": each part pays by its own size only; the usual price is implausible | [abstract] |
| Bhattacharya and McNicholas 2012, 1211.6451 | the usual price finds too few groups in many columns | [abstract] |

**Not ours.** Ours is only its use inside the equation with both forces.

## 4. What the saved numbers of EX43 say (a clue, not a result: same sets, seen afterwards)
| Share of true slow boxes that can be opened | easy | medium | hard | easy2 | medium2 | hard2 |
|---|---|---|---|---|---|---|
| before | .93 | .64 | .09 | 1.00 | .57 | .02 |
| **now** | .97 | **.84** | **.42** | 1.00 | **.91** | **.29** |

| Empty sets above 1, of 40 | noise | slow signals | walks | waves | rises | bursts |
|---|---|---|---|---|---|---|
| before | 0 | 0 | 0 | 0 | 0 | 1 |
| **now** | 0 | 0 | 0 | 0 | 0 | 3 |
| highest seen now | .77 | .47 | **.88** | .71 | .86 | 1.18 |

**A trap we saw:** another honest-looking price (empirical Bayes) opens still more true boxes, but lets **40 of 40 walks** in. In a walk nine blocks save about 455 bits and their names cost only 93; the place cost alone holds them back. *Our explanation, not proven:* block means seem to help in a walk because its past is estimated from few items (the bias known from unit-root tests).

## 5. EX44: plan
**Question:** does the right price for the place repair the small groups, and still invent none? **One change only.**
**Data:** the twelve kinds of EX41, fresh seed **8405**, 40 sets each.
| Arm | What |
|---|---|
| ONCE | Abstractor as it is |
| BOTH | EX43 as it was |
| **OWN** | the same, every part pays for its own size |

**Marks, set by the owner's yes 2026-12-27 14:29, before any run; they do not move**
| Mark | |
|---|---|
| **G1** | OWN invents in at most **4 of 40** sets of each of `white`, `memory`, `walk`, `wave` **and `trend`** (one kind more than before) |
| **G2** | fit of the fast states not lower than Abstractor's by more than .03 (whole 95% interval; the same mark that EX43 missed) |
| **G3** | at most **18** boxes on average (a perfect tree has 12 to 16; stricter than before) |
| **G4** | fit of OWN above BOTH, whole 95% interval above 0 |

`bursts` is reported beside the marks.
**Predictions:** G1 75%, G2 80%, G3 90%, G4 90%; all four 55%.
**Pre-mortem:** (1) a walk may pass 1: .88 was the highest, and smaller boxes inside were not looked at. (2) Uneven parts pay less than the equal ones assumed in section 4. (3) `hard` stays weak: only 42% of its boxes open. (4) The repair was found on the same makers of data; if it passes, the next test must be data of **another kind**.

## 6. What we learned and what it changes
| We learned | Change |
|---|---|
| the start and the pulling back are good enough | Ward stays; soft names and I139, I140 wait |
| the place was priced too high | this card |
| the place cost is what keeps walks out | it must never be dropped |
| "16 true groups" was wrong for a ladder that cuts in three at once | 12 to 16, corrected in the records |

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look43 | where are small groups lost? | the equation, through the place cost | the repair above |
| EX44, trial | faults and time | 24 sets in 41 s, no faults; no verdict | goes on |
| **EX44**, 480 fresh sets | the right price | **passed, all four marks:** 0 of 200 invented (Abstractor 135), small groups +.054 (+.045 to +.064), 11.2 boxes. Beside the marks: `bursts` 9 of 40 invented, worse than before | **kept as the ladder's boundary cost;** not in the library |
