# C91. JEPA world models: prediction as the way to find levels

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* research only, nothing built or run; section 5 is our reading, not the authors' words.

Opened 2026-12-27 from the owner's idea: *"do a deep research on jepa world models and try to extract how they do this ... jepa is a model which does the same thing and use to prediction in a way its half way and completes out system so in a way we can extract what it does and how we can use it"*. Related: [C39](C39-which-columns-matter.md) (closure), [C40](C40-entropy-ladder.md) (entropy ladder), [C89](C89-stories-over-many-days.md) (time), [survey 11](../survey-11-closure.md) (Rosas), [survey 9](../survey-9-applications.md) (first mention of H-JEPA).

## 1. JEPA in three parts
| Part | Job |
|---|---|
| **Encoder** | turns an observation into a point in a space |
| **Predictor** | from the point now (or a visible part) says where the point of the next moment (or the hidden part) will be |
| **Guard against collapse** | stops the cheap solution "everything is the same point", which is always predicted perfectly |

It predicts in the space, not in the raw data. What cannot be predicted may be dropped.

## 2. Sources
Found with OpenAlex. *How read:* [passages] = parts of the full text; [abstract] = abstract only.

| Source | What it shows | Read |
|---|---|---|
| Assran and others 2023, I-JEPA, 2301.08243 | predict large hidden blocks from a wide visible part. Target blocks of .15 to .2 of the picture: 54.2% accuracy, smaller ones 19 to 42%, larger ones 34 to 39%. Predicting pixels instead of points is clearly worse | [passages] |
| Balestriero and LeCun 2025, LeJEPA, 2511.08544 | the guard as one term: points should look like **one round bell curve** (SIGReg). Two terms, one weight | [passages] |
| Sobal and others 2022, 2211.10831 | JEPA keeps **slow** features. Weak spot: a fixed background is the slowest thing, and it then sees only that. The authors propose a hierarchy as one cure | [passages] |
| Littwin and others 2024, 2407.03475 | in a linear model it prefers features that predict strongly, and passes over noisy ones | [abstract] |
| Simon and others 2023, 2303.15438 | related methods learn **one direction at a time, the largest eigenvector first**; theory for a linear model, also seen in deep networks | [passages] |
| Ruiz-Morales and others 2026, 2511.09783 | groups appear by themselves: the regimes of a system are the directions with **eigenvalue near 1**. Purity 65% against 39% for a network that rebuilds the input. Made-up data with 18 clean regimes only | [passages] |
| **Levy and others 2026, Predictive Closure, 2610.27364** | JEPA chooses a **set** of features that predicts its own future best, at a fixed amount of entropy. The loss splits into "cannot be known" and "**leakage**": what the full detail knows about the set's future and the set itself does not | [passages] |
| **Zhang and others 2026, H-JEPA, 2610.06805** | a stack of JEPAs; every level reads the level below and predicts **twice as far**. High levels lose fast detail and keep slow state. Maze: 18% to 73% success with three levels. **Only where slow and fast differ enough:** under a factor of 2 hardly any abstraction | [passages] |
| Foca 2026, zenodo 25596278 | 3,125 models, plan fixed before: at depth 5 only about **2 different levels** (2.3 and 1.9). Not reviewed, one author | [abstract] |
| Caselli and others 2026, 2607.12547 | hierarchy does not help by itself; +11 to +15 points only if the levels fit together | [abstract] |
| **Dinh and Vo 2026, The JEPA Paradox in Language, 2607.23531** | on masked text it collapses: many continuations are right, one predicted point is their average and means nothing. Authors: keep several possible answers | [passages] |
| Santos 2026, zenodo 23890657 | hierarchical JEPA for long documents: in a simulation **not better than a plain untrained mean**; real texts still open. Not reviewed | [abstract] |
| Wiskott and Sejnowski 2002, slow feature analysis | finds slow features with PCA of the signal and of its change; no network needed | [abstract] |
| Weghenkel and Wiskott 2018 | slowness is a limited special case of predictability | [abstract] |

## 3. Is it "the same thing" as ours?
| | JEPA | Abstractor |
|---|---|---|
| A space where like things are near | yes, **learned** | yes, **fixed** by the translator |
| What counts as important | what helps to **predict** | what **splits** the spread |
| Levels | by predicting farther ahead; number set by hand | by splitting again; number found by the luck test |
| Groups and a tree as answer | no | yes |
| "Nothing here" | no such answer | yes |
| Uses time | yes | no |
| Can be done by hand | no | yes |

So: the same place (a space), two halves of the work. **JEPA has the reason to keep a level (it predicts); we have the check that it is no luck.**

## 4. What we learned and what it changes
| We learned | Change |
|---|---|
| a level is what can still be predicted when looking farther ahead | zoom = **how far ahead**, not how alike |
| without a guard everything melts into one point | the same fault as our entropy ladder, which only spreads (C40, section 5). The ladder needs a guard |
| a hierarchy needs scales that differ by a factor of about 2 or more | measure the gap first; without a gap say "one level" |
| the slowest thing may be worthless (a fixed background) | take out what never changes; site menus and paper names are our background |
| one predicted point fails on text | predict **which groups or names go on**, with chances, never one average article |
| more depth does not mean more levels | expect 2, test the third |

## 5. The link with our own results (our reading)
Leakage is I(X now ; Y next, given Y now), with X the full detail and Y the group. It is 0 exactly when the group predicts itself as well as the detail does: for one step this is **informational closure** of Rosas 2024 (survey 11). So JEPA pushes towards closed levels.

look73 (C39, section 16) had measured both halves on made-up groups, true grouping against a spoiled one:
| Property | against one group **too many** | against one group **too few** | against shuffled groups |
|---|---|---|---|
| `closure` | **.81** | .31 | .33 |
| `predict` | .03 | **.92** | .99 |

Closure alone failed because shuffled groups are "closed and empty of meaning". **That is JEPA's collapse in our words.** JEPA uses both halves at once: predict well **at a fixed amount of entropy**. We never tested them together under that condition. look74 used closure to choose between finished answers, and it failed there; this is another use, but the failure counts as a warning.

## 6. A version without a neural network
Linear, explainable, eigenvectors only. The nearest known relatives are slow feature analysis and canonical correlation, so **the parts are not new**.
1. **Guard:** centre the data and give every direction spread 1 (whitening, by SVD). No direction can vanish.
2. **Predict:** C(t) = mean of x(now) x(now + t)ᵀ, made symmetric. Its eigenvalues say how well a direction predicts itself t steps ahead: 1 = fully, 0 = not at all.
3. **Climb:** t = 1, 2, 4, 8 ... Directions that stay near 1 are high levels; those that fall are detail.
4. **Group:** Abstractor's tree in the directions that are left at each t.
5. **Check:** the same with the order of time shuffled. A direction counts only if it beats all 19 copies. *Corrected the same day: not enough. This method makes clusters even in random walks; see card [C92](C92-look-ahead.md).*

*By hand:* a thing has two states. Chance to stay .6: P = [[.6, .4], [.4, .6]] has eigenvalues 1 and **.2**. Chance to stay .95: 1 and **.9**. Looking t steps ahead gives λ^t:
| Steps ahead | 1 | 2 | 4 | 8 |
|---|---|---|---|---|
| fast (.2) | .200 | .040 | .002 | .000 |
| slow (.9) | .900 | .810 | **.656** | .430 |

After 4 steps the fast one is gone and the slow one stands: a level found by looking ahead.

**Data without time** (animals, tables): predict one part from another, for example half of the traits from the other half, or words from letters. Not worked out yet.

## 7. Plan, draft; nothing runs before the owner's yes and marks
| Step | Data | Question | Compared with |
|---|---|---|---|
| 1 | made-up: fast states inside slow states, factor 1, 2, 4, 8; and none | are both levels found, and "none" said where there is none? | Abstractor without time; shuffled time |
| 2 | movement (phone sensor, already here, order of time to be checked) | moving or still above the six activities? | EX35: .825 for activities |
| 3 | news, from 14 days on (C89) | does an event's group today say which names go on tomorrow, better than "the same as today"? | "the same as today"; shuffled days |

**Predictions:** step 1 finds two levels from factor 4 on, not at 1 (70%). Step 2: "moving or still" yes, a gain on the six activities no (60%). Step 3: no gain over "the same as today" (65%).
**Pre-mortem:** "the same as today" is hard to beat; the slowest direction may be the paper or the time of day; linear directions miss bent ones; whitening makes noise as loud as signal when there are few items; data without order of time get nothing.

## 8. Limits of this card
Many sources of 2026 are preprints. Where only the abstract was read it says so. The search was one evening; that nobody has joined JEPA with a luck test at every level is **not** claimed. A trained JEPA is a neural network and stays out of version 1.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| none yet | | | |
