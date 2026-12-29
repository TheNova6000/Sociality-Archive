# Handoff

> **Guide.** *What:* Every command. *Use it when* you run, collect, analyse, test. *Watch out:* one collector at a time; copy archive.db before a merge.

For a group member, or an AI, taking over. Last updated: 2026-12-25.

Read in this order: [Memory](Memory.md), [Rules](Rules.md), [PRD](PRD.md), [Architecture](Architecture.md), [How the pipeline works](How-the-pipeline-works.md), [Phases](Phases.md).

## Run it (PowerShell, from the project folder)
```
$py = "C:\Users\srikr\.venvs\term2\Scripts\python.exe"
& $py pipeline/collect/collect.py --every 30      # collect; Ctrl+C stops it
& $py pipeline/process/analyse.py                 # writes data/events.json
& $py pipeline/process/analyse.py data/new        # the same into data/new, to look at first (needs data/word-vectors.npz)
& $py pipeline/process/export_search.py           # writes data/search.tsv
& $py -m unittest discover -s pipeline/tests      # Python tests
& $py pipeline/validate/review_events.py early      # review page: data/review/events-early.html (open in a browser)
& $py pipeline/validate/review_events.py final      # final-test labels only, no method run
& $py pipeline/collect/survey_feeds.py              # asks 50 candidate feeds once: data/feed-survey.csv (--more: 66 more, feed-survey-2.csv)
& $py pipeline/collect/store.py merge data/oracle/archive.db oracle   # add what the Oracle server collected
bash deploy/oracle/pack.sh                           # bundle for the Oracle server; steps in deploy/oracle/README.md
& $py pipeline/collect/kaggle_collect.py push 11.5   # collector on Kaggle; then status, then merge
g++ -std=c++17 -O2 -static search/main.cpp -o search/bin/search.exe
"10`t`t`tktr not revanth" | search/bin/search.exe data/search.tsv

cd backend
npm start                                         # API on http://localhost:3000/api/events
cd ..
node pipeline/upload/import.js                    # copies the analysis to Atlas (writes)
node pipeline/upload/check.js                     # compares Atlas with the analysis, record by record; only reads
node --test pipeline/upload/test/*.test.js        # import and labels
node --test backend-tests/users.test.js           # accounts, in memory
node --test backend-tests/news.test.js            # news routes; needs the running backend; only reads
```
Never run two collectors on the same database, and only one collector (laptop, Kaggle or the Oracle server) at a time.

**Since 2026-12-24:** 62 sources, 83 RSS feeds (`pipeline/collect/sources.json`), and all news is grouped, not only Telangana ([survey-more-sources.md](1-ds-math/1a-collection/survey-more-sources.md), last section).

## Experiments
| # | Question | Result |
|---|---|---|
| [001](1-ds-math/1a-collection/prereg-001-discovery.md) | Which discovery method? | **RSS alone** passes (93.5% recall, 0 junk); provisional until junk check confirmed |
| [002](1-ds-math/1b-cleaning/prereg-002-cleaning.md) | Does cleaning work? | Passed |
| [003](1-ds-math/1c-events/prereg-003-events.md) | Can headlines be grouped? | Passed narrowly, but **doesn't hold at full size** |
| [004](1-ds-math/1d-bundling/prereg-004-wording.md) | Shared wording? | Failed |
| [005](1-ds-math/1d-bundling/prereg-005-wording-again.md) | Shared wording, again | Failed narrowly |
| [006](1-ds-math/1e-scoring/prereg-006-support.md) | Is the score sensible? | Passed, easy test |
| [007](1-ds-math/1f-change/prereg-007-drift.md) | Is the change test trustworthy? | Passed |
| [008](3-cpp/prereg-008-search.md) | Is search right and fast? | Passed |
| [009](1-ds-math/1d-bundling/prereg-009-copies-from-text.md) | Can article text reveal copies? | Failed on precision; far better than headlines |
| [010](1-ds-math/1c-events/prereg-010-events-again.md) | Events again, with text and fading time | **Failed** (recall 0.354, F1 0.507 below old 0.518) |
| [012](1-ds-math/1c-events/prereg-012-whole-window.md) | Events from the whole window at once | **Failed on recall** (P 0.881, R 0.468, F1 0.612; 74 of 158 pairs, 79 needed) |
| [011](2-backend/prereg-011-api.md) | Is the API right, safe and fast? | Passed |

## Research threads
- [Abstractions](../Abstractions/README.md) (its own top-level folder, started 2026-12-21): the general maths behind the ladder: nested partitions = tree = ultrametric, aggregation as matrix products, where news stops being a tree. Drafts A01–A05, none locked.
- **News grouping, 2026-12-24:** a fixed recipe beat the live app on new articles (F1 .616 against .417, EX27); not switched on. See the last section of [Memory](Memory.md).

## Next job
See "Next" in [Memory](Memory.md).

## Don't
- Change a pass mark after seeing a result.
- Reuse test labels that have already been scored for another "test".
- Call support "truth", or similar wording "copying".

| 2026-12-21 | Website plan 014: pages, accounts, calendar | Built; marks 1-5 pass, 6 partly (not seen in a browser yet) | `documentation/4-website/plan-014-pages-and-accounts.md` |
| 2026-12-23 | Topics and areas on the website | Built, rules only, **not tested**; 16/16 backend tests pass | `documentation/4-website/topics-and-areas.md` |
| 2026-12-23 | Survey of 50 more feeds | 30 work, 12 refused (maybe the VPN), 5 broken, 2 wrong address | `documentation/1-ds-math/1a-collection/survey-more-sources.md` |
