# Sociality Archive: instructions for an AI session

**What it is:** a news archive arranged by event. Ladder: event → bundle (one message) → detail → article. College project of a second-year student; every part must be explainable in a viva.

## Read first, in this order
0. `documentation/Phase-2-closed.md`: newest state, 2026-12-27; before it `documentation/Phase-1-closed.md` (2026-12-25) and the plan with Bay's lab
1. `documentation/To-do.md`: what is open
2. `documentation/How-the-pipeline-works.md`: the method, numbers, limits
3. the last 10 lines of `documentation/Memory.md`: newest state
4. for research: `Abstractions/CLAUDE.md`, `Abstractions/LAB-RULES.md`, `Abstractions/handoff.md` section 0

Every document has a **Guide** line under its title: what it is, when to use it, what to watch. After adding a document: `python documentation/add_guides.py`.

## Never without the owner's yes
- writing to MongoDB Atlas (`node pipeline/upload/import.js`), git push, publishing, spending, installing, downloading a new data set
- deleting anything: move it to `data/old/`
- changing the server, or starting a second collector
- a language model inside the system, small or large

## Never
- print or copy anything from `.env`, the server's address or key, or the owner's email
- republish article text; disguise the collector; ignore `robots.txt`
- move a pass mark after seeing a result, or call a failed test passed
- say "a person checked" when an AI did
- change locked plans (`prereg-…`, `Abstractions/experiments/*/PREREGISTRATION.md`)

## Where the code is
| Change | File | Then run |
|---|---|---|
| which articles are one event | `pipeline/process/events.py` | Python tests |
| bundles and details in a story | `pipeline/process/pieces.py` | Python tests; `test_bundle_cases.py` holds 18 typical situations |
| why a story holds together (explains, changes no group) | `pipeline/process/why.py` | Python tests |
| topic, area, state; the import to Atlas | `pipeline/upload` | `node --test pipeline/upload/test/*.test.js` |
| API: **only what the course taught** (owner, 2026-12-29) | `backend/src` (routes, middlewares, controllers, models) | `node --test backend-tests/users.test.js`; start the backend, then `news.test.js` |
| pages | `website/src`; timeline in `components/Timeline.jsx` | look at it on a phone width too |
| the library (`ladder.py`: data in the order of time) | `Abstractor/abstractor` | `python -m unittest discover -s Abstractor/tests` |

Python: `C:\Users\srikr\.venvs\term2\Scripts\python.exe`. Large experiments run on Kaggle, not on this laptop (weak battery).

## The owner's definitions
- **Bundle:** one message with everything that repeats it, adds to it or reacts to it. All 30 reports of the US-China truce extension are one bundle.
- **Vision:** one straight timeline of a matter over weeks. The limit of 73 hours between articles is not wanted; plan in card C89.

## How to talk to the owner
Short, plain words, an example, tables. Say what failed. Give a sentence for the viva where it helps. They do not judge news themselves.

## At the end of a session
Update `Memory.md` (one dated line), `To-do.md`, and the document of the part you changed. Run the tests. In `Abstractions`: `code/lab.py check`.
