# Lab rules

> **Guide.** *What:* Rules of every experiment. *Use it when* before any test. *Watch out:* marks belong to the owner and never move after a result.

**Read §13 first: research first, records at once, files over memory.**

For the project **Resolving the Abstraction Problem Across Hierarchical Data Structures**. Written 2026-12-21, adapted from the rules of the owner's earlier HBCL lab. These are constraints: a result obtained by breaking one is not recorded as a result. "The owner" is Sri Krishna.

## 1. The loop
1. **Question.** One sentence, from a survey, a failed prediction or the [ideas queue](docs/Ideas-Queue.md).
2. **Research.** What is already known? Which simple method must we beat? Do this before designing.
3. **Develop.** Try designs on development data only. Log every design tried, including the failures.
4. **Pre-register and lock.** Method, data, numbered predictions, pass marks, and what was already seen.
5. **Confirm.** Run once on fresh test data. Report whatever comes out.
6. **Compare** each prediction with the result: held or failed.
7. **Learn.** If something was not predicted, go back to step 2. Then pick the next question.

## 1b. Research first, implement, validate in a loop (the owner's rule, 2026-12-22)
Added after loop 2 ran designs with predictions but **without researching each component first**. Every implementation, however small, goes through this cycle. A run that skipped it is logged as "not researched" and its design is not adopted.

1. **Research the component before building it.** Write a research card in `docs/component-research/` answering:
   - **Same component elsewhere:** who has built this piece before, and did it work? (papers, software, other fields)
   - **Different components for the same job:** what other ways exist to do this step, and how do they compare?
   - **Proven implementations:** where has someone already succeeded at what we are trying? What can we copy or learn from?
   - **The check question:** is the component we plan the right one for this step in the pipeline, or is there a better one?
   - Every source is labelled by how it was read (rule 10).
2. **Implementation plan and pre-registration.** The chosen component and why, the alternatives rejected and why, the design, numbered predictions, and what was already seen.
3. **Implement.** While it runs, research approaches **different** from the one tried and save what is learned in the card.
4. **Validate.** Run every test case and validation we have, not only the new one.
5. **Trace every error to a component.** Each failure is classified by the component or architectural decision it comes from, in [docs/Component-Map.md](docs/Component-Map.md). An error that cannot be traced is itself recorded as a gap.
6. **Pick the next job from the map.** The component behind the largest or most important error class is the next thing to research (back to step 1).

Documentation is the memory of this loop: research cards, the component map and the notebook are kept so that over time the lab knows what it is doing and why.

## 2. Pre-registration
- Every experiment has a `PREREGISTRATION.md` with the question, what changes, what is held, numbered predictions with ranges, pass marks and what each outcome means.
- Predictions give the range we believe, not a safe one.
- It is locked with `lab.py lock`, which records a fingerprint of the plan and the code. After that neither file changes.
- Anything that must change later goes under "Amendments" in the experiment's `README.md`, dated, with the reason. If the method changes, it is a new experiment.
- A pass mark never moves after a result. A failed test stays failed.
- If code existed before the plan, the plan says so.

## 3. Development data chooses, test data reports
- Made-up data: development and test use different random seeds. Test seeds are named in the plan and not run before the lock.
- Real data: split by time or by group, so near-copies never sit on both sides.
- Test data is scored **once** per experiment. Nothing is chosen because of a test figure.
- Count each use of a test set in the [ledger](docs/Results-Ledger.md).

## 4. Fair comparison
- Every method is scored beside at least one simple baseline, on the same data sets.
- Baselines get the same care: use their published settings, and say where we had to change them.
- Change one thing at a time when claiming that a part helps.
- If the simple baseline does as well, we use the baseline and say so.

## 5. The luck check
- Any search finds something. Run the **whole search** on data with no structure, keep the best score each time, and count a find only if it beats that.
- Always report false finds on empty data next to correct finds, **for each kind of empty data**, not only the average.
- Say which "empty" models were used. A result holds only against those.

## 6. Numbers
- Every figure in a document comes from a result file, not from memory.
- Give a 95% interval with every rate, and the number of data sets. "10 of 10" is not 100%.
- "Development", "test", "estimated" and "exploratory" are written next to the figure.
- One seed is one seed. Say so.
- A result better than predicted is checked a second, independent way before it is believed.

## 7. Code
- NumPy, pandas, SciPy, scikit-learn, matplotlib. No neural networks in version 1.
- If a step cannot be explained in about a minute, it does not go in.
- Every data maker and method has a small self-check that runs in seconds, **over every setting the experiment uses**. (On 2026-12-21 a data maker looped forever at 10 features because it had only been tried at 2.)
- Before a long run, the **whole** program is run once on a small stand-in with the same shape as the real data, down to its smallest part and its saved file.
- Loops that try until they succeed have a limit and an error.
- Time one unit before starting many. Print progress with `python -u`.

## 8. The machine
- Personal laptop: one heavy job at a time, two threads in total, low priority (`nice -n 15`), under 1 GB.
- **Every heavy program on the laptop is started through the guard** (the owner, 2026-12-23): `code/guard.py run <program>`. It waits for room, holds our programs under 1 GB together and stops only what it started. `code/guard.py` alone shows memory, processor and our programs.
- **No experiments or looks on the laptop (the owner, 2026-12-24 about 02:03):** they run on Kaggle, first as a small trial there. The laptop only edits, checks records (`lab.py check`), sends and reads results.
- A run that is stopped is analysed first, then fixed, then restarted. Write the cause in the notebook.
- Python is only `C:\Users\srikr\.venvs\term2\Scripts\python.exe`. Ask before installing anything.

### Kaggle (the owner's choice, 2026-12-21)
- Runs longer than about two minutes go to Kaggle through `code/kaggle_run.py`. Write and quick-check here first.
- Notebooks are **private**, with neutral names. Only code and made-up data go up. News data, or any other private data, needs the owner's yes first.
- Public data is downloaded by Kaggle itself, not by the laptop (the owner's choice). The source and licence are written in the program.
- The token stays in `~/.kaggle` and is never printed or copied.
- A real test runs in one place only, once. The helper refuses it without an intact lock.
- Library versions are saved with every result, because Kaggle's may differ from ours.

## 9. Data and boundaries
- This folder is a branch. Write only inside `Abstractions/`. The main Sociality project is read-only from here; open `../data/archive.db` with `?mode=ro`.
- Until the main project's 2026-12-22 test is labelled, use only the 555 articles already seen.
- Never start a second collector. Never print or copy anything from `../.env`.
- Never send names, email or project details to outside services.

## 10. Sources and wording
- Never invent a source or a number. Label how each source was read: [full], [passages], [abstract], [title only], [known], [inference].
- Claim only what was tested: "on these data sets", not "in general".
- "New" is used only after a targeted search, and then as "not found", with the search named.
- Simple English, short sentences, tables.

## 11. Who decides
| Decision | Who |
|---|---|
| Research, development runs, drafts, notes | The session, without asking |
| Pass marks, and any change to them before the lock | The owner |
| Locking and the single test run | The session, once the owner has agreed the marks |
| What is kept, which line of work stops, use of new real data | The owner |
| Installing, git, GitHub, spending, subagents | Ask first. Only the owner merges |

## 12. Where things are recorded
| What | Where |
|---|---|
| Plan and predictions | `experiments/A0N-name/PREREGISTRATION.md` |
| What happened, held or failed, amendments | `experiments/A0N-name/README.md` |
| One row per experiment | `experiments/README.md` |
| Raw output | `results/a0N/` |
| Every measured figure | `docs/Results-Ledger.md` |
| Every claim and its status | `docs/Hypotheses.md` |
| What was done, decided, broken, by date | `docs/Lab-Notebook.md` |
| What to try next | `docs/Ideas-Queue.md` |
| Where to resume | `handoff.md`, section 0 |
| Research before each component (rule 1b) | `docs/component-research/<component>.md` |
| Which error traces to which component | `docs/Component-Map.md` |

Added 2026-12-22 13:08 at the owner's request ("update all docs such that next time we can open any other session"). These rows add places where things are recorded; they change no rule.

| What | Where |
|---|---|
| Loop experiments (X-numbered): predictions before, result after | `docs/experiment-log-loop5.md` |
| One ledger row per loop experiment, with its figures | `docs/Results-Ledger.md`, section "Loop 5, one row per experiment" |
| What each research card's idea did when tested | the card's "What the experiments showed" table; index `docs/component-research/README.md` |
| Every option of the system and its evidence | `docs/SYSTEM.md` |
| Every decision, the owner's and the session's | `docs/decisions-log.md` |
| Rule breaches and how they were fixed | `docs/compliance-audit-2026-12-22.md` |
| Benchmarks and proposed targets | `docs/survey-13-benchmarks-and-targets.md` |
| Kaggle runs | `code/kaggle_run.py`; output fetched into `results/loop5/`; list in `docs/loops.md` |
| Every loop started, its prompt and how to restart it | `docs/loops.md` |
| **Every idea, the owner's and the session's, the same hour, in clear words** (the owner, 2026-12-27) | `docs/IDEA-BOOK.md`; its number in `docs/Ideas-Queue.md` |

## 13. Never again: research first, records at once, files over memory (the owner's rule, 2026-12-22 19:45)
Added after 2026-12-22, when, over one long chat with automatic compaction, the session (a) ran about 70 experiments before writing their records, (b) built several components without a research card, (c) sent a Kaggle run whose length was unknown and could not be stopped, and (d) lost the rules from its working memory. The owner lost a day of exam preparation fixing this. These rules exist so it cannot happen again. Breaking one stops the work until it is repaired.

**A. Research is the project.** Every experiment, however small, starts from a research card (`docs/component-research/Cn-*.md`, rule 1b) whose sources were read *in this session or are cited with how they were read*. No card, no build. A tweak to an existing component cites the card it belongs to and adds a line to it. "I already know this" is not research.

**B. One experiment at a time, closed before the next opens.** The cycle is: card → predictions with pre-mortem → run → the 7 records (SESSION-PROTOCOL, "After every experiment") → `lab.py check` passes. Only then may the next experiment start. No batching records "for later"; later does not come.

**C. `lab.py check` enforces A and B.** From X99 and A13 on, it fails when an experiment entry lacks a card link, predictions, a pre-mortem, or (once it has a result) its own ledger row, its index row and a line in its card. A session may not start a new experiment while the check fails.

**D. Files are the memory, not the chat.** Automatic compaction rewrites the chat into a summary that can be wrong, drop rules, or invent progress (context poisoning). So:
1. After any compaction, resume, or a gap of more than an hour: re-read SESSION-PROTOCOL.md, this file in full, and handoff section 0 **from disk** before any action. Never act on a summary's account of what is done; verify it from files and `date`.
2. Keep a session short. After about 10 experiments, or when the chat has been compacted once, write handoff section 0 and tell the owner it is a good time to start a fresh session.
3. Never write "done" in a record without the file or figure that shows it.

**E. Kaggle and long runs.** Time real sizes locally before any push and write the expected time down; a run that cannot be timed is split. `kaggle_run.py` cannot cancel a run.

**G. What we learned changes the next experiment (the owner, 2026-12-23 21:12).** *"if a test fail we need to use all research and learnings to be used to update and fix things in next experiment dude not fix all the experiments as they r and just updating afterwards"* Added because EX16 failed with a known cause and EX17 was still run as it had been listed.
1. After every result, wait for the **full review**: verdict, errors sorted by cause, any review agent's report, looks still running that bear on it.
2. Then write a table **"What we learned and what it changes"**: every result, failure and paper since the last plan, and for each one the change in the system, or why there is none. A failure whose cause is known is repaired in the next design.
3. From that table, **one new implementation plan**. A list of planned experiments is a proposal, never a queue. Nothing goes to Kaggle between a result and this plan.
4. **Small first:** parts switched on one at a time on the same sets; a long run only for what survived.
5. `lab.py check` fails from EX18 on if a plan has no "What we learned and what it changes".

**F. Tell the owner the truth about state.** If records are behind, say so first, before new work, with the count of what is missing.
