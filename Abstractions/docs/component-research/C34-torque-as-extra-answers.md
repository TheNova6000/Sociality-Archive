# C34. Torque Clustering's tree as extra answers (component 2, the proposer)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Written 2026-12-23 10:15, while EX14 ran. **The tree is written and checked on toy data (2026-12-23 11:35, `code/ex/torque.py`); no score on any collection.** Plan step 3 in [LOOP-REBUILD.md](../LOOP-REBUILD.md); comes after shared-shape mixtures ([C33](C33-answers-for-real-tables.md)).

## 1. How it works
1. Every point starts as its own group. Each group joins its nearest group **if that one is at least as heavy** (has at least as many points). All such joins of one round happen together; repeat until one group is left.
2. Every join gets a number: size of one side x size of the other x distance squared. Large = both sides heavy **and** far apart = probably a wrong join.
3. Undo the wrong joins. What stays connected is a group.

Distance between groups: closest pair of points, or centres. The authors used cosine distance on everything but 2-D data.

## 2. Same component elsewhere: did it work?
| Who tested | Result | Read |
|---|---|---|
| Its authors, arXiv 2004.13160 | best on most of 13 sets, number right on 10 of 12; the other methods were told the number | [passages] |
| Hofmeyr 2025, arXiv 2503.09134, 48 real tasks | cosine distance: best on more tasks than any other of 11 methods, yet mean plain accuracy only .507 (k-means + silhouette .554) | [passages] |
| Leiber et al. 2026, arXiv 2612.30845, 11 real sets | mean AR .225 (HDBSCAN .685) | [passages] |

**Why it fails there.** On seven of the 11 real sets it returned between 84 and 10,991 groups, against 2 to 20 true ones for most of them; on empty data about 320 to 360. Example: handwritten digits, 5,618 groups for 10. **So its rule for which joins to undo breaks.** Whether its tree is good on those sets is *not known* from the paper [inference].

## 3. Other ways to do the same job
| Way | Compared with Torque |
|---|---|
| Single link (in EX14) | also joins by closest pair, but ignores size, so single stray points become groups |
| Our spanning-tree cuts (`tree.25`, `tree.08`) | also look at both sizes, by a minimum share; Torque weighs size smoothly |
| Ward (in the list) | size and distance too: n1 n2 / (n1 + n2) x distance squared between centres. **Closest relative**; Torque with centres may add little |
| FINCH | joins first neighbours without looking at size; gives a few levels only |

## 4. What we would build
**Its tree without its stopping rule.** The paper itself says: if K is known, undo the K-1 joins with the largest number. We do that for every K in our grid and let the judge choose. Its own automatic answer is kept as one more answer.
- Versions: closest pair with straight distance; closest pair with cosine distance. Centres only if these two help.
- Fits rule 7: explained in a minute, NumPy and SciPy only. Written from the paper, **not** from the authors' code (licence not checked).

## 5. The check question: is it the right component?
**Open, and the first test must answer it cheaply:** does it raise the best possible answer over what Ward, single link and our tree cuts already give? If not, it is dropped, whatever its own score is.

## 6. Traps to test before any run
- Two groups that are each other's nearest and equally heavy: one join, not two.
- Equal distances (repeated rows): the result must not depend on row order more than single link's does.
- Cosine distance needs a centre: rows of zeros have no direction; on 2 or 3 features it is only an angle.
- One far point: distance squared is huge, size 1. Check that it does not use up a cut.

**Checked 2026-12-23 11:35 on toy data (`code/ex/torque.py`):**
| Trap | Result |
|---|---|
| Equal and nearest to each other | one join; also on a grid where all distances are equal (143 joins for 144 points) |
| Repeated rows, order shuffled | the same three groups (AR 1.00) |
| Cosine with a row of zeros | no invalid numbers, a full tree |
| One far point, clouds 12 apart | at 30 and 100 no harm; **at 1,000 it uses up a cut** (k = 3: AR .57; k = 4: 1.00). Offering several k repairs it |
| Always k groups, each cut inside the one before | yes for k = 1 to 10 |

Time: .1 s for 1,000 points, .6 s for 3,000 (without the distances). **This shows the code does what the card says, not that it helps.**

**First look, 14:56 (`answers3.py`, 36 made-up tables, design seed):** neither version raised the best possible answer on any set. By section 5 that speaks for dropping it; decided with the plan step on fresh data.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
