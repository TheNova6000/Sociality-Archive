# C66. Adjusting the space, checked on other branches

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25 in the loop. This is step 4 and 5 of [the owner's vision](../OWNERS-VISION.md), never done on news: *"using a gradent decent over each abstraction from lower to higher and **adjust and cross validate**"*, *"which also hold up for other branches of the data"*. Sources: [survey 4, search by descent](../../Abstractor/docs/surveys/survey-4-search-by-descent.md), [survey above-80](../../Abstractor/docs/surveys/above-80.md) (learned mixes in Miranda 2018, Saravanakumar 2021; few learned numbers travel better), cards C49, C61, C65.

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| Every rule learned on pairs or on joins loses to a plain mean on sets it has not seen | look80, look102 | learn only a handful of numbers: the weight of each likeness |
| The rules were taught the wrong thing (is this pair right?) and judged by another (F1 of the groups) | look101, look102 | adjust the weights **directly for the F1 of the groups** |
| Whole words were never in the mean, though they order pairs as well as letters | look102, why.txt | words join the mean |
| 1,425 new pairs did not help the learned rules | look102 | they are used as another **branch**: adjust on three sets, check on the fourth |
| One cut .22 to .24 fits all four sets | look102, why.txt | the cut is one of the adjusted numbers |
| Large events are torn apart by the group judge (recall .29) | look102 | average link stays |

## look103 (plan, before the run)
*The space:* likeness = weighted mean of letters, words, first sentences, text, names, body map, GloVe (a likeness that is missing for a pair is left out of its mean), times fading.
*Downhill:* start with equal weights for letters, words, first sentences, text and none for the others. Change one number at a time (weights 0, .5, 1, 1.5, 2, 3; width of the fading 24, 48, 96 hours), keep what raises the goal, until nothing does. *Goal:* mean over the learning sets of the F1, averaged over three neighbouring cuts, so that a lucky peak does not count.
*Cross-check:* each of the four sets is left out once.
| Arm | What |
|---|---|
| RECIPE | letters, 48 hours, cut .24, nothing chosen here |
| LEAD | as in look100, cut from the other sets |
| **EQUAL** | letters, words, first sentences, text with equal weight; cut from the other sets |
| **ADJUSTED** | the seven weights, the width and the cut from the other sets |
*Deciding:* ADJUSTED is the candidate if it beats EQUAL on 3 of 4 sets, else EQUAL. The candidate goes to the clean test C64 if it beats RECIPE on 3 of 4 sets and in 90% of draws.
*Predictions:* EQUAL .705 to .72; ADJUSTED within +-.015 of EQUAL, not better on 3 of 4 (60%); goes on 65%. On the clean set .69 to .73; .80 under 5%.
*Pre-mortem:* EQUAL was seen on these four sets with a cut chosen by eye (.719), so this run flatters it a little; only the clean test counts.

## Result of look103 (2026-12-25 02:49, valid; `results/look103/recount.txt`)
**CANDIDATE: EQUAL. GOES ON to the clean test:** .708 against the recipe .668, +.040 (90%: +.007 to +.074), better on 4 of 4 sets, above in 97% of draws.
| | all | without the largest events | old | mid | fresh | learning set 1 |
|---|---|---|---|---|---|---|
| **EQUAL** | **.708** | .678 | .751 | .747 | .654 | .707 |
| LEAD | .690 | .656 | .757 | .728 | .648 | .682 |
| ADJUSTED | .679 | .649 | .731 | .686 | .665 | .673 |
| RECIPE | .668 | .636 | .696 | .620 | .610 | .678 |

**Adjusting does not hold on another branch.** Better than EQUAL on 1 of 4.
| Set left out | weights found (letters, words, first sentences, text, names, map, GloVe; hours) | on the learning sets | on the set left out |
|---|---|---|---|
| old | 1, 1, 1, 1, 0, .5, 0; 48 | .708 | .731 |
| mid | 1.5, 3, 1, 1, 0, .5, .5; 48 | .710 | .686 |
| fresh | 1, 0, 1, 2, 0, .5, 0; 96 | .741 | .665 |
| learning set 1 | 0, 1, 1, 3, 0, .5, 0; 48 | .744 | .673 |

1. The weights differ from branch to branch: **the space has no steep downhill, it is a flat plain.** Going down it finds the bumps of the branches it stands on.
2. Three things come back every time: first sentences 1, a little body map, names never.
3. The owner's cross-check did its work: without it ADJUSTED would have looked like .74.

*Predictions:* EQUAL .705 to .72: right. ADJUSTED not better on 3 of 4: right (1 of 4; its loss was larger than .015). Goes on: right.
**Clean test:** [EX30](../experiment-log-ex.md), card [C64](C64-clean-test-all-news.md).

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look103 | adjust weights on three branches, check on the fourth | adjusted .679, equal weights **.708**, recipe .668 | **equal weights: letters, words, first sentences, text** |
| EX30 | equal weights on clean news of all subjects | highest (.704) but **not shown** better than recipe or live app | candidate stays, unproven |
