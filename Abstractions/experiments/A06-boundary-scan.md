# A06. Can we find the levels without being told how many there are?

Status: **draft, not locked, not run.** Index: [experiments](README.md). Background: [survey-2](../docs/survey-2-boundaries.md) §3, §9.

- **Question.** Does a threshold scan recover planted levels, and report none when none were planted?
- **Scan.** Build one average-link tree. At many heights, cut it and compare the grouping with (a) the grouping at nearby heights and (b) groupings from random 80% samples of the articles, using variation of information. A **candidate level** is a wide range of heights where both stay low, and lower than in the null. Ignore the trivial ends (every article alone, or one big group).
- **Null.** Shuffle words between articles, keeping article lengths and word counts, and rebuild the tree.
- **Part 1, synthetic (first).** 100 datasets with 0, 1, 2 or 3 planted levels and varying noise.
- **Draft pass mark, part 1.** At moderate noise, the right number of levels in at least 90% of runs, and a false level in at most 5% of zero-level runs. If this fails, don't run part 2.
- **Part 2, our 555.** Report the candidate levels, then compare with the event labels (pairwise F1) and with 012's hand-chosen 0.30. Descriptive, because this data has been seen.
- **Known weakness.** The 555 articles form 427 events, so most events have one article, and only 3 copy pairs are present. Expect low power.
- **Cost.** Minutes.
