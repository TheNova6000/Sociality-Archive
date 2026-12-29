# Pre-registration 006: does the support score behave sensibly?

> **Guide.** *What:* A plan written before its test, with the result added. *Use it when* you check what was promised and what came out. *Watch out:* locked: this line was added on 2026-12-25, nothing below was changed.

Status: **LOCKED on 2026-12-20**, before the score was run on real events.

We have no list of true and false events, so **we can't test whether the score finds the truth.** We test whether it behaves as it should, and whether our guessed weights decide the answer.

## Rules it must always obey (all must pass)
1. Another article from the same owner never changes support.
2. An article with the same wording never raises the low end.
3. A new independent owner always raises the high end, until the cap.
4. Low is never above high. Both stay between 0 and 0.95.
5. Article order doesn't matter.
6. Two owners recorded as the same count once.

Checked on 2,000 random made-up events.

## Do the guessed weights matter?
Change every weight at random by up to 0.15, 1,000 times. Each time, rank the real multi-article events by high support and compare with the original ranking (Spearman correlation).
**Pass:** median at least 0.90, and at least 95% of runs above 0.80.

## Prediction
All rules pass. The ranking is stable, because the number of owners matters more than the exact weights.

**Warning:** our current papers all have the same type and weight, so this check could pass too easily. If so, say it.

## Change log
(empty)

## Result
**Passed, but the second half was an easy test.** Run on 2026-12-20.

- **Rules 1 to 6:** all hold on 2,000 made-up events.
- **Ranking stability:** 117 real multi-article events. Median Spearman 0.998, and 100% of runs above 0.80.

**Why it was easy:** almost every article is from a newspaper, so they share one weight and the ranking just follows the number of owners. There are only 5 different high scores among 117 events. This says little about mixing FIRs, government records and blogs. Repeat it when such sources exist.

**Other limits**
- Four owners already reach the cap, so big events all look alike. The app should show the owner count beside the score.
- The score trusts the event grouping. If two stories were wrongly joined, their support is too high.
- Papers with different owners can still repeat one agency report. The low end catches this only when the wording is similar.
