# Phase 2 is closed: what came new, what we learned, how to go on

> **Guide.** *What:* End of the second phase, one long day: state, results, next steps. *Use it when* you return after a break; read [Phase-1-closed.md](Phase-1-closed.md) for what came before. *Watch out:* a record of 2026-12-27; write a new document for the next phase.

27 December 2026, 19:11. The owner: *"lets wrap up everything on abstractor, and then on sociality"*. **Nothing runs, nothing is half done.** Only the collector on the server goes on collecting.

**Every new part explained in detail:** [What-is-new-explained.md](What-is-new-explained.md); the ladder: [THE-LADDER.md](../Abstractor/THE-LADDER.md).

## 1. What came new
| Part | New |
|---|---|
| **Abstractor 1.1** | `abstract(table, kind="series")`: finds groups in data in the order of time, without labels and without settings, by one equation |
| **Sociality** | "What ties it together" on every story of 3 articles or more (2,081 stories), on the laptop and in the online database |
| **Data** | 32,152 articles in 20,708 stories; the online database equals the laptop |
| **Tests** | 13 library, 96 pipeline, 18 API: all pass |

**The equation:** decomposability = (differentiation - integration) / boundary cost; above 1 = divide. All of it: `Abstractions/docs/LADDER-EQUATIONS.md`.

## 2. What was shown, and what was not
| Test | Result |
|---|---|
| Ladder on made-up series (EX44, EX46, EX48) | **passed:** groups invented in 0 of 200 series that have none; before, in 128 |
| Ladder on 16 real people (EX45) | 3 of 4 marks, **not passed;** .62 against .40 before |
| Ladder instead of Sociality's grouping (EX47) | **not passed:** .333 against .447. Sociality keeps its own way |
| Pull stray articles back (EX51) | **not passed,** 2 of 5: 20 right joins, 24 wrong |
| Opening sentences, as the app uses them (EX52) | **not passed,** 3 of 5 |

## 3. The open problem: torn stories
The owner saw it: one matter is cut into many stories (Sheikh Hasina: 76), and **small ones are torn too.** Two causes, two repairs:
| Cause | What we know | Next step |
|---|---|---|
| **Too little text.** Half of the new articles have only a headline; opening sentences are missing since 23 December | the opening used in **all three** comparisons gave +.14 on two sets. Found on the test news itself, **not confirmed** | confirm on stories not looked at (idea I166); if it holds, change `analyse.py`, then read 4,881 pages, with the owner's yes |
| **Time.** After 48 hours likeness has faded | pairs three and more days apart are never found | stories over weeks: card C89; the owner's idea of **views** (O18) lies over it |

## 4. How to come back
Give an AI in this folder:
```
We return to the project after a break. Read CLAUDE.md, documentation/Phase-2-closed.md, documentation/To-do.md and the last 10 lines of documentation/Memory.md.
Check: does the collector run (python deploy/oracle/check.py), how many days of news are there, do all tests pass?
Then tell me in 10 lines where we stand and propose the first step of section 3. Change nothing before my yes.
```
Research: `Abstractions/handoff.md`, section 0.0. All ideas, the owner's and ours: `Abstractions/docs/IDEA-BOOK.md`.
Written and not sent: EX50, the ladder on 40 new people against a hidden Markov model (card C105).

## 5. For the presentation
Start: `npm start` in `backend` (needs internet; the local mode was removed on 2026-12-29), `npm run dev` in `website`, then http://localhost:5173. The library: `Abstractor/demo/DEMO.html`.
> "My library finds groups without labels and may say *nothing here*. My news site groups articles by event and shows why they belong together. What failed is written down as well."
