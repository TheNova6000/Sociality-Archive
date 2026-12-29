# C96. Two forces, one equation: what divides and what holds together

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* theory and hand sums only; nothing has been tested on data. The proof in section 4 is ours and nobody has checked it.

Opened 2026-12-27 from the owner's idea: *"what if its all because we didnt really name the force which comes back ... we were ignoring half of the side"*; in full in [OWNERS-VISION](../OWNERS-VISION.md). It completes [C95](C95-the-entropy-ladder-as-one-equation.md) and answers why [EX41](C93-luck-with-memory.md) failed.

## 1. The missing half
C95 asks only: *what do we gain by cutting?* It never asks: *what do we tear apart?* In a random walk every step hangs on the one before. No cut is right there, however tidy the two halves look. Abstractor cut 40 of 40.

## 2. The equation
> **height of a cut = ( order − ties torn ) / price**

| Part | In words | How it is counted (bits for each item) |
|---|---|---|
| **order** | the parts are tighter than the whole | ½ log₂(T / W) |
| **ties torn** | what the parts tell about each other, and the cut throws away | ties in the whole − ties inside the parts |
| **price** | naming the box, only when it **changes** | H(share of steps on which the box changes) |

**Above 1: a real border. Below 1 for every cut: one whole that cannot be divided.** That is the owner's fine line.

Ties in time = ½ log₂(T / T given the past). So *order − ties torn* is simply the order that is left **when the past is known already**: ½ log₂(T given past / W given past). It is JEPA's question: does the box help to predict the next step?

**Near-decomposability in one line:** a box is real when ties inside are strong, ties across are weak, and it is seldom left (Simon and Ando 1961).

**By hand.** Two places 8 apart, noise 1, moving on one step in ten.
T = 17, W = 1: order = ½ log₂ 17 = **2.04**. The past explains 17 down to 7.36: ties = ½ log₂(17 / 7.36) = **.60**. Price H(.1) = **.47**.
Height = (2.04 − .60) / .47 = **3.1**. Real.

## 3. What the second force changes (sums, no data)
| Case | One side only (C95) | Both sides | Right answer |
|---|---|---|---|
| two places 8 apart | 2.0 | **3.1** | real |
| two places **3 apart** | **.85, missed** | **1.25, found** | real |
| the same, moving on one step in 80 | .85, missed | **4.3** | real |
| a straight rise | 1.0, on the edge | under 1 by section 4 | no groups |
| a wave | **1.2, invented** | under 1 if two past steps are read | no groups |

So the wall at 3.5 spreads (C95, section 4) falls when there are ties to use, and the false cuts fall as well.

## 4. Why no cut can pay in a true whole
Let X be the next step, P the past, L the name of the box.
1. What the name can tell about the next step is at most what the name itself holds: **I(X ; L | P) ≤ H(L | P)**.
2. Our *order left* is counted with a simple bell, so it saves at most I(X ; L | P), **if the whole's own picture of the next step is right**.
3. Our price H(changes) is at least H(L | P).

So order left ≤ price, and **the height is at most 1 on average**, for walks, slow signals and noise, at every cut. No copies are needed.
**Its conditions:** the next step, given the past we read, is a bell; many items; the cut is not chosen among very many. The last is not true for us: the tree looks for the best cut. Data that are not bells can pass 1. A wave needs **two** past steps; that is the window of [C94](C94-jepa-taken-apart.md).

## 5. The other direction: what cannot be divided, and where it would break
| Question of the owner | Known name | How |
|---|---|---|
| How strongly does a whole hold together? | integrated information; the "minimum information partition" | the cut that loses least; for bells: **½ log₂( det A · det B / det AB )** |
| Where would it break? | the same cut: the weakest place | found exactly in about N³ steps (Queyranne; Hidaka and Oizumi 2018) |
| When will it break? | early warning: slowing down before a tipping point | the memory of the series rises, its eigenvalue goes to 1 (Lenton 2012: clear in one case, unclear in others) |

*Example with three parts:* a and b tied .9, c tied .1 to both. Cutting off c loses **.008** bits, cutting off a loses **1.20**. The system breaks at c.

**Info-clustering** (Chan and others 2016) is built only from this side: groups are the largest sets that no cut can divide without losing more than γ bits. γ is a zoom, and the groups are **proven** to lie inside each other. It groups *columns*, not items, and has no answer to luck.

## 6. Sources
| Source | What it gives | Read |
|---|---|---|
| **Chan and others 2016, Info-Clustering, 1605.01233** | a whole = every cut loses more than γ; one zoom; nested by proof | [passages] |
| Hidaka and Oizumi 2018, doi 10.1371/journal.pone.0201126 | the cut that loses least, fast and exact; determinants | [passages] |
| Marrelec and others 2015, PMC4583305 | joining columns by ties **minus a price for size**; stops by itself; plain ties favour large groups | [passages] |
| Kraskov and Grassberger 2008, 0809.1605 | a tree of columns by ties | [abstract] |
| Lenton and others 2012, doi 10.1098/rsta.2011.0304 | early warning by rising memory; its limits | [abstract] |
| Simon and Ando 1961 | near-decomposability | [abstract] |
| Grünwald and Roos 2019 | bits and luck | [passages, C95] |
| Mediano and others 2019, 1806.09373 | six measures of "the whole is more" disagree widely with each other | [abstract] |

**Not new:** each force alone. **Not found** in four searches: both in one height with a price for change. That is not a claim that nobody has it; models that switch between states (Fox 2010) come near.

## 7. What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| copies with memory still let 20 of 40 walks pass | EX41 | no copies: the ties are counted |
| a false first cut runs away into 300 groups | EX40, EX41 | inside a part the same rule holds again; must be shown |
| too many pieces were not in the marks | EX41 | now a mark |
| a trial with two sets a kind misled us | EX41 | read only for running time and faults |
| the present step alone was too little | EX40 | two past steps |

## 8. EX42: plan (replaces the draft in C95; data without time come later as their own test)
**Question:** does counting the ties stop invented groups in time data and keep the real ones?
**Data:** the twelve kinds of EX41, fresh seed **8403**, 40 sets each.
**Arms.** Same tree, same table, no copies in the last three.
| Arm | Rule |
|---|---|
| ONCE | Abstractor as it is |
| ONE | order / price (C95), one side |
| **TWO** | (order − ties torn) / price, two past steps |
| TWO-1 | the same with one past step |

**Marks, agreed by the owner 2026-12-27 13:18, before any code or run; they do not move**
| Mark | |
|---|---|
| **E1** | TWO invents in at most **4 of 40** sets of each of `white`, `memory`, `walk`, `wave` |
| **E2** | fit of the fast states not lower than Abstractor's by more than .03 (whole 95% interval) |
| **E3** | the second force is needed: ONE invents in 12 or more of 40 in at least two of the four kinds |
| **E4** | pieces: at most **24** groups on average where 16 are true, over the six kinds with levels |

**Predictions:** E1 50%, E2 45%, E3 75%, E4 60%; all four 15 to 20%. `trend` now under 5 of 40. `bursts` over 20: not a bell. The two distances of `hard` (4 and 3) come out better than with Abstractor.
**Pre-mortem:** (1) the tree picks the best of many cuts, so noise may pass 1 by a little; if so, the cure is a small margin, but that would be a new plan. (2) With few items in a part the ties are badly estimated. (3) The tree is still built without ties and may never offer the right cut. (4) `walk`: order left and price both go towards 0, and a ratio of two small numbers jumps.
**If it misses, it is the third miss in a row: we stop and talk (rule 8).**

## 9. Trial of EX42 (2026-12-27 13:21; 2 sets of each kind, 24 s; `results/ex42try/read42.txt`). No verdict: too few sets
| | ONCE (Abstractor) | ONE | **TWO** |
|---|---|---|---|
| invented, four deciding kinds, of 8 | 5 | 2 | **0** |
| invented, `trend` and `bursts`, of 4 | 2 | 2 | **0** |
| real groups: fit of the fast states against Abstractor | | -.28 | **-.34** |
| cuts at all in data with groups, of 12 | 12 | 9 | **8** |

1. It runs; the full run would take about 8 minutes.
2. **It is far too strict.** It invents nothing, and it misses most real groups. E2 has almost no chance. E3 is in doubt too: ONE invents in walks only.
3. **A fault of the plan** (*cause not tested*): a cut is judged alone. The first cut parts one slow group from **two others that stay together**; that second part is loose, so the cut looks poor, though the cuts below it are good. My hand sums had only two groups, so they could not show it.
   **Corrected 2026-12-27 13:59: mostly wrong.** By exact formulas the true first cut alone stands at 1.25 to 1.94. The real cause: a few steps with a wrong name count as many changes; 1% of them halve the height ([C97](C97-the-ladder-both-ways.md)).
4. The price for the place of the new part (½ d log₂ n, about 100 bits here) weighs heavily when boxes seldom change.
5. Two of my sums do not carry over: one side gave a wave .6 and a rise .7 here, not 1.2 and 1.0. The tree cuts in 20 columns, not along the best line.
6. **A pattern, seen afterwards:** the height of the first cut under TWO is **.05 to .36 in all 12 empty sets and .47 to 2.03 in all 12 sets with groups.** No overlap. The order of the heights may be right while the line at 1 is wrong. *This is no result:* 24 sets, and after EX41 no good news is read from a trial. Lowering the line to fit these sets would be cheating; a new line must come from the equation or from other data.

**Advice of the session:** do not send the full run of a plan with a known fault (LAB-RULES 13G). It then counts as the third miss in a row: stop and talk (rule 8). The owner decides.

*First thought for that talk, not a plan:* judge a cut together with everything below it: a box stays whole only if **no way of dividing it further** makes the description shorter.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| hand sums, 2026-12-27 | both forces beside one | 3 apart: .85 to 1.25; wave 1.2 invented by one side | theory only |
| EX42, trial only | both forces against one and against Abstractor | no verdict; invents nothing, misses most real groups; heights of empty and real sets do not overlap | **dropped 2026-12-27 13:59, a miss;** goes on as [C97](C97-the-ladder-both-ways.md) |
