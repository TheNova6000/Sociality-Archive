# LOOP-EX: the overnight loop (Ex 1, Ex 2, …)

> **Guide.** *What:* Record of past work. *Use it when* you ask how a result came about. *Watch out:* history: read, do not rewrite.

Started 2026-12-22 at the owner's word before going to sleep: *"go in a loop with a prompt saying to do research before every implementation and document everything after each change, after each research, implementation, error analysis and more, even tests, validations … such that the auto compact of chat cannot poison the context"*. **This file is the prompt.** To restart in any session, type:

```
/loop Read docs/LOOP-EX.md from disk in full and do exactly one round of it, starting at its step 0. Trust that file, handoff.md section 0 and the result files over any chat summary.
```

## Why the chat cannot poison this loop
The chat is treated as lost at the start of every round. Everything needed is in files:
- **State** is the block "STATE" at the end of this file. It says which step we are in. It is updated after every step, not at the end.
- **Rules** are re-read from disk every round. A rule remembered from the chat does not count.
- **Numbers** come from result files. A number seen only in the chat or in a summary is not used.
- **"Done"** means the file exists and was looked at this round.
- If the chat and a file disagree, the file wins. If two files disagree, the result file wins (SESSION-PROTOCOL, last section).

## The aim, in order
1. **Beat 14 of 32**: a combined system, not told k, that solves more development sets than always using HDBSCAN (A12). Then the ceiling of the present proposers (19), then further. The target stays 99% (T1).
2. **Stay honest on empty data**: a change that finds groups where there are none is not adopted (T2 guard).
3. **Keep the core question in view**: levels, and levels that hold across branches. At least every fourth experiment asks how the combined system gives levels, not only one flat grouping.

No loyalty to any method: adopt, change, combine or drop anything. Different methods may serve different forms of data.

## Branches to try (the owner, 2026-12-22, about 22:07: "try everything try every branch")
Give each branch at least one honest experiment before going deep in any one, unless a result makes a branch pointless (then write why). One at a time, each with its own card. The order follows the errors, not this list.

| Branch | Question | State |
|---|---|---|
| A. Judge | Choose between finished answers without labels | dunn: 17 with four answers, a perfect judge 21. Agreement 16 (EX6), "left to split" 14 (EX8). **Rests** until there are better answers |
| B. Number of groups | Let each method offer several group counts, then choose | Simple rules 15, luck cut-off 9 to 10, own-ground 13, own-strict 14 (EX2, EX3, EX5); told k 22. Thick long groups are still cut |
| C. More proposers | Genie's and Lumbermark's trees, written from the papers; spectral | EX2 done: Lumbermark's tree kept (ceiling with H, G, K now 25). Genie and spectral still open |
| D. Merge the answers | Evidence accumulation; a good and varied subset (Fern & Lin) | EX6: 11 alone, 15 in the pool, weighted merge 8. Not adopted. Choosing a subset: open, low priority |
| E. Form of the data first | Measure the form (round, curved, uneven density, noise), then route to a method | EX5: routing each side by local dimension does not carry over to real shapes. Form seen from further away: open |
| F. "No groups" | Stop HDBSCAN and others from finding groups in empty data | EX3 and EX5: 30 false of 35 fall to 5, own-strict 2. Needs the panel and fresh empty shapes |
| G. Below a failed split | Look further down before stopping (E38) | open |
| H. Levels | Turn the combined answer into levels, and carry them across branches (the core question) | EX7: two trees that must agree: 90% exact on known made-up kinds (Ward 68%), 32% on new ones. Not adopted. Real data and across branches: open |

## One round
**0. Wake up.** Run `date`. Read from disk: this file, [LAB-RULES.md](../LAB-RULES.md) (all, §13 first), [SESSION-PROTOCOL.md](../SESSION-PROTOCOL.md), [handoff.md](../handoff.md) section 0, and the last two entries of [experiment-log-ex.md](experiment-log-ex.md). List files changed since STATE was written; if another session made them, follow its work and do not redo it. Run `code/lab.py check`. **If it fails, repair the records; nothing else happens until it passes.**

**1. Continue, do not restart.** If STATE names a running Kaggle job, check it. Still running: go to step 9. Complete: fetch and go to step 6. Otherwise carry on from the step STATE names.

**2. Choose one question.** From the largest error class of the last experiment, or the ideas queue. One change at a time. Write it in the log as `## EXn: <question>`.

**3. Research, before any code.** Answer the four questions of rule 1b in a card in `component-research/` (new, or an addition to the card it belongs to):
   - who has built this piece, and did it work; what else does the same job; what can we copy; is it the right piece?
   - Open the sources. Label each: [full], [passages], [abstract], [search summary]. At least one main source must be read past its abstract. Nothing invented.
   - Say what we expect to go wrong, from what others report.

**4. Predict.** In the log entry, before running: *Card* (a link), *What changes / what is held*, *What was already seen*, **Predictions** with ranges, **Pre-mortem** (how could this look good and be wrong? how could our own code be wrong?), *Baselines* (always-HDBSCAN is always one), *What each outcome means*.

**5. Build and test.**
   - Code goes in `code/ex/`. A self-check runs in seconds and covers every setting used: a case with a known answer, a case with no groups, and the smallest set.
   - Then the whole program on stand-in data, down to the saved file.
   - Time the real sizes and write the expected minutes down before any push. Expected under 60 minutes, or split it. Kaggle runs cannot be cancelled.
   - Save every candidate partition and every score, so later questions can be answered from the file without a new run.

**6. Judge.** Recount the main figure a second way from the result file. Each prediction: held, failed, or not judged. Give 95% intervals. Then the validation list:
   - the 32 development sets, beside always-HDBSCAN on the same sets, with sets gained **and lost** by name;
   - data with no groups (false finds, per kind);
   - more than one seed when the method uses chance;
   - before a change is *adopted*: the 9-set real panel too.
   - Surprisingly good or bad? Look for a bug first.

**7. Trace the errors.** Every failed set gets a cause and a component in [Component-Map.md](Component-Map.md): proposer (nobody found it), judge (somebody found it, not picked), number of groups, scale, or not known. "Not known" is an allowed answer; a guess is labelled as a guess.

**8. Write it down, now.** The records of SESSION-PROTOCOL, in its order: the log result and verdict; its own row in the [ledger](Results-Ledger.md) and in [experiments/README.md](../experiments/README.md); the card's results table; SYSTEM.md if the system changed; hypotheses, ideas, component map; decisions log and notebook; handoff section 0; STATE below. Then `code/lab.py check` must say "all records agree". **Only then may the next EX be opened.**

**9. Close the round.** Update STATE. Tell the owner in two or three plain lines what was asked, what came out, what is next. Schedule the next round with the same `/loop` line. Waiting for Kaggle: wake when it should be done. Otherwise soon.

## Never
- Load, score or look at the 29 held-out sets, or change the 32/29 split.
- Move a pass mark, or pick a setting because of one set.
- Report a pick made with the labels as a result. It is a *ceiling*, and is called one.
- Install, use git, spend money, use subagents, stop a program we did not start, or write outside `Abstractions/`.
- Put data that is not public or made-up on Kaggle. The laptop does not download the battery.
- Write a claim wider than what was tested. "Best so far on 32 development sets" is the widest allowed.
- Keep going when two rounds in a row fail for the same unknown reason: write down what is known, and take another question.

**Overfitting:** the same 32 sets are used again and again. Keep the count of experiments scored on them in STATE, and say it beside every "best so far".

## Backup timer (the owner's yes, 2026-12-22)
An hourly job in the same session reads STATE and restarts a stalled round. It does nothing while the loop is healthy, so **STATE must carry the true time of its last update** (from `date`). When the loop stops, write "finished" or "stopped" as the Step in STATE and delete the job (CronList, CronDelete). A new session has no backup until one is made again.

## When the loop stops
At **10 finished EX experiments**, or when something only the owner may decide blocks all useful work, or when the owner says stop. Then: handoff section 0 complete, and a morning report in `docs/morning-report.md`: one table (experiment, question, result, kept or not), the best figure beside HDBSCAN, what failed, what the owner must decide. After that a fresh session is better than a long one (LAB-RULES §13D).

## STATE (update after every step)
| | |
|---|---|
| Updated | 2026-12-23 02:18 |
| Current experiment | none; EX10 closed |
| Step | **finished**: ten experiments done, the loop has stopped. Report: [morning-report.md](morning-report.md). Start again only at the owner's word |
| Kaggle job | none |
| Best so far, not told k, 32 development sets | EX5's pool (H, G, K, own-ground, chosen by dunn): 17, after 9 experiments on the same sets; not shown to beat always HDBSCAN 1% (14), p = .38 |
| Finished EX experiments | 10 (levels in EX4, partly EX5, EX7, EX9) |
| Experiments scored on the 32 sets | 9 (A12, EX1, EX2, EX3, EX5, EX6, EX8, EX9 fitted, EX10) |
| Next question | AuToMATo as the "no groups" gate (I34) on the 9 real sets and new empty shapes; and why nobody solves graph, mk3, s2, s3 and s4 |
