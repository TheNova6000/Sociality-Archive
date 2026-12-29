# C95. The entropy ladder as one equation

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* theory and hand sums only; nothing has been tested on data.

Opened 2026-12-27. The owner: *"make a new entropy ladder which works well ... it must be a piece of math pure applied math to any domain"*; in full in [OWNERS-VISION](../OWNERS-VISION.md). Builds on [C40](C40-entropy-ladder.md) (first ladder), [C59](C59-zoom-in.md) (bits), [C91](C91-jepa-prediction-as-the-ladder.md) and [C94](C94-jepa-taken-apart.md) (JEPA), [survey 11](../survey-11-closure.md).

## 1. The idea in one sentence
> **A box is an abstraction if naming it costs fewer bits than it saves.**

## 2. The equation
For a box with n items, cut into two parts:

> **order** = (n / 2) · log₂( T / W ) &nbsp;&nbsp; *bits saved, because each part is tighter than the whole*
> **price** = n · H(p) + (d / 2) · log₂ n &nbsp;&nbsp; *bits paid: which part is each item in, and where does the new part lie*
> **z\* = order / price** &nbsp;&nbsp; *the height of this cut on the ladder*

T = spread of the whole box, W = spread left inside the parts, both along the line that joins the two middles; H(p) = entropy of the sizes, 1 bit for two halves; d = number of columns.

| z\* | Meaning |
|---|---|
| above 1 | the box pays for itself: an abstraction |
| below 1 | the cut costs more than it gives: no box |

**The zoom.** Multiply the price by a number z. At z = 1 all honest boxes stand. Turn z up and the weaker ones melt together: zoom out. Turn it down and more appear: zoom in, below 1 into noise. Every cut has one height z\*, so the whole ladder comes from one formula. z plays the part of a temperature (Rose 1990).

**By hand:** 0, 1, 2, 10, 11, 12. T = 154, W = 4. Order = 3 · log₂(38.5) = **15.8 bits**. Price = 6 · 1 + ½ · log₂ 6 = **7.3 bits**. z\* = **2.2**: two real boxes, 8.5 bits saved.

## 3. Why it could replace the copies made by luck
**Noise has a ceiling.** One bell curve, cut anywhere, many items (computed 2026-12-27, no data):
| Cut off | 50% | 30% | 10% | 1% |
|---|---|---|---|---|
| order for each item | .73 | .62 | .30 | .05 |
| price for each item | 1.00 | .88 | .47 | .08 |
| **z\*** | **.73** | **.70** | **.64** | **.67** |

So a bell curve never reaches 1, at any size and in any unit: the ratio T / W does not change when the data are stretched.

**Luck is inside.** Saving K bits by chance happens with probability at most **2⁻ᴷ** (no-hypercompression inequality; Grünwald and Roos 2019; used as a p-value by Bénichou 2024). Saving log₂ 20 = 4.3 bits is the old "beats 19 copies".
**But only under conditions, and ours are not all met:** it is proven when "no groups" is one fixed distribution. Ours has free spread and middle; for such a case the authors say it does **not** hold in general for the usual codes. And our price is an approximation. So 2⁻ᴷ is a guide, not a proof.

## 4. The price: what it cannot see
Two equal groups, d spreads apart:
| Apart | 2 | 3 | **3.5** | 4 | 6 | 8 |
|---|---|---|---|---|---|---|
| z\* | .50 | .85 | **1.0** | 1.16 | 1.66 | 2.04 |

**Groups closer than about 3.5 spreads are invisible, however many items there are,** because every item pays a full bit for its label. The luck test with copies has no such fixed wall. This is the main weakness, and it can be tested.
*A known way around, for later:* do not name the group of a doubtful item (soft labels, a mixture).

## 5. What JEPA adds: time
In a time series the cost and the gain are counted **for the next step, given the one before**:
- **Order** = how much better the next step is predicted when the box is known. A random walk gains almost nothing: its past already tells the next step. So it should form no boxes. *This is the fault that Abstractor has now (C93).*
- **Price** = only the **changes** of box cost bits. Changing half of the time: 1 bit a step. One step in ten: .47. One in eighty: **.10**.

So a box that is seldom left is cheap. That is **near-decomposability** in bits (Simon and Ando 1961: strong ties inside, weak ones between; short run and long run come apart), and it is JEPA's "keep what can be predicted". One rule for both. *Our reasoning; not found in this form, after a short search.*

## 6. Sources
| Source | What it gives | Read |
|---|---|---|
| Grünwald and Roos 2019, 1908.08484 | the inequality 2⁻ᴷ, and where it fails: free null model, wrong models | [passages] |
| Bénichou and others 2024, PMC11495616 | bits saved as a p-value, in practice | [passages] |
| **Wallace and Kanade 1990**, doi 10.1109/icpr.1990.118142 | a tree by entropy, then the level with the shortest description. **Our basic idea is 36 years old** | [abstract] |
| Bonnaire and others 2020, 2010.07955 | cooling a mixture: groups appear step by step, large ones first; when, is told by the largest eigenvalue. Nested scales need a repaired version | [passages] |
| Still and Bialek 2003, physics/0303011 | for finite data there is a lowest temperature; below it one describes noise | [passages] |
| Peixoto 2014, 1310.4377 | description length on nested levels, each level the prior of the one below; finds smaller groups than one flat level; for networks | [passages] |
| Structural entropy: Li and Pan; survey by Su and others 2025, doi 10.24963/ijcai.2025/1183 | entropy of a walk coded along a tree; the best tree is the structure. For networks | [passages of the survey] |
| Simon and Ando 1961, doi 10.2307/1909285 | nearly decomposable systems | [abstract] |
| X-means: a price for each split of k-means | the nearest relative of our cut rule | [known, not re-read] |

**Not new:** each part. **Possibly new:** one height z\* for every cut, with the time price of section 5, on any kind of table. Not claimed; the search was short.

## 7. What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| the first ladder only spread, so all melted together | C40 | order **and** price in one number |
| it chose the wrong rung | C40: best rung .795, chosen .522 | no rung is chosen: every cut has its own height |
| bits without copies split random news every time | C59 | the word model there was too simple for real news. **The equation is only as good as its picture of "one box".** Text comes last |
| copies with memory cut real groups into too many pieces (73 for 16) | EX41 | the price grows with every piece; the number of pieces is measured |
| one false first cut runs away into 300 groups | EX40, EX41 | after a cut the halves are no bells; the plan must show what z* does **inside** the halves of pure noise |
| a trial with 2 sets a kind looked far too good | EX41 | no conclusion from a trial |
| closure and prediction each see half | C39 | section 5 counts prediction |

## 8. First draft of a test, **replaced by the plan in [C96](C96-two-forces-one-equation.md)**; kept for data without time
**Question:** can the equation, without any copies, do the work of the luck test?
**Data:** made-up numbers with no, one, two and three levels (the makers of EX36, fresh seed); two groups 2, 3, 4, 5, 6 spreads apart; then the measured kinds (digits, movement).
**Arms:** Abstractor with its luck test; the same tree with **z\* > 1**; the same with z\* > 1 and 4.3 bits saved. Only the rule changes.
**Marks, proposed:**
- **D1** invents in at most 4 of 40 empty sets of each kind.
- **D2** fit of the smallest groups not more than .03 below Abstractor (lower end of the 95% interval).
- **D3** fewer needless pieces than Abstractor on digits and movement.

**Predictions:** D1 65%, D2 40% (the wall at 3.5), D3 60%; all three 20%. Two groups 3 apart are missed, 4 apart found.
**Pre-mortem:** with few items and many columns the best cut looks strong by itself, and the price ½ d log₂ n is only right for many items. Long tails and curves are not bells and may pass 1. The time price (section 5) is not in EX42; it comes after.

If it does not beat the luck test, both stay possible: the equation gives the **height**, the luck test the **yes or no**.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| hand sums, 2026-12-27 | where do noise and two groups lie? | noise .64 to .73, groups over 1 from 3.5 spreads on | theory only |
