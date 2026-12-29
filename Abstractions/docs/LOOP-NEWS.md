# LOOP-NEWS: make the grouping of Sociality's news better

> **Guide.** *What:* Rules and STATE of the news loop. *Use it when* a timer or session continues the loop. *Watch out:* do what STATE says; paused by the owner on 25 December.

Started 2026-12-24 17:31 by the owner: *"i want u to loop over the system im going to study use all research use docs sometimes use /adversarial-review to really understand if we r doing anything wrong ... try to improve this one more and more its enough just news data if it works well its better for my presentation"*. The old rebuild loop (LOOP-REBUILD.md) stays stopped. **News only.**

## Step 0, every time
**First [Abstractor/](../Abstractor/README.md) and [OWNERS-VISION.md](OWNERS-VISION.md): the owner's plan in their own words; the work must serve it.** Then:
`date`; this file; LAB-RULES.md (section 13 first); the last entry of `experiment-log-ex.md`; card [C45](component-research/C45-news-as-groups.md); `code/lab.py check`. A job inside its expected time and nothing else useful to do: say so in one line and end the turn. Never send a second copy.

## Goal
**Reached so far on fresh news: one state only (EX27) F1 .616 against .417 for the live app. On news of all subjects (EX30) nothing is shown: .704 against .515, .674 against .623 without the largest event. On labels by people: shooting news (EX28) no gain; **Tokyo Olympics (EX33) .448 against .372, passed**.**
Pairwise F1 on **new labelled days that no method was chosen on**, with precision of at least .80 (wrong joins are what a reader sees). Today, on the 379 (used three times): live app .518, simple recipe .671, news version .681, best listed .743. No target such as 85% is promised.

## Rules of this loop
1. **The real test first.** A fresh labelled set is made before more than two further ideas are tried. It is scored once per finished system, never used to choose.
2. **Choose only on labelled sets that are already used:** the 555 (new rule), the 379 and, since EX27, the first fresh 563. A finished system is tested once on new days.
3. Every idea: card and sources, prediction, pre-mortem, a bar fixed before the run, a control (shuffled or plain tuning), one change at a time.
4. **The simple version wins ties.** Our judge stays only if it beats plain tuning.
5. **After three missed ideas in a row:** full review, new research, a new direction (the owner, 2026-12-24 18:30: stay in the loop and raise the score). **End: 2026-12-27 20:00**, with a report. Nothing goes into the live app.
6. Outside review (/adversarial-review, **one** reviewer): before the fresh test set is used, and after any result that looks too good.
7. Article pages: only with the main project's reader and its rules (robots.txt, honest name, a refusal is final), on the cloud server. Everything else runs on Kaggle; news leaves the laptop only as numbers, on private notebooks. The laptop edits files, makes numbers, sends, fetches.
8. Write only inside `Abstractions/` (exception, the owner 19:33: finished news results are added to the main project's `documentation/Memory.md` and `handoff.md`; nothing there is rewritten). The main project, its database and the live app are read-only: a better method is offered to the owner, not switched on.
9. Labels made by the session are marked **AI labels**; they are made before any method is run on those articles, doubtful cards are listed for the owner. Without the owner's check no claim goes beyond "by AI labels".
10. The owner studies until 2027-01-02: no questions that can wait; short report at each finished step.

**Before every idea, look in the main project's own notes first** (`documentation/1-ds-math/1c-events/`): SVD and facts had been tried there already.

**The aim is one thing: a higher score for Sociality's news grouping** (the owner, 19:38). So: methods that solved this in papers, rebuilt, tested in batches by one rule, the best parts adopted; the lesson of each batch goes into the next.

## The cycle for every idea (LAB-RULES 13A, B, G; none may be skipped)
1. **Research:** what is already known, sources read and marked how; into a card and `research-log.md`.
2. **"What we learned and what it changes"**, then one plan: prediction, pre-mortem, control, bar.
3. **Build and check** on made-up data; small trial on Kaggle; then the full run.
4. **Read** by the fixed rule only; full review, errors sorted by part.
5. **Records at once:** log or card, ledger, index, Hypotheses, Component-Map, error classes, ideas, notebook, decisions, loops, `Memory.md`, STATE here, `handoff.md`. An audit of these files after each closed step (the owner asked for it 17:30; it found four with gaps).
6. `lab.py check` passes. Only then the next idea.

## Steps
| # | Step | Bar |
|---|---|---|
| 1 | look80: facts (what happened, numbers, day, main points) as extra methods | card C45, section 4 |
| 2 | **Fresh labelled days: done 17:33.** 563 English articles about Telangana, 2026-12-22 12:00 to 12-24 07:13 UTC; 423 events, 267 true pairs, 7 of them over 24 h apart. AI labels, made before any method ran; `labels.json` fingerprint 3472cf98ac9ff0f7; 14 doubtful calls for the owner in `code/news_local/fresh_labels.py`. Same kind of news as the 555 and 379; all India and long stories are **not** in it | labelled blind, before any method runs |
| 3 | The simple recipe for a whole archive: groups can only form inside chains of similar pairs, so each chain is solved alone; same answer, little memory | exactly equal on the 934 labelled articles |
| 4 | Clean test on step 2: live app, 012, simple recipe, best system so far | once |
| 5 | Late reports (over 24 to 72 hours): a second step that links events into timelines with names and facts | recall of late pairs, precision .80 |
| 6 | Sorted errors: which true pairs are missed, which wrong pairs joined; the next idea comes from there | |

## New orders (2026-12-25 02:05, the owner, before going to sleep)
*"i think u can use sub agents now we have more credits ... but dont use many just 2 and u loop over trying to get a very high score our goal is to solve this problem with 80 to 90% score so yea use research first implementation do deep research and implement document everything read rules.md loop information and other documents so we dont get context poisoning"*
- **Aim:** 80 to 90% on the event score (F1 over pairs, precision and recall beside it). No other score is put in its place; B-cubed is higher by nature (the live app has .889) and is only shown beside it. No promise that it can be reached.
- **At most two helper agents at a time, also for development** (the owner, 2026-12-25 morning). They research, build, count, read and attack; the session splits the work, checks, decides and records.
- **Kaggle:** the hold of 12-24 23:45 is lifted **for this loop only** (the session's reading of "loop over ... implement"): private notebooks, numbers only, one experiment at a time, each with card, plan, prediction and bar.
- **Unchanged:** Rules.md. No neural network in version 1. **Ask before** downloading a dataset, installing, spending, git, publishing. Live app, main archive and database untouched. Read [OWNERS-VISION.md](OWNERS-VISION.md), `../documentation/Rules.md` and LAB-RULES section 13 from disk at every start.
- **The three old sets (555, 379, 563) are for learning only.** A claim needs new articles, labelled before any method sees them.

## STATE (update after every step; short; the old one is in [loop-news-state-until-2026-12-25.md](loop-news-state-until-2026-12-25.md))
| | |
|---|---|
| Updated | 2026-12-25 18:42 |
| Candidate | EQUAL (letters, words, first sentences, text), frozen cut .22; **better than the live way on labels by people (EX33)**, not shown on our own news of all subjects (EX30) |
| Proven on clean news | recipe .616 against live app .417 on one state's news (EX27); **on all subjects nothing is shown** (EX30) |
| Running | nothing |
| Now | **EX36, EX37: the system sits on medium; the luck for counted data is repaired.** Friends' folder `../Abstractor/` finished: program, plan, results, new report, older results apart. Main report and slides corrected (`report/Presentation-corrected.pptx`; the old `Presentation.pptx` was open at the owner's and still has the wrong number) |
| Next | **FINISHED.** The owner closed the development phase on 2026-12-25; the timer is deleted. To return: `../documentation/Phase-1-closed.md`, section 6 |
| Kaggle | nothing running; EX33 done |
| Clean material | `results/news-ai/pool.json`, 2,068 articles of 2026-12-24 19:00 to 12-25 05:00 UTC, seen by no method and no reader |
| Ideas missed in a row | 0 (EX33 passed) |
| Last outside review | 2026-12-25 10:39, direction, two reviewers: meaning as addition yes, as replacement no; proof is missing, not ideas |
| Waits for the owner | report: roll number, group, courses, guide, college, paragraph on AI tools; end of the loop; backup copy |
