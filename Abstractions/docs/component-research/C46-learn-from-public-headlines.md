# C46. Learning "same event or not" from public labelled headlines

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 18:31. Component: how two news articles are compared. Errors E76, E78. Report: `reports/Raising the news grouping score.md` (five sources, four of them in passages, one page).

**Why:** the 555 hold about 230 true pairs; a rule or a choice among recipes learned on half of them is mostly luck (look81). HLGD has 3,522 true pairs of headlines with the same definition of an event, made by five people per story (agreement .81), licence Apache-2.0.
**How it must be used:** learn the **order** of pairs there, set the **cut** on ours: its share of same-event pairs is 1 in 6, ours about 1 in 670, and a trained layer shifts the scale of similarities (Couto 2026).
**Against it:** American and world news in ten long stories; ours are hundreds of small ones from one state.

## look82: a pair rule from public headlines (plan 2026-12-24 19:21, before any run)
**What we learned and what it changes**
| We learned | From | Change |
|---|---|---|
| Too few labels to choose among settings | E78 | one setting only, the cut, for every method alike; three labelled sets, each judged by the other two |
| One event in other words stays apart; near things are joined | EX27: E80, E81 | the rule sees letters, words, shared and different numbers, days, learned from 3,522 true and many hard false pairs |
| A learned layer shifts the scale | Couto 2026 | the cut is set on our sets, never taken from HLGD |
| Halves of one set are not a test | outside review | events drawn again within each set, 98.3% intervals because three questions are asked |
| Letters of headline and excerpt are strong alone | EX27 | they are the opponent (BASE), and a clue of OWN and BOTH |

*Data:* HLGD release 0.1 (Apache-2.0, checked in the project's licence file), downloaded by Kaggle. Ours: 555 by the written rule (211 true pairs), 379 (158), first fresh 563 (276), as numbers. Pairs under .08 in letters and words count as strangers for the rules (loses 11 of 645 true pairs).
*Methods:* BASE (recipe of EX27, cut chosen like the others), FIXED (cut .24, described only), PUBLIC (rule from HLGD alone), OWN (rule from our two other sets), BOTH (OWN with PUBLIC's opinion). Logistic regression, eight simple clues; no neural network.
*Predictions:* **U1** PUBLIC minus BASE between -.08 and +.03: headlines alone, without excerpts, will hardly beat the recipe. **U2** OWN minus BASE between -.01 and +.06. **U3** BOTH minus OWN between -.01 and +.03. On HLGD's own test the rule reaches an F1 of .60 to .72 (time alone .585, a large trained model .828).
*Bar (`recount82.py`):* the 98.3% interval above 0 **and** better on two of the three sets, for each question. What passes is a candidate for the next clean test on new days, not a result.
*Pre-mortem:* HLGD's false pairs come from one long story, ours mostly from other topics: the rule may learn to look at small differences and lose the easy cases; days are whole days there and hours here; the 379 and 555 have been used often; the label rule was applied by the same hand.

**Result (2026-12-24 19:23, valid; `results/look82/`): U1, U2 and U3 all miss their bar. The recipe of EX27 stays.**
| Three sets together, 645 true pairs | Precision | Recall | F1 | 555 / 379 / fresh |
|---|---|---|---|---|
| BASE (cut chosen on the other two sets) | .661 | .625 | .642 | .683 / .627 / .616 |
| PUBLIC | .582 | .578 | .580 | .561 / .565 / .609 |
| OWN | .653 | .653 | .653 | .675 / .660 / .629 |
| BOTH | .661 | .657 | .659 | .675 / .667 / .642 |

PUBLIC minus BASE -.062 (-.133 to +.007); OWN minus BASE +.010 (-.041 to +.057); BOTH minus OWN +.007 (-.005 to +.024); BOTH minus BASE +.017 (-.038 to +.065). All predictions held. On HLGD's own test the rule has F1 .671.
*Review.* **The recipe is steady:** the other two sets choose the cut .24 every time, and .24 is also the best cut on each set. (Corrected 2026-12-24 20:19: not on the fresh set. Recounted with the numbers of look85, .20 gives .626 there and .24 gives .616; on old and mid .24 is best. The two files drop weak pairs at different limits.) There is nothing left to gain by tuning it. **Trained rules on the same word clues end at the same place** (.65 to .66), also with their best cut (.657 to .678). So words, in whatever mix, reach about .65 on headline and excerpt. PUBLIC orders the fresh pairs better than BASE (average precision .631 against .565), but not the others: a hint, not a result.
*What it means:* the next gain must come from a clue that sees meaning, or from more text; not from another rule on words.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| look82 | a pair rule from HLGD, from our own labels, from both, against the recipe of EX27, on three sets | .580, .653, .659 against .642; no interval above 0 | public headlines do not help enough; word clues are used up at about .65 |
