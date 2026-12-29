# Pre-registration 011: is the API right, safe and fast?

> **Guide.** *What:* A plan written before its test, with the result added. *Use it when* you check what was promised and what came out. *Watch out:* locked: this line was added on 2026-12-25, nothing below was changed.

Status: **LOCKED on 2026-12-20**, before the API was written. Design: [survey.md](survey.md).

## Requests
| Request | Returns |
|---|---|
| `GET /api/events?from=&to=&page=` | 20 events a page, newest first |
| `GET /api/events/:id` | One event with its articles |
| `GET /api/search?q=&from=&to=` | Best 20 articles, each with its event |
| `GET /api/stats` | Counts, and what was set aside and why |

An event's id is the first 12 characters of the SHA-256 of its first article's link, because links are awkward inside an address.

## Pass marks
1. **Right:** every event read through the API equals `data/events.json`. For 200 searches, the API's links match the C++ program's answers, in order.
2. **Safe:** every bad input gets a 4xx reply with a plain message: repeated values, objects, bad dates, page 0, unknown id, broken brackets, a query of 1,000 letters, tabs and new lines. The server is still running afterwards, and no reply contains a file path or the database address.
3. **Fast:** on the laptop, 95% of searches answer within 300 ms, with the database on Atlas.
4. **Repeatable:** importing the same file twice leaves the same number of events and articles.

## Order
Marks 1 and 2 are first run with an in-memory stand-in for the database. **That isn't the result.** The result is the run against Atlas, once `.env` has the password.

## Prediction
Marks 1, 2 and 4 pass. Mark 3 is uncertain, because Atlas is far away and the free plan is shared.

## Change log
(empty)

## Result
**Passed, all four marks.** Run against Atlas on 2026-12-20 at 23:10.

| Mark | Result |
|---|---|
| Right | All 1,079 events identical. 200 of 200 searches match the C++ program |
| Safe | All 20 bad requests got a plain 4xx reply, and the server kept running |
| Fast | Median 62 ms, 95% under **147 ms** (mark: 300), slowest 608 ms |
| Repeatable | 1,079 events and 4,008 articles after both imports |

**Limits:** the "safe" mark was tested with the in-memory database, since bad requests are refused before the database is asked. Speed was measured one search at a time, from one laptop, with the page reader running. Many visitors at once wasn't tested.

Repeat it with `npm run check` and `npm test` in `backend/`.
