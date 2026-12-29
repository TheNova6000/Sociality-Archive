# C41. The guide: at every step of a tree, one group or two? Then entropy-style recursion

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 01:12, at the owner's word (about 01:10): *"from all research on properties on groups lets build a guiding system lets also use entropy recursion for guiding ... whats good method which sits right with our currect system"*. Component: how one answer is taken from a tree (between proposer and judge). EX20 stays on hold.

## 1. Reasons, each from a result
| Result | What it asks for |
|---|---|
| look73: closure, stay, short catch needless splits; predict, links catch wrong joins; none both | use both camps together |
| look74: closure fails among 200 finished answers; look73: it wins against a group's own halves | ask the question **locally**, at a split |
| look75: the right rung is on the ladder (.795 with several groups), the stop fails | keep the tree, replace the stop |
| E64: the judge scores every answer alone; the number of groups is over 95% of its loss | decide the number by many small decisions, not one large one |
| C30: HBCL and Bayesian clustering weigh every cut with one recursion | the best cut of the whole tree in one pass |

## 2. Ways to do it
| Way | Read | Verdict |
|---|---|---|
| Bayesian hierarchical clustering, HBCL's recursion | [sections 1 to 3, C30] | recursion taken; their score of a group assumes a shape |
| HDBSCAN's excess of mass, FOSC (Campello) | [passages, from second sources] | same recursion with one fixed property (stability); never says one group by default |
| Luck test at each split, top-down (our v1.3) | own result: 2 of 32 | one property, and an early wrong stop cannot be taken back |
| Dynamic programming for pruning (2212.05367; Comm. Stat. 2025) | [abstract] | fixed loss, number or price to be set |
| **Learned quality of a group + recursion** | not found in two searches (not a claim that it is new) | **chosen** |

## 3. The guide
1. Trees: the entropy ladder (card C40) and Ward's.
2. For every group of the tree that could be one: how good is it as a group? Target in practice = overlap with the best matching true group (shared points / all points of both: 1 = exact; too small **and** too large both cost). A forest learns this from properties of the group's own split and of the split that made it: links, closure, stay, prediction, magnets, two clouds against one (BIC), gap in density, dip, sizes, life on the ladder.
3. Recursion: **value(group) = the larger of size x quality and value(left) + value(right)**. One pass gives the best cut. No threshold, and "one group" is an ordinary outcome.
4. Of the two trees, the one with the higher value.

## 4. First test: `code/ex/look76.py` (plan written 2026-12-24 01:12, before the run)
*Sets:* the first 12 of each of 15 kinds of EX18's test sets with up to 1,500 points, so the judge's picks (A, D) on the **same sets** are known. Kinds left out as there: shapes in pairs, tables one at a time. The guide practises on about 11 sets per kind, the judge had 60.
- **G1.** With the true overlap in place of the forest, the recursion reaches .85 on all sets (is the tree good enough?).
- **G2.** The guide is at least .08 above the ladder's own stop (`stable`).
- **G3.** The guide lies between -.08 and +.02 of judge D.
- **G4.** Its loss by "too many groups" is smaller than D's.
- **G5.** Taking the better of guide and D for each set (with labels, a ceiling) is at least .03 above D: they fail on different sets.
*Goes on if* G4 or G5 holds: the guide's cut goes to the judge as an answer and as a measure, small test with a shuffled control. *Pre-mortem:* quality learned on made-up kinds may not carry over (E64, look63, look64: learned numbers did not); errors add up over many nodes; Ward's tree is wrong for rings, the ladder's for overlapping tables.

## 5. Result of look76 (2026-12-24 01:15; 180 sets, the same for all columns; kinds left out for judge and guide)
| Mean AR | Judge A | **Judge D** | **Guide** | Ladder tree only | Ward tree only | Ladder's own stop | HDBSCAN | Guide with true overlap | Best in the judge's list |
|---|---|---|---|---|---|---|---|---|---|
| All, 180 | .711 | **.754** | .678 | .696 | .601 | .617 | .473 | .854 | .917 |
| Shapes, 120 | .818 | .819 | .791 | .813 | .684 | .766 | .563 | .901 | .950 |
| Tables, 60 | .497 | **.624** | .453 | .462 | .436 | .319 | .292 | .760 | .849 |

| Loss by | too many groups | too few | right number, wrong cut |
|---|---|---|---|
| Judge D | .116 | .048 | .002 |
| **Guide** | **.062** | **.170** | .009 |

Guide minus D: -.076 (-.118 to -.035). Loss by "too many", guide minus D: **-.054 (-.080 to -.030)**. Better of guide and D, picked with labels: **+.040 (+.020 to +.063)** above D. One-group sets right: guide 40 of 43, D 37. Several groups called one: guide 25 of 137, D 8.
**G1 held** (.854, just). **G2 failed** (+.061, +.019 to +.104; asked .08). **G3 held** (-.076). **G4 held. G5 held.** By the rule it goes on, as an answer and a measure for the judge, not instead of it.
*Reading:* (1) The first part that loses less by "too many" than the judge. Partly a trade: it leans to too few, so this alone is no gain. (2) The two fail on different sets, mostly shapes (+.054 there, +.011 on tables). (3) The quality guess is good on average (correlation .85 inside a set) but the recursion adds small errors up. (4) It had 11 sets per kind to learn from, the judge 60. (5) The choice between the two trees does not pay: the ladder tree alone is higher (.696). Seen after the result, so not adopted here. (6) What the forest uses most: share of the points, how much leaves the group, size, life on the ladder, magnets.
*Not checked:* why it leans to too few. Guess: a forest pulls its guesses to the middle, which costs many small groups more than one large one.

## 6. Does a judge get better when it sees the guide? `code/ex/look77.py` (plan written 2026-12-24 01:16, before the run; laptop, for the talk about EX20)
Same 180 sets. Three small judges, practice on the other kinds with tables, about 168 sets each: **S0** = D's columns; **S1** = S0 + four guide columns (AR of the answer with the guide's cut; the same with the ladder tree's cut; distance in log number of groups to the guide; the guide's value); **S1s** = S1 with those columns dealt to other answers of the same set. **No leak:** for a practice set the guide comes from forests that saw neither its kind nor the tested kinds (four folds of kinds inside each round).
- **N1.** S1 minus S1s above 0 on all sets, with its interval. **N2.** S1 loses less by "too many" than S0. **N3.** S1 minus S0 on shapes +.01 or more; tables within .02 of S0.
*Goes into the proposal for EX20 if* N1 holds. *Pre-mortem:* 180 sets are few; agreement with the guide is near to agreement with other answers, which the judge has; four folds make the guide weaker in practice than in the test.

## 7. Result of look77 (both halves complete 01:47, 2026-12-24; 180 sets, 15 kinds)
| Mean AR | S0, without the guide | S1, with it | S1s, shuffled | S1 minus S0 | S1 minus S1s |
|---|---|---|---|---|---|
| All, 180 | .721 | .729 | .740 | +.008 (-.034 to +.049) | **-.011 (-.049 to +.027)** |
| Shapes, 120 | .786 | .828 | .810 | +.042 (-.006 to +.094) | +.018 (-.028 to +.063) |
| Tables, 60 | .591 | .530 | .601 | -.061 (-.136 to +.010) | **-.071 (-.140 to -.004)** |

Loss by "too many": S0 .139, S1 **.087**, S1s .120. By "too few": .051, **.092**, .049.
**N1 failed. N2 held. N3 failed** (shapes yes, tables lose more than .02). **By the rule the guide stays out of the proposal for EX20.**
*Reading:* the judge follows the guide in both directions: fewer "too many", about as much more "too few". It moves the error, it does not remove it. On `overlap` (.56 to .42) and `skewed` (.63 to .51) it pulls the judge down to its own mistake. The +.040 of look76 was a ceiling with labels and did not turn into a gain. *Shapes only* looks better, but that was seen after the result and does not beat the shuffled control there either.
*Limits:* small judges (about 168 practice sets), wide intervals: a gain or a loss of .03 would not be seen. *Run note:* one half was stopped by the memory guard and run again; no result was read before both were complete.

## 8. Corrections after the outside review (2026-12-24 01:51; [review](../review-2026-12-24.md))
- **G5 says little:** any second voice gives such a ceiling. Untrained ladder stop +.038, guide +.040, judge A +.025. The learning added +.002 (-.015 to +.019).
- **As an answer the guide is useless:** never better than the best one listed (0 of 180).
- Section 1: "over 95% of its loss" overstates; a judge told the number wins back about 60% ([error-classes](../error-classes.md)).
- Scored like the judge, without stray points, the guide has .681 instead of .678 [reviewer's figure].

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| look76 | guide alone on 180 of EX18's test sets | .678 against D .754; better of both +.040 | joins the judge as one more voice; not a replacement |
| look77 | the guide as four columns of a small judge, 180 sets | S1 minus shuffled -.011 (-.049 to +.027); tables -.071 | not in EX20; its fault, too few groups on overlapping and lopsided tables, comes first |
