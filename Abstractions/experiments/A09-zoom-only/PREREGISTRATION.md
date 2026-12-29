# A09: Can we find the real levels of nested data, and say "none" when there are none?

Drafted 2026-12-21. Locked 2026-12-21 (time and fingerprints in `LOCK.json`). Not edited after that.

## Question
1. Can a Ward tree plus a rule for "this level is real" find exactly the true levels, and stay silent on data without levels?
2. Is one fixed cutoff enough, or do we need the cutoff **and** the luck check?

## Where it comes from
Surveys 4 (§9) and 5 (§6, §7). Gap statistic: Tibshirani, Walther & Hastie 2001 [known].

## What was already seen
The code existed before this plan. Four development rounds, all on made-up data, are in the [README](README.md). Then a Kaggle trial (seed 4000, quarter size) used an earlier version of this test program, without the combined rule and with three other new shapes. The idea of requiring both rules came from looking at that trial, so its figures there are optimistic.

## Method
- **Tree:** Ward linkage. **Strength of k boxes:** log(merge height from k to k−1 boxes) − log(merge height from k+1 to k), for k from 2 to 30.
- **Luck check:** keep k if its strength beats the 95th percentile of the best strength in 99 Gaussian data sets with the same covariance, **and** the same for 99 flat boxes along the main directions.
- **Fixed cutoff:** keep k if its strength is above 0.85. No luck runs.
- **Both:** keep k only if it passes the luck check and the cutoff. The luck check asks "is this more than chance?", the cutoff asks "is this big enough to matter?"
- **Gap statistic** on the same Ward tree, in two forms: its usual single answer, and every local peak.
- **Right:** exactly the true numbers of boxes, each grouping agreeing with the truth (adjusted Rand index at least 0.9). On empty data: nothing reported.

## Data
Test seed 9000, full size, never run. All methods see the same data sets.

| Part | With levels | Without levels |
|---|---|---|
| **Familiar**: settings used in development (240 items; 2 and 10 features; gaps 5 and 6; ratio 4) | 480 | 1,320 (11 shapes) |
| **New**: 120 and 1,000 items; 5 and 30 features; empty shapes never scored (banana, Laplace, solid ball) | 240 | 480 |

Sizes and feature counts in the new part were seen in the trial; its three empty shapes were not. Only their construction was checked.

Hard settings (gap 3 and 4, ratio 2.5, unequal sizes) are reported without a mark.

## Predictions
- **P1.** Both rules together, familiar: 91 to 97% right with levels; false levels on 0.3 to 2.5% of empty data.
- **P2.** Fixed cutoff alone, familiar: 94 to 98% right; false levels on 3 to 7%.
- **P3.** Luck check alone, familiar: 91 to 97% right; false levels on 3 to 8%.
- **P4.** New data: both rules together give false levels on at most 2%; the luck check alone gives more than the cutoff alone.
- **P5.** Gap statistic, either form: under 50% right with levels, because it was built to give one level.
- **P6.** For both rules together, three levels are at least 5 points harder than two on the familiar part.

An earlier draft predicted that the luck check would travel to new data better than the cutoff. The Kaggle trial showed the opposite, before any lock. That is why the predictions changed.

## Pass marks
**Agreed by the owner on 2026-12-21.** They apply to **both rules together**, on the familiar part: at least 90% right with levels, and false levels on at most 5% of empty data. Using both rules earns its place over the cutoff alone only if it is right more often on familiar empty data, with a 95% interval for the paired difference that excludes zero, and still passes the 90% mark.

## What each outcome means
- Both together passes and beats the cutoff: keep both.
- It passes but does not beat the cutoff: use the cutoff alone, the simpler rule.
- It fails: the strength measure is the weak part. Back to research.

## Critic: how could this pass and still be wrong?
- Round, equal-sized boxes suit Ward. A pass says nothing about long or curved boxes.
- An average of 5% false levels can hide one bad shape. Every shape is reported, and any above 10% is named in the result.
- Made-up data is not real data. A pass only earns the right to try real data.

## Cost
On Kaggle, one private notebook, all processors. 2,760 data sets, about 35 minutes [estimated from the trial: 588 in 433 seconds].
