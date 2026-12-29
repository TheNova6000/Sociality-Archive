# C35. One group or several? (component 1, the gate inside the judge)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Written 2026-12-23 12:26, after EX14, from its largest error (E61: "one group" instead of several, 89 of 1,500 made-up sets). **Nothing built.** Plan step 5 in [LOOP-REBUILD.md](../LOOP-REBUILD.md). Looks at EX14's own table; those figures explain, they do not prove a gain.

## 1. What goes wrong (`code/ex/trace14b.py`, `trace14c.py`)
Small copies of the judge, the four worst families (rings, boxes, highdim, curves) left out in turn, 600 sets:
- **The score of "one" cannot be trusted in the middle.** Where the judge gives "one" .5 to .9, only 43% of the sets really are one group (116 sets).
- **It also underrates good answers in families it does not know:** in highdim the best other answer got .36 and was worth .76.
- **A handicap for "one" does not repair it:** mean AR .698 now, .706 at best with a margin of .1.
- **Knowing one-or-several would:** .698 to .818 on these four families (with labels, so a ceiling).

**The information is there.** A separate forest that only answers "one or several?", each family left out in turn: AUC .97 over all ten; lowest boxes .88, rings .89, curves .90; highdim .99. **But its cut-off does not carry over:** at .5 it calls 126 sets "one" wrongly, more than the judge's 89, and splits 21. So the order is good and the scale is off.

| Measure alone (AUC) | All | Rings | Curves | Highdim |
|---|---|---|---|---|
| Density dip at the weakest border, best answer | .94 | .77 | .78 | .93 |
| Agreement between families of methods | .91 | **.44** | **.21** (reversed) | 1.00 |

*Reading, not tested:* on one bent group all compact methods agree on the same pieces, so agreement points the wrong way there.

## 2. Same component elsewhere: did it work?
| Way | Result | Read |
|---|---|---|
| **Dip test on all pairwise distances** (Ackerman et al. 2016, arXiv 1602.06687; compared in Adolfsson et al. 2018, arXiv 1808.08317) | in the comparison the **only** method that did not call a single circle several groups; near perfect at finding close groups in many features; small groups may count as outliers | 1808.08317 [passages]; 1602.06687 [abstract] |
| Dip on the first principal component | good in many features, poor on bent shapes, weaker in few features | [passages] |
| Hopkins, Silverman's test | outliers become groups; a circle is called several | [passages] |
| **Compare each measure with luck data made for this very set** (Hennig & Lin 2015, arXiv 1502.02574): (value - mean on luck data) / spread | gives every data set the same scale; can say "no groups" | [passages]. **The authors:** not "straight out of the box"; the luck model must be chosen, and p-values come out too small |
| Mahalanobis distances on random projections (mud-pod, arXiv 2311.16614) | made for many features | [abstract] |
| Our own: AuToMATo (EX10) | 34 of 35 empty sets right, but "one" on five sets with groups | strict: the same direction as our error |

## 3. What we would build
1. **Two questions instead of one.** First a forest for "one or several?" on measures of the whole set. Then, if several, the judge picks among the other answers and never sees "one".
2. **One new measure:** the dip of all pairwise distances (on at most 900 points).
3. **The cut-off is learned, not assumed:** inside the training families, leave one out in turn and take the cut-off with the best mean AR. The tested family is never used.
Not now: luck data for each set (many times the cost; and the luck model for bent shapes is the open problem of EX3).

## 4. The check question: is it the right component?
**For the made-up collection, yes:** 81.0 of 157.8 AR lost. **For the other two hardly:** one of the 32 sets (engytime), none of the nine real sets. So this cannot bring the whole system to .85; the real sets need steps 2 to 4 of the plan.

## 5. Traps
- Rings and curves have now been looked at three times. Fresh draws guard only against luck; **the test needs at least one family of shapes not made yet.**
- The learned cut-off may differ much between families; report its spread.
- 35 of 35 empty sets is ours to lose: must stay at least 33.
- The dip of distances looks at the whole set: many small groups may give one smooth hump.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX15 | First question by its own forest, cut-off learned on other families | -.025 AR (-.035 to -.016) against one forest; wrong "one" 90 against 74, wrong splits 28 against 12 | **A gate that overrules the judge is out.** The order is good (AUC .97), the cut-off does not carry over. Its measures may help inside the judge |
