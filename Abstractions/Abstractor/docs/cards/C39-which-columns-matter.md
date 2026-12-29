# C39. Which columns separate the groups, and do the answers agree on them?

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Opened 2026-12-24 00:27, from the owner's idea (2026-12-24, about 00:25). Component: the judge (measures), perhaps later the proposers (column weights, idea I53). Related: [C33](../../../docs/component-research/C33-answers-for-real-tables.md), [C36](C36-choosing-like-hbcl.md), [C38](../../../docs/component-research/C38-one-new-plan.md).

## 1. The idea in the owner's words
*"what we try to use svd and try to see what columns r actually important? over or across classes and groups this may give us weights of data points ... take a dataset use our current model to get many classes and then try them with svd and see how many have them consistent and what if we find a correlation or some relation between svd or other methods and clustering and classes for abstraction in a way this can act as heustic which we were searching from morning"*

## 2. The same in research terms
| The owner's words | Research term |
|---|---|
| SVD to see which columns matter | PCA loadings; for given groups: SVD of the group means = between-class scatter, the numerator of linear discriminant analysis (LDA) |
| important columns, weights | feature weighting, feature importance for clustering |
| across classes and groups | one-against-the-rest profiles; common directions |
| many answers, see how many are consistent | cluster ensemble; here: agreement about **columns**, not about members |
| relation between SVD and clustering | Ding and He 2004: relaxed k-means = PCA; k groups live in at most k - 1 directions |
| a heuristic | internal validity index |

## 3. What is known
| Source | What it says | What it means for us | Read |
|---|---|---|---|
| Ding and He, ICML 2004, *K-means clustering via PCA* | The relaxed solution of k-means is given by the first k - 1 principal components | SVD and k-means look at the same thing: SVD alone favours k-means-like answers | [abstract] |
| Ding and Li, ICML 2007, LDA-Km | Group, find the separating directions, group again in them | Our loop "groups -> columns -> groups" exists as a proposer | [abstract] |
| arXiv 2604.19091 (2026), centred singular value thresholding | Number of groups = singular values above sqrt(p) + sqrt(n) + log n, plus one. Iris 2 of 3, USPS 10 of 10. Needs round noise of **known** size; breaks fast when the noise differs by column (right to 1.4 times, then 0%) | A cheap number of groups, but our tables break its assumptions | [passages] |
| arXiv 2503.00379, FIR | Weight of a column = 1 / its spread inside the groups; indices then follow AR better when there are useless columns (silhouette .76 to .95); not tested for choosing k | Already in EX17 as `fsil`, a small part of its +.015 | [passages] |
| arXiv 2606.14592, Cluster LOCO | Columns that **differ** between groups are not always the ones that **made** the groups (double dipping: groups made from the data always look separated in it) | The main trap here: every answer looks good on its own columns | [passages] |
| arXiv 2603.19840 | Importance of columns from many bootstrap runs; does **not** use agreement on columns as a validity measure, k must be known | The gap: nobody found who judges an answer by agreement about columns | [passages] |

## 4. First test: `code/ex/look70.py` (plan written 2026-12-24 00:27, before the run)
*Data:* known sets with 4 or more columns: 14 of each of the five kinds of table, 6 of each kind of shape that has them. No labels are used by the measures; AR only checks them.
*For every answer with two or more groups:* how much of each column's spread lies between the groups (adjusted eta squared) = its **column profile**. Then
| Measure | Question |
|---|---|
| `agree` | Is this profile like the average profile of the answers of **other methods**? (cosine) |
| `share` | How much of the spread between the group means lies in the data's own first k - 1 singular directions? |
| `rank` | How many singular values of the group means (in units of the spread inside) stand above noise, against k - 1? |
| `across` | Do the groups, each against the rest, use the same columns? (mean cosine) |
| `few` | Is the separation held by few columns or spread over all? |
| `weak` | Distance of the closest two groups after LDA scaling |

*How they are read:* rank correlation with AR inside each set, averaged over sets (interval by drawing sets), beside silhouette; and the same after taking out what number of groups, silhouette, `dip_min` and the full-covariance BIC already say (partial rank correlation).
- **S1.** `agree` follows AR: mean correlation at least .30.
- **S2.** `share` follows AR less than silhouette does (it favours k-means).
- **S3.** At least one measure keeps a partial correlation whose interval is above 0 and whose mean is at least .05.
- **S4.** `weak` has the largest partial correlation: needless cuts have a close pair.

*Goes on if* S3 holds: the measures that pass go to the judge on all 900 sets with a shuffled control. *Pre-mortem:* two earlier blocks of measures (EX17, look68) correlated and still gave the judge little or nothing; with two columns (most benchmark sets) a profile says nothing, so any gain is for tables; the average profile is made by the same methods that make the mistakes; double dipping.

## 5. Result of look70 (2026-12-24 00:28 and 00:30; 73 sets: 55 tables, 18 shapes)
| Measure | With AR | Left over after number, silhouette, `dip_min`, BIC | Left over after agreement about **members** as well (check added after the result) |
|---|---|---|---|
| **`agree`** (other methods name the same columns) | **+.41** (+.33 to +.48) | **+.26** (+.20 to +.32) | +.06 (+.01 to +.11) |
| `rank` (directions of the group means above noise) | +.28 (+.21 to +.33) | +.03 (-.03 to +.09) | +.07 (+.02 to +.11) |
| `share` (group means lie in the data's first directions) | +.04 (-.02 to +.09) | +.14 (+.10 to +.19) | +.04 (+.00 to +.08) |
| `across`, `few`, `weak` | +.04, +.04, -.09 | -.05, -.12, -.04 | -.02, -.01, -.09 |
| silhouette, for comparison | +.29 (+.22 to +.37) | | |
| agreement about members (already in the judge) | +.67 to +.73 | | |

**S1, S2, S3 held; S4 failed.** *Reading:* the idea is right: when methods agree which columns matter, the answer is more often good. But most of this is known to the judge already, because methods that agree on the columns also agree on the members, and that says more. What is really new is small (+.06, +.07).

## 6. The second question of the owner: a property from physics (2026-12-24, about 00:30)
*"can u think classes abstraction or groups clusters have any property which is defined which we can use it as heursitic in guiding us"*
| Theory | The defined property of a group | State with us | Read |
|---|---|---|---|
| **Heat** (Rose, Gurewitz and Fox 1990, statistical mechanics of clustering) | Minimise free energy at temperature T. A group splits like a phase change at **T = 2 x the largest eigenvalue of its covariance** (its largest singular value squared, per point) | in survey 4 and the early trees | [abstract, passages] |
| **How long it lives** (Srivastava et al., AAAI 2019, 1811.00102) | The right grouping lives over the longest range of log temperature: v(k) = log(largest eigenvalue at k - 1 groups / at k groups). Right number on 13 of 14 sets (next best rule 7), wrong on iris; round groups assumed in the example, kernel widths for rings set by hand | read before, **never given to the judge** | [passages] |
| Split and merge margins (2611.22000, 2026) | A fixed grouping is stable between a split temperature and a merge temperature; not used to choose the number | new to us | [passages] |
| **Magnets** (Blatt, Wiseman and Domany 1996) | Heat a Potts magnet on the points: real groups stay aligned over a range of heat | unseen in the method map | [abstract] |
| **Information** (Still and Bialek 2004) | The size of the data sets the lowest useful temperature: a largest number of groups that can be resolved | only read | [abstract] |

*What joins the two questions:* the split temperature **is** an SVD quantity. SVD and thermodynamics give one measure, not two.

## 7. Second test: `code/ex/look71.py` (plan written 2026-12-24 00:32, before the run)
For every answer, from the covariances of its groups:
- `range` = log(lowest temperature at which two of its groups would melt together / highest temperature at which one of its groups would split): how long this very grouping lives.
- `last` = Srivastava's v(k) inside one method's own series of numbers, divided by the step in log k (our numbers of groups are not consecutive).
- `line` = our own form against long thin groups: for each closest pair, the spread of both together over the larger spread of one, only **along the line between their centres**; the smallest over the groups.

Sets: the 73 of look70 + 6 of each other kind of shape. Same reading, with members' agreement among the known measures from the start.
- **T1.** `line` with AR: at least +.20.
- **T2.** `range` and `last` do worse on shapes that are not round (rings, curves) than on `gauss` and `many`.
- **T3.** At least one keeps +.05 or more, interval above 0, beside everything the judge already sees.

*Goes on if* T3 holds, together with `agree` and `rank` of look70: one test in the judge with a shuffled control. *Pre-mortem:* `line` is close to silhouette and to the border measures that gave nothing in look68; a cut through one hump makes both halves narrower along the line, so needless cuts do not get 0, only a low value.

## 8. Result of look71 (2026-12-24 00:34; 96 sets: 55 tables, 41 shapes)
| Measure | With AR, all | Tables | `gauss`, `many` (7 sets) | `rings`, `curves` (9 sets) | Left over beside what the judge knows |
|---|---|---|---|---|---|
| `range` | -.10 (-.16 to -.04) | -.06 (-.13 to +.01) | .00 | -.60 | -.05 (-.10 to -.01) |
| `last` (Srivastava) | -.01 (-.03 to +.02) | .00 (-.03 to +.03) | +.10 | -.23 | .00 (-.02 to +.01) |
| `line` (ours) | +.07 (-.01 to +.15) | +.24 (+.15 to +.33) | -.10 | -.64 | .00 (-.04 to +.04) |
| silhouette | +.19 | +.24 | +.60 | -.62 | |

Mean AR of the answer picked by one measure alone, no judge (all / tables): `range` .46 / .38, `last` .27 / .18, `line` .47 / .41, silhouette .28 / .10, best possible .86 / .81.

**T1 failed** (+.07, needed +.20; tables alone reach +.24, but that split was not the prediction). **T2 held. T3 failed:** nothing is left over. By the rule in section 7, **the heat measures do not go to the judge.**

*Reading:* heat in this form uses distance to a centre, so it asks "is this a ball?". That is right for balls and wrong for rings. As a **single** rule for picking, `range` and `line` beat silhouette here, but the judge already holds that knowledge. Seen after the result, so only a lead. *Not tested:* heat on a neighbour graph (Potts magnets), which needs no balls. The published 13 of 14 is not contradicted: other sets, one series of answers per set, kernel widths by hand; and only our stand-in for v(k) was tested.

## 9. What the experiments showed, and what goes on
- look70: the idea is right, little of it is new to the judge. look71: heat measures add nothing.
- `agree` (columns, across methods) and `rank`: passed S3's wording for `agree` only (+.26; `rank` +.03 there, interval crosses 0). Beside agreement about members both are small (+.06, +.07), found in a check added after the result. **Candidate** for one test in the judge with a shuffled control, after EX19; expected gain small.
- Potts magnets: idea I68, the next physics look, card section first.
- Column weights as new **answers** (I53). *Corrected 2026-12-24 00:36: this line first said "still untested". Wrong: card C33, 4c tried them on 2026-12-23 14:56; best possible AR +.0047 (0 to .0108) on 36 made-up tables, under the +.01 asked for. Untested only on real tables other than our nine, and never in a full experiment.*

## 10. Third test: magnets (idea I68), `code/ex/look72.py` (plan written 2026-12-24 00:37, before the run)
*Sources:* Blatt, Wiseman and Domany 1996/97, cond-mat/9702072 [passages, web version through a summary]; Yelibi and Gebbie, 1810.02529 [passages, same way].
*Recipe as published:* neighbours = mutual 10 nearest plus the smallest spanning tree; pull between neighbours = exp(-d squared / 2a squared) / mean number of neighbours, a = mean neighbour distance; q = 20 states; Swendsen-Wang steps (freeze a bond between equal spins with chance 1 - exp(-pull / T), give each frozen piece a new spin); G = chance that two neighbours move together; groups = pieces with G above .5, each point also joined to its strongest neighbour. *Ours:* 12 temperatures, .15 to 1.6 times their estimate of the highest transition; 100 steps after 20 to settle (theirs: 1,000).
*Known limits:* a stable range appears only for groups of equal density (1810.02529); there wine .82 and iris .65 AR **with the temperature chosen by the labels**; k-means told the number .85 and .73.
*Three measures for every answer:* `match` = highest AR between the answer and the magnet's groups at any temperature; `life` = the mean of that AR over the temperatures; `bond` = highest value over temperatures of (weakest G inside a group) - (strongest G between two groups).
Same 96 sets and same reading as look71. No labels in the measures.
- **M1.** `match` follows AR at +.40 or more on all sets, and is above 0 on `rings`, `curves` (where the heat measures had -.6).
- **M2.** It is weaker on tables than on shapes.
- **M3.** At least one keeps +.05 or more, interval above 0, beside what the judge knows (number, silhouette, `dip_min`, BIC, agreement about members).
*Goes on if* M3 holds: to the judge, with `agree` of look70, against a shuffled control. *Pre-mortem:* `match` is one more agreement measure, and the judge has four; near relative of single link and HDBSCAN, both in the list; 100 steps are noisy; same 96 sets for the third time.

## 11. EX20: SVD and columns inside the judge, on Kaggle (draft 2026-12-24 00:39; asked for by the owner about 00:37: *"in kaggle lets build a version with svd and really test it on our current model"*)
Not sent before EX19 is read and its lessons are in the plan (LAB-RULES §13G). The log entry `## EX20` is written then. The long run on fresh sets, until now called EX20, becomes **EX21** (`ex21m.py`, `ex21.py`, `recount21.py`), so that it can carry the SVD columns if they help.
*Sets:* EX18's 1,140 (900 known, 240 new), 960 of them tested. *Judges:* **B** = the judge EX19's rule names; **S** = B + the six columns of look70; **Ss** = B + the same six, dealt to other answers of the same set (control). Same left-out rules, 100 trees. Program `ex20.py`, reader `recount20.py`.
*Draft predictions:* **P1** S minus Ss on all sets between 0 and +.015. **P2** more on tables than on shapes. **P3** its interval lies above 0. **P4** shapes and `drops` not below -.01 against B.
*The columns go to the long run only if* P3 and P4 hold and S is above B on all sets (coded in `recount20.py` before the run).
*Pre-mortem:* look70 found only +.06 beside what the judge knows; same 900 sets once more; many sets have two columns, where "which column" says little; a forest with 96 columns may ignore six.

## 12. Other defined properties of a group or a level (asked again by the owner, 2026-12-24 00:40)
| Property | Definition in one line | With us |
|---|---|---|
| Closure, strong lumpability (Rosas 2024; survey 11) | members of a group move on to the other groups in the same way, so the group level predicts itself | toy chains only (T1b, V7); **never a measure for the judge** |
| Slow and fast (gap in the eigenvalues of a random walk) | a walker mixes fast inside a group and leaves slowly; number of slow modes = number of groups | spectral answers are in the list; conductance alone was poor in X17 |
| Causal emergence (Hoel 2013) | the coarse view can predict better than the fine one | read as abstract; needs data that move in time |
| Shortest description (MDL) | a group must save more than it costs to describe | close to BIC, which the judge has |
| More links inside than chance (modularity) | compare with a random graph | tested in R7 |
| Tree distance (ultrametric) | d(a,c) at most the larger of d(a,b), d(b,c) | our trees rest on it; a score for the whole data set, not for one answer |
| Kleinberg's three wishes | no rule for grouping meets scale invariance, richness and consistency together; for **quality measures** the clash goes away (Ackerman and Ben-David 2008) | supports a judge that scores answers |

*Read:* four web searches [abstracts, passages], plus our own surveys. *Lead (idea I69):* put a random walk on the data's neighbour graph and measure for each answer how closed it is. Not built; needs its own plan.

## 13. Result of look72, magnets (finished 00:42, 2026-12-24; same 96 sets)
| Measure | All, with AR | Tables | Shapes (41) | `rings`, `curves` (9) | Left over beside what the judge knows, all | Left over, shapes | Left over, tables |
|---|---|---|---|---|---|---|---|
| `match` | +.43 (+.34 to +.52) | +.21 (+.09 to +.33) | +.72 (+.63 to +.81) | +.77 (+.71 to +.83) | +.12 (+.05 to +.20) | +.33 (+.21 to +.45) | -.03 (-.12 to +.05) |
| **`life`** | +.42 (+.32 to +.52) | +.16 (+.04 to +.29) | **+.76 (+.65 to +.87)** | **+.92 (+.88 to +.95)** | **+.18 (+.09 to +.28)** | **+.49 (+.35 to +.61)** | -.04 (-.14 to +.05) |
| `bond` | -.01 (-.08 to +.06) | -.12 | +.13 | +.31 | +.04 (.00 to +.09) | +.06 | +.03 |
| silhouette | +.19 | +.24 | +.12 | -.62 | | | |

Picking by one measure alone, mean AR on all sets: `match` .41, `life` .40, silhouette .28, best possible .86.

**M1, M2, M3 held.** *Reading:* magnets see shapes that heat (look71) could not, and what they say is new to the judge there; on tables they say nothing new. So SVD columns (mostly tables) and magnets (shapes) are tried side by side. *Limits:* third look at the same 96 sets; 9 sets of rings and curves; "left over" is a rank correlation, not a gain in AR: two earlier blocks had one and gave the judge little.

## 14. EX20, plan changed before anything was sent (2026-12-24 00:46)
Two notebooks at once, same 1,140 sets. Part 0: **B** (EX19's judge), **S** (B + six SVD columns), **Ss** (control). Part 1: **M** (B + three magnet columns), **Ms** (control), **SM** (B + all nine). Added draft predictions: **P5** M minus Ms above 0 on shapes with its interval; **P6** M minus Ms on tables between -.01 and +.01. The rule of section 11 holds for each block on its own; SM goes instead if both blocks pass and SM is the highest.

## 15. What do true groups have in common? `code/ex/look73.py` (the owner's question; plan written 2026-12-24 00:49, before the run)
*The owner:* *"lets test closure too ... order and disorder what do u think about that idea? is it correct or not ... maybe ... every group follows a equation ... take real groups and try all of these"*. Here "real groups" = the true groups of made-up data; the nine real sets stay out, because they may not choose anything.
*Sources:* closure: survey 11 (Rosas 2024 [passages]); predictive information of a grouping: Geiger's survey 2204.13896 and the entrogram paper 1711.01987 [abstract, passages of a search]; equations: GPCA, Vidal, Ma and Sastry 1202.4002 [abstract, passages of a search]; the smallest singular value of the squares and products of the columns as "how well does one quadratic equation fit this group" is our own simple form.
*Sets:* 10 of each of 15 kinds, two or more groups, fresh design seed 7790. For each the **true grouping against four spoiled ones**: `cut` (largest group cut in two by k-means), `join` (two closest groups made one), `shift` (the 15% of points nearest to another group given to it), `luck` (labels shuffled).
| Property | Number, higher = more real |
|---|---|
| `order` | spread between groups over spread inside, corrected for their number (Calinski-Harabasz): the owner's first idea |
| `raw order` | the same without the correction |
| `closure` | minus the lumpability gap: walk 8 steps on the 10-neighbour graph; does knowing the point, and not only its group, tell more about the next group? |
| `predict` | what the group now tells about the group after 8 steps, minus the gap |
| `stay` | lowest chance, over groups, that the walker is still inside after 8 steps |
| `links` | modularity |
| `short` | BIC of one full normal cloud per group |
| `equation` | how much better one quadratic equation per group fits than one for all the data |
| `magnet` | `life` of look72 |
*Reading:* share of sets where the truth beats the spoiled grouping (.5 = says nothing), 95% interval by drawing sets.
- **Q1.** Every property beats `luck` on 90% or more.
- **Q2.** No property beats both `cut` and `join` on 80% or more of all sets.
- **Q3.** `closure` beats `cut` on 80% or more, but `join` on under 50%: a coarser view can be closed too, so closure finds levels, not one answer.
- **Q4.** `raw order` always prefers the cut; `order` beats `cut` on shapes on fewer than 70%.
- **Q5.** `equation` beats `join` on `rings` on 80% or more, and is weak elsewhere.
*Use:* a property that beats `cut` on 80% or more and is not in the judge is the first lead against "too many groups", the fault nothing has moved. *Pre-mortem:* spoiled groupings are simpler than the judge's real rivals; made-up shapes are ours; walk length 8 and 10 neighbours are one choice each, not tuned.

## 16. Result of look73 (2026-12-24 00:51; 150 sets, one part, 114 s)
Share of sets where the truth beats the spoiled grouping:
| Property | `cut` (one too many) | `join` (one too few) | `shift` | `luck` |
|---|---|---|---|---|
| `order` (the owner's first idea, corrected for number) | .67 (.59 to .75) | .63 (.55 to .71) | .93 | .96 |
| `raw order` | **.00** | 1.00 | .93 | .96 |
| **`closure`** | **.81 (.75 to .87)**, shapes .89, tables .66 | .31 (.24 to .39) | .93 | .33 |
| **`predict`** | .03 | **.92 (.87 to .96)** | .97 | .99 |
| `stay` | .81 (.77 to .84) | .38 | .80 | .93 |
| `links` | .28 | .89 | .96 | 1.00 |
| `short` | .78 (.71 to .85), tables .90 | .37 | 1.00 | 1.00 |
| `equation` | .00 | 1.00 | .97 | 1.00 |
| `magnet` | .77 (.69 to .83), shapes .90 | .65, shapes .77 | .95 | .96 |

**Q1 failed** (closure beats luck on .33 only: shuffled groups are all left in the same way, so they are closed and empty of meaning). **Q2, Q3, Q4 held. Q5 failed in its second half:** `equation` never prefers a join and always prefers a cut, on every kind; my form has no price for more equations, so it does not test the owner's idea fairly.
*Reading:* (1) Order against disorder is right as a definition but needs a price for each group: uncorrected it always wants one more. (2) No property is enough alone. They fall into two camps: **against needless splits** (closure, stay, short) and **against wrong joins** (predict, links). A real level sits where both agree. (3) By the rule of section 15 `closure` and `stay` are leads against "too many groups"; `stay` is a near relative of the conductance measures the judge has, closure is not.

## 17. Fourth test: closure on the judge's own answers, `code/ex/look74.py` (plan written 2026-12-24 00:52, before the run)
Same 96 sets and reading as look72. Per answer: `closure`, `predict`, `closed share` = 1 - gap / information (chosen after look73, exploratory) and, for the group count only, `too many` = the same rank correlation inside answers with **at least the true number** of groups.
- **R1.** `closed share` follows AR at +.30 or more on all sets. **R2.** At least one keeps +.05, interval above 0, beside what the judge knows **and** `life`. **R3.** Among answers with at least the true number, `closure` keeps a correlation above 0 with its interval beside number and silhouette.
*Goes on if* R2 or R3 holds: a third block of EX20, own control. *Pre-mortem:* closure falls when the number grows, so it may only repeat the number; walk on the same graph as the magnets.

## 18. Result of look74, closure on the judge's own answers (read 00:57, 2026-12-24; 96 sets)
| Measure | With AR, all | Tables | Shapes | Left over beside what the judge knows and `life` | Among answers with at least the true number |
|---|---|---|---|---|---|
| `closure` | -.26 (-.33 to -.17) | -.44 | -.01 | -.14 (-.19 to -.08) | -.26 (-.35 to -.17) |
| `predict` | +.04 (-.07 to +.15) | +.21 | -.18 | -.01 (-.07 to +.05) | -.06 (-.16 to +.04) |
| `closed share` | +.19 (+.10 to +.27) | +.25 | +.11 | +.01 (-.05 to +.06) | +.19 (+.10 to +.27) |

**R1, R2, R3 failed** (R3 was about `closure`: negative). **By the rule, closure does not go into EX20.**
*Why it won in look73 and loses here:* there the rival was the truth with one group cut; here there are about 200 rivals, many of them nearly empty of meaning (one big group and a few outliers). Such an answer is almost perfectly closed, like the shuffled labels in look73 (.33). *Not checked:* that this is the cause; it fits both results. `closed share` corrects for it and is positive, but tells the judge nothing new.
*What stays:* closure is a fair property of a true level (look73) but a poor way to choose among many answers. Its other use, **when to stop splitting** while going down from the big class (idea I71), compares a group with its own two halves, which is the case where it won on .81. Not tested yet.

## 19. Corrections after the outside review (2026-12-24 01:51; [review](../../../docs/review-2026-12-24.md))
- **Section 13, magnets:** all 96 sets had several groups. On 43 sets with **one** group, `life` puts "one" first on only 21 (mean .22, best split .32). So "new to the judge" holds for sets with several groups only, and as a measure it may bring back the splitting of single groups. Not to Kaggle before that is solved.
- **Section 9:** `share` passed S3 as well (+.14, +.10 to +.19); `rank`, `across`, `few`, `weak` did not. Only `agree` and `share` may go on.
- **Section 16:** `stay` beats the cut on .61 and the join on .20 when ties (39%) are not counted as half. It is no lead. `closure` has no ties.
- **Sections 11 and 14** (EX20 draft) are withdrawn: wrong base, too easy a rule, one seed.

## 20. Magnets inside the judge, EX22 (plan 2026-12-24 07:17; full plan in the [log](../../../docs/experiment-log-ex.md), `## EX22`)
*Why again, after the review:* EX21 shows that thin and ring shapes cut in pieces are the largest common fault of the fresh and the 32 sets; `life` is the only measure of ours that follows AR there (+.92 on 9 sets of rings and curves, +.68 beside what the judge knows). *The known danger:* alone it is right on only 21 of 43 one-group sets. Inside a forest it stands beside 93 other measures, which call 0 of 35 empty sets several groups; whether that is protection enough is the question, so one-group sets are a floor of the rule.
*Forests voting together:* averaging the scores of several forests before picking is how a forest itself works (Breiman 2001 [known]); no new research was needed, only the check whether it changes our picks (E69).

## 21. Result of EX22 (2026-12-24 09:28)
**What the experiments showed:** as columns of judge DW the magnets give -.002 (-.011 to +.006) on 960 sets; `rings` and `curves` +.024 (-.004 to +.055), `boxes` and `drops` lose. Out in this form. As a suggestion: EX23, card C43.
