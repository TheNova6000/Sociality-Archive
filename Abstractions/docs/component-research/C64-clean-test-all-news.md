# C64. The clean test on all kinds of news

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25 02:08. The owner: *"dude not just telangana take others too"*, *"take a more articles then before"*, aim 80 to 90%.

## The test set (fixed before any method saw it)
| | |
|---|---|
| Articles | **every** English article published 2026-12-24 14:00 to 19:00 UTC, all papers, all subjects: **1,324** (`results/news-clean3/pool.json`) |
| Events | 1,089; 126 with two or more articles; **683 true pairs** (all three old sets: 645) |
| Largest | a cricket match, 24 articles, 276 pairs (40% of all); then the Christmas truce, 10 |
| Labels | AI, unchecked, made from all headlines and about 60 excerpts; `code/news_local/clean3_labels.py`, fingerprint 5621acf41deb74cc; doubtful cases listed there |
| Check | 66 articles were labelled earlier in part 1 of C60: no pair decided differently (the same reader) |
| Full text | being saved by the page reader for papers that allow it |

**Because one match holds 40% of the pairs, two numbers are fixed now as equal:** F1 on all pairs, and F1 without the largest event. A claim needs both.
**Limits:** five hours of one evening, so no events over days; same reader as before; the labeller has seen the faults of earlier systems.

## What we learned and what it changes
The plan, bar and result are in [EX30](../experiment-log-ex.md). Research and audit led to look102 (failed) and look103 (equal weights), see [C65](C65-judge-groups.md), [C66](C66-adjust-the-space.md).

## A second blind reader (2026-12-25 08:08; `code/news_local/two_readers3.py`, `results/second-reader/agreement.txt`)
A helper labelled the same 1,324 articles without seeing the first labels: 776 true pairs (first reader 683), 676 in common. **Agreement .927 (F1 over pairs), .906 without the match.** Both are AI readers under one written rule.
| Against | first reader | second reader | without the match: first | second |
|---|---|---|---|---|
| EQUAL + sentence model | .750 | .747 | .742 | .757 |
| EQUAL | .704 | .703 | .674 | .689 |
| RECIPE | .567 | .577 | .639 | .662 |
| LIVE | .515 | .487 | .623 | .588 |

- The scores and their order do not depend on the reader.
- Nearly all differences are one kind: the second reader joins **comments, portraits and side steps** to the event (a player's portrait, an analysis of the truce, a spokesperson's denial).
- **A score of .90 would mean: as good as two careful readers agree with each other.** .93 is about the most any system can show here.

**For the next set (outside review):** the rule contradicts itself: a portrait written because of an event belongs to it, but "every feature is its own event". That is the largest difference between the readers (24 pairs). One text before the next set is labelled.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| EX30, 2026-12-25 03:27 | equal weights against recipe and live app, once | **not passed:** .704, .567, .515; without the match .674, .639, .623 | the set is used; next clean sets need two or more days and no single event over 10% of the pairs |
