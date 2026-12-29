# The ladder: every equation in one place

> **Guide.** *What:* All equations of the entropy ladder, with an example each, and what is proven, checked or only believed. *Use it when* you explain or change the ladder. *Watch out:* the "how sure" column; in Abstractor it judges only data in the order of time (`kind="series"`, version 1.1). Explained simply in `Abstractor/THE-LADDER.md`.

Written 2026-12-27 at the owner's word: *"document everything all the new discovery ladder equations and more"*. Details and sources: [C95](component-research/C95-the-entropy-ladder-as-one-equation.md), [C96](component-research/C96-two-forces-one-equation.md), [C97](component-research/C97-the-ladder-both-ways.md), [survey 14](survey-14-the-two-forces.md). Code: `code/twoforces/`, `code/bothways/`.

## 1. The idea
Every whole is under two forces. **Differentiation** makes its parts different; **integration** ties them together. A border is drawn where the first beats the second by more than the border costs. If no border pays, the whole cannot be divided.

> ### decomposability = ( differentiation − integration ) / boundary cost

| Value | Meaning |
|---|---|
| above 1 | a real border: divide |
| below 1 for every division tried | an indecomposable whole: stop |

## 2. The signs
| Sign | Meaning |
|---|---|
| n, d, k | items, columns, parts |
| m | steps whose past also lies in the box |
| T, W | spread of the whole box; spread left inside the parts |
| det | determinant: the "volume" of a spread in several directions |
| given P | what is left when the past (two steps) is already known |
| c | share of steps at which the name of the part changes |
| H(p) | entropy of yes or no: −p log₂ p − (1−p) log₂(1−p) |

Everything is counted in bits.

## 3. The equations
| # | Name | Equation |
|---|---|---|
| E1 | differentiation | D = (m/2) · log₂( det T / det W ) |
| E1b | differentiation less integration, every part its own spread (card C101, **passed in EX46**, with a cost for big groups; with both ways of pulling back tried and the shorter taken, no cost: **EX48 passed, 4 of 4**) | (m/2) · log₂ det(T given P) − [ (m/2) · log₂ det S + (r/2) · Σ mᵢ log₂ sᵢ ]; S = common shape given P, sᵢ = how wide part i is, r = directions |
| E2 | integration (ties to the past that the cut tears) | I = D − (m/2) · log₂( det T given P / det W given P ) |
| E3 | boundary cost, data in time | C = m · [ H(c) + c · log₂(k−1) ] + (k−1) · (d/2) · log₂ n |
| E3d | words instead of measurements (card C102, **EX47: not passed**, 2 of 4) | bits of a box = −log₂ P(which articles hold which word; beta-binomial) − log₂ P(times) − log₂ P(name; Chinese restaurant process); divide if the parts, each at its best, are shorter together |
| E3c | boundary cost, the place priced anew (card C99, **passed in EX44; use this one**) | instead of (k−1) · (d/2) · log₂ n: **(d/2) · ( Σ log₂ nᵢ − log₂ n )**, every part pays by its own size |
| E3b | boundary cost, data without time, two parts | C = n · H(p) + (d/2) · log₂ n, with p = share of the first part |
| **E4** | **decomposability** | **(D − I) / C** |
| E5 | pull a stray item back | choose names so that the sum of *distance² / (2 · spread · ln 2)* + *cost of the name* is least; keeping the name costs −log₂(1−c), changing it −log₂( c/(k−1) ) |
| E6 | resolution z (zoom) | keep a border if (D − I) / (z · C) > 1; large z = far away |
| E7 | law of the ladder | integration torn at all cuts, added up = integration of the whole, whichever way one climbs |
| E8 | chance | P( saving K bits by luck ) ≤ 2⁻ᴷ, under conditions |

T and W are taken in the few directions spanned by the middles of the parts. Without time I = 0: only one force is counted.

## 4. How the ladder is climbed
1. Ward's tree offers a division into 2 parts.
2. E5 pulls stray items back; parts under 6 items are dissolved.
3. E4 judges it. If it is above 1, divide. If not, try 3, 4, ... 9 parts.
4. No division above 1: the box is one whole.
5. The same inside every part.

## 5. Examples by hand
**a) Without time:** 0, 1, 2, 10, 11, 12. T = 154, W = 4.
D = 3 · log₂ 38.5 = 15.8. C = 6 · 1 + ½ log₂ 6 = 7.3. Decomposability = **2.2**: two groups.

**b) With time:** two places 8 apart, noise 1, one move in ten steps; for each step, one past step, the small cost of the place left out.
D = ½ log₂ 17 = 2.04. I = ½ log₂(17 / 7.36) = .60. C = H(.1) = .47. Decomposability = (2.04 − .60) / .47 = **3.1**.

**c) One bell curve cut anywhere, without time:** **.64 to .73**, never 1. There is nothing to divide.

**d) E7:** three parts, a and b tied strongly, c weakly. Cut c first: .008 + 1.198 = 1.206. Cut a first: 1.198 + .007 = 1.206 (rounded).

**e) A whole recording, every term** (from the library, `Abstractor/code/ladder_by_hand.py`; 120 steps, one column, 4 changes):
| | pulse: rest and running | random walk: high and low half |
|---|---|---|
| D | 291.7 | 119.9 |
| I | 137.3 | 113.2 |
| C (changes + places) | 25.2 + 2.4 | 25.2 + 2.5 |
| **decomposability** | **5.59** | **.24** |

## 6. How sure is each piece?
| Claim | State |
|---|---|
| E7, for parts of a system (columns) | **proven, known** before us; checked by us on random ties. For items in time: not worked out |
| E8 | **proven, known**, for one fixed picture of "no groups"; ours has free spread, so it is a guide only |
| a bell never reaches 1 (5c) | computed, many items, no time |
| two equal groups pass 1 from about 3.5 spreads on without time; with ties already at 3 (1.25) | computed by formula |
| 1% wrong names halve the decomposability (2.0 to .96) | computed by formula |
| no cut pays on average in a true whole | **our sketch, checked by nobody**; needs a bell, many items, an honest price |
| E4 works on data | EX42 (first version): **missed**, closed after its trial. EX43 (with E5): 3 of 4 marks, not passed. **EX44 (with E3c): passed, 4 of 4**, on one family of made-up series; section 9 |
| E6, one z for the whole ladder | **the wrong form:** by formula it loses small real groups before it makes big ones whole ([survey 15](survey-15-why-big-groups-break.md)). Better idea, not tested: every box has its own life, log₂(born / dies) |
| works for any domain | **not shown.** Made-up series (EX44, passed) and people moving (EX45, 3 of 4 marks); news: worse than Sociality's own way (EX47) |

## 7. What is ours and what is not
| Piece | From |
|---|---|
| differentiation and integration | Lawrence and Lorsch 1967; Tononi 1994 |
| near-decomposability | Simon and Ando 1961 |
| a tree judged by entropy | Wallace and Kanade 1990 |
| pulling items back by the price of a change (E5) | jump models, Bemporad and others 2018 |
| E7 | grouping property; Kraskov and Grassberger 2008 |
| **the owner's part** | the demand for one equation instead of simulated luck; both forces in it; a recursion of order and disorder; asking where a system breaks |
| **the joining:** both forces over one boundary cost, the price of a change taken from the same bits, on every level of a tree | **not found** in about 25 searches. Say "we did not find it", not "we discovered it" |

## 8. Findings on the way
| Found | Where |
|---|---|
| Abstractor invents groups in time series: 40 of 40 random walks, 39 of 40 waves | EX41, full run |
| luck copies with memory repair it only in part (20 of 40 walks) | EX41 |
| one force alone cannot tell a walk from groups | C96, EX42 trial (clue) |
| a few wrong names destroy a true border | C97, formula |
| Ward's rule contains the cure m/(m+1) proposed for e-means | [C98](component-research/C98-e-means.md), arithmetic |
| our step 2 dissolves small parts by size alone, a known fault of e-means | C98, read from the code |

## 9. Result of EX43
Full run, 480 made-up series, read 2026-12-27 14:19.
| Question | Abstractor | the equation | Mark |
|---|---|---|---|
| groups invented where there are none (four kinds, 160 sets) | 93 | **0** | passed |
| fit of the big groups | | **.028 better** | no mark |
| fit of the small groups | | **.027 worse** (up to .036) | **not passed**, allowed .03 |
| boxes in the tree (a perfect one has 16 with two-way cuts, 12 if it cuts in three at once) | 12.2 | 9.0 | passed (at most 24), yet too few |
| against EX42's version | | .267 better | passed |

**So:** as a guard against invented groups in time data the equation works on these data. As a finder of small groups it is still a little too strict. This version did not go into the library; EX48 did. **Why small groups are lost (look43):** even the true groups stood below 1, because every part paid for the size of the whole box. Repair: E3c.

### EX44, with E3c: passed, all four marks (480 fresh series, read 2026-12-27 14:44)
| Question | Abstractor | the equation |
|---|---|---|
| groups invented where there are none (five kinds, 200 sets) | 135 | **0** |
| fit of the small groups | .79 | **.84** (+.054, +.045 to +.064) |
| boxes (a perfect tree: 12 to 16) | 12.3 | 11.2 |
| **bursts** (not bell-shaped, 40 sets), invented | **0** | 9 |

### EX45: real people, equation unchanged. 3 of 4 marks, not passed (16 people, read 2026-12-27 14:56)
| Question | Abstractor | the equation | told the number | BIC, textbook |
|---|---|---|---|---|
| agreement with the activities | .40 | **.62** | .68 | **.81** |
| groups invented in 80 copies without activities | 8 | **0** | - | **80** |

It carries over to real recordings and stays quiet when there is nothing. It names activities less well than BIC, which gives every group its own spread; ours has one common spread W for all parts (idea I142, not tested).

### EX47: news, inside a copy of Sociality's grouping step: 2 of 4 marks, not passed
| 4,009 headlines sorted by people | Sociality's cut .22 | the equation (E3d) |
|---|---|---|
| F1 over pairs | **.447** | .333 |
| precision / recall | .814 / .308 | **.904** / .204 |
| words mixed, no events left: articles in invented events | 22% to 23% | **0%** |

**Not shown:** tables without time.

## 10. Open
Soft names on borders (I137) · bits at each rung drawn (I138) · small parts judged by cost (I139) · distance weighed by m/(m+1) (I140) · data without time · real data · a check of the sketch by a teacher of mathematics.

**For the viva:** *"I measure two forces in bits. What the parts gain by being different, minus what is torn when they are separated, divided by what the border costs. Above one, the border is real."*
