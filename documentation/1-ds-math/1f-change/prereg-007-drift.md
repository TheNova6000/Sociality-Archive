# Pre-registration 007: can the drift test be trusted?

> **Guide.** *What:* A plan written before its test, with the result added. *Use it when* you check what was promised and what came out. *Watch out:* locked: this line was added on 2026-12-25, nothing below was changed.

Status: **LOCKED on 2026-12-20**, before the test was run.

We don't know which real stories changed, so we make cases where we know the answer, using real collected headlines.

## Cases, 300 of each
- **No change:** 12 random articles from one newspaper's news, in random order. The test should stay quiet.
- **Change:** 6 articles containing one topic word, then 6 containing another. Topic words: election, police, court, cricket, hospital, water. The test should notice.

Each test uses 500 shuffles. "Noticed" means p at most 0.05.

## Pass marks
1. False alarms at most 8%. About 5% is expected; 8% allows for chance in 300 tries.
2. Changes noticed at least 80%.

Also reported, without a pass mark: the same with 3 + 3 and 4 + 4 articles, to learn the smallest usable story.

## Prediction
Both pass at 12 articles. With 3 + 3 it can't work well, because there are only 20 ways to split 6 articles into two threes.

## Change log
2026-12-20, before any result was seen: the first run crashed because only 2 headlines contain "election" and 7 contain "cricket". They were replaced by "school" and "fire". The rule is now written into the code: a topic needs at least 20 headlines.

## Result
**Passed.** Run on 2026-12-20, 300 cases each.

| Articles | False alarms | Changes noticed |
|---|---|---|
| **6 + 6** | **1.3%** (mark: at most 8%) | **100%** (mark: at least 80%) |
| 4 + 4 | 0.3% | 96% |
| 3 + 3 | 0% | 0% |

Both predictions held. **Smallest usable story: 8 articles.** Smaller ones say "too few to tell".

**Limit:** our made-up changes were large (say, from school news to court news). A subtle change of tone would be harder to notice, and that wasn't tested.

**First real use:** of the two events with 8 or more articles, the Nipah one drifted (p = 0.046), with rising words "consecutive", "week" and "statement". That fits the daily "no new cases" reports becoming "none for a week". The p-value is only just under 0.05, and two events were checked, so it is weak evidence.
