# Pre-registration 008: is the search engine right, and fast enough?

> **Guide.** *What:* A plan written before its test, with the result added. *Use it when* you check what was promised and what came out. *Watch out:* locked: this line was added on 2026-12-25, nothing below was changed.

Status: **LOCKED on 2026-12-20**, before the engine was compiled.

## Is it right?
A separate brute-force version in Python reads every article, with no index, stack, heap or tree. Compare both on all cleaned articles with 2,000 random queries: words joined by AND, OR, NOT and brackets, half with a date range.

**Pass:** the number of matches and the top 10 (same articles, same order, scores equal to 0.000001) agree for **all** 2,000.

## Is it fast enough?
1. Original `find` AND against two pointers, on two lists of about 20,000 ids. **Pass:** same answer, at least 10 times faster.
2. Real articles copied up to 100,000. **Pass:** 95% of queries under 50 ms.
3. Also reported: heap against full sort, and AVL range against checking every date.

Best of 5 repeats for parts 1 and 3. The news collector may be running in the background.

## Not tested
Whether people find the ranking useful. That needs people.

## Predictions
Both pass. The heap's gain over sorting is small in real time, because scoring costs more than sorting.

## Change log
(empty)

## Result
**Passed.** Run on 2026-12-20 over 4,008 cleaned articles.

**Right:** 0 different answers in 2,000 queries. 685 of those had no matches, so 1,315 also tested ranking.

| Speed | Simple way | Ours |
|---|---|---|
| AND on two lists of about 20,000 | 75.8 ms (original) | 0.25 ms, **304 times faster** (mark: 10) |
| Best 10 of 100,000 | 10.2 ms (full sort) | 0.18 ms (heap) |
| One hour of dates from 100,000 | 0.79 ms (check all) | 0.07 ms (AVL tree) |
| Search 100,000 articles | | 95% under **0.62 ms** (mark: 50), slowest 1.3 ms |

Every comparison gave the same answer both ways.

**The heap prediction** wasn't properly tested: we timed the heap alone, where it was far faster, but not its share of a whole search.

**Limits:** the 100,000 articles are 4,008 real ones repeated. The speed queries had no date filter, and many used rare words, which are quick.
