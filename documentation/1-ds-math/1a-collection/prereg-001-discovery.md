# Pre-registration 001: which discovery methods should we use?

> **Guide.** *What:* A plan written before its test, with the result added. *Use it when* you check what was promised and what came out. *Watch out:* locked: this line was added on 2026-12-25, nothing below was changed.

Status: **LOCKED on 2026-12-20**, after Sri Krishna said to go ahead and before the experiment's data was collected. After this, changes go in the log at the bottom with a reason, and nothing above is rewritten.

**What I had already seen:** short trial rounds on 2026-12-20, used to build and test the collector. They showed that RSS and sitemaps overlap heavily, and that Siasat's sitemap lists Telangana articles its RSS misses. The predictions below were written before those trials and haven't been changed. The trial data was deleted and isn't part of the result.

Based on [survey.md](survey.md).

## Question
For the same news sources over the same period, which method finds the most real articles, soonest, with the fewest requests?

## Methods compared
- **A:** RSS/Atom
- **B:** news sitemap
- **C:** section-page scan
- **D:** GDELT

## Predictions (written before testing)
1. A and B together find at least 90% of all articles found by any method.
2. C finds some articles that A and B miss, but returns the most junk.
3. D finds less than 60%, because regional coverage may be thin.

## Setup
- **Sources (8):** The Hindu, Telangana Today, Siasat Daily, New Indian Express, Times of India, The Hans India, Telangana State Portal, PIB. Exact pages are in `pipeline/collect/sources.json`.
- **Only articles about Telangana count,** using one place-name filter on link and title for every method. Telangana Today and the State Portal count in full.
- **Only articles published after the first round count,** so a feed with a long memory gets no head start. Articles with no date are reported separately.
- **Methods a source doesn't offer:** Times of India and The Hans India refuse section pages (403), so C isn't run there. I found no sitemap of recent articles for The Hans India, the State Portal or PIB. All of these count as zero.
- **PIB currently redirects us to Hindi,** which the English filter can't match, so it will probably add nothing.
- **GDELT** gets one combined question per round, at most 250 results covering 3 hours, because it limits requests.
- 48 hours, starting at the first round. Every method checks every 30 minutes, under the same politeness rules.
- URLs are cleaned first, so one article counts once.

## Measures
| Measure | Meaning |
|---|---|
| Recall | Articles this method found ÷ articles found by any method |
| Delay | Time found minus time published (median) |
| Cost | Requests sent per new article |
| Junk | Share of 100 random results per method that aren't news articles, checked by hand |
| Refusals | Number of 403 and 429 replies |

## Decision rule
Choose the **smallest combination** with at least 90% recall and at most 10% junk. If two tie, take the one with fewer requests. If none passes, research why before changing anything, then write a new pre-registration.

## Known weaknesses
- "Found by any method" isn't every article that exists, so true recall is lower.
- 48 hours may not be typical. Gaps when the laptop sleeps affect all methods, and are reported.
- Times of India's sitemap shows at most 1,000 articles, and we read only the first file for today.
- A source may lack a feed or sitemap. That counts as zero for the method and is reported separately.

## Change log
- 2026-12-20: the laptop slept from 20:06 to 21:27 and 21:54 to 22:33 (Windows event log), so rounds are missing. Delays will look longer for every method. Nothing in the plan was changed.
- 2026-12-22: the collector was found stopped (cause unknown). No rounds ran from 2026-12-21 10:07 to 2026-12-22 01:39 IST, about 15.5 of the 48 hours. Restarted at 01:39. Delays for that period are not meaningful, and articles that left a feed in the gap may be missing. Nothing in the plan was changed.
- 2026-12-22: the restarted collector was stopped by Claude Code (low memory) after its 03:09 round; one round ran at about 03:50. From about 04:00 IST the collector **runs on Kaggle** (`pipeline/collect/kaggle_collect.py`), in 11.5-hour runs, merged into `data/archive.db` afterwards; its requests are marked "[kaggle]". This changes the place requests come from (a Google data centre, not the laptop), which may change which sites refuse us. Refusals are reported separately for the Kaggle period. Nothing in the plan was changed.
- 2026-12-22: Kaggle run 1 ran rounds from 04:45 to 15:45 IST (every 30 min) and stopped on schedule; merged 1,369 new articles (6,984 → 8,353). Refusals on Kaggle: The Hans India 403 (as on the laptop), GDELT stayed paused; no other refusals. Run 2 was never started (the session's reminder did not fire), so **no rounds ran from 15:45 to 19:21 IST**, covering the last 3.5 h of the 48 hours and the end of the event-test window (17:30). One catch-up round ran from the laptop at 19:21 (483 new articles, mostly from sitemaps; GDELT 429). Articles from that gap have a late first-seen time, so their delays are not meaningful. Nothing in the plan was changed.
- 2026-12-23 (after the 48 hours): no rounds from 19:21 to 21:43 IST on 22 Dec. Kaggle run 2 ran rounds from 21:43 IST 22 Dec to 08:43 IST 23 Dec and stopped on schedule; merged 1,698 new articles (8,836 → 10,534). No 403/429 answers and no errors in its log; The Hans India and GDELT stayed paused from earlier refusals. Outside the experiment window, so it does not affect 001.

## Result
**Provisional (2026-12-23):** the junk check was screened by the AI; it becomes final when Sri Krishna confirms the flagged pages. Script: `pipeline/validate/test_discovery_methods.py --junk` (unchanged since 2026-12-20), output saved in `data/review/test-001-output.txt`, sample in `data/junk-check.csv`.

Window 2026-12-20 13:43 to 2026-12-22 13:43 UTC. 5 gaps over 45 minutes (about 15.5 h at most without rounds). The window ended inside a gap (last round 10:15 UTC), so the script printed "NOT FINISHED"; the 48 hours did pass. 478 dated Telangana articles published in the window, 1 without a date.

| Methods | Found | Recall | Median delay | Requests | Per article | Refused (403/429) |
|---|---|---|---|---|---|---|
| A RSS | 447 | 93.5% | 220 min | 305 | 0.7 | 6 |
| B sitemap | 413 | 86.4% | 105 min | 210 | 0.5 | 0 |
| C section | 215 | 45.0% | 40 min | 210 | 1.0 | 0 |
| D GDELT | 0 | 0.0% | - | 7 | - | 6 |
| A+B | 478 | 100.0% | 221 min | 515 | 1.1 | 6 |
| A+C | 450 | 94.1% | 220 min | 515 | 1.1 | 6 |
| A+B+C | 478 | 100.0% | 221 min | 725 | 1.5 | 6 |

**Junk** (100 random finds per method; GDELT found none): RSS 0 (6 Hindi PIB press releases counted as articles); sitemap 2-3 (two Times of India horoscopes, one The Hindu page titled "c"); section 4 (videos: three The Hindu shorts, one Telangana Today trailer). All at most 10%.

**Decision rule:** the smallest combination with at least 90% recall and at most 10% junk is **A, RSS alone (93.5%)**.

**Predictions:** 1. A and B find at least 90%: **right** (100%). 2. C finds some that A and B miss: **wrong** (none); C has the most junk: **right** (4 vs 0 and 2-3). 3. D under 60%: **right**, but only because GDELT refused us (429), so it says nothing about regional coverage.

**What it means:** RSS alone passes the rule but is the slowest (median 220 min) and misses 31 articles that only sitemaps found. Keeping sitemaps too would be a change of plan; if made, it goes in the change log with this reason. Measured on Telangana articles from 8 sources only; the move to all news and more sources (see `survey-more-sources.md`) is a new question.

