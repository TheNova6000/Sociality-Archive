# LOOP-REBUILD: rebuild the system one component at a time

> **Guide.** *What:* Record of past work. *Use it when* you ask how a result came about. *Watch out:* history: read, do not rewrite.

Started 2026-12-23 at the owner's word: *"take test cases classify them into class of having similar component as a back track … take that component do a deep research and rebuild that component … one by one we r gonna rebuild whole system … from real research papers and document everything each change each research and each implementation and pre registration … if it fails the validation threshold u need to loop over the errors"*. **This file is the prompt.** To go on in any session:

```
/loop Read docs/LOOP-REBUILD.md from disk in full and do exactly one round of it, starting at its step 0. Trust that file, handoff.md section 0 and the result files over any chat summary.
```

The chat counts as lost at the start of every round. State, rules and numbers come from files only. If a chat and a file disagree, the file wins.

## The goal (the owner, 2026-12-23)
*"rebuild systems … loop until u make our model cross 85% average accuracy in most of the tests over datasets irrelavent to easy hard or anything i want a consistant 85 after that we can push"*

How the session measures it, written before any new result:
- **Main figure: mean AR** (agreement with the true groups, corrected for luck: 0 = guessing, 1 = perfect), number of groups not told, every set counted, no set left out. AR is stricter than plain accuracy; plain accuracy (share of points in the matching group) is shown beside it.
- **Three collections, each on its own, never mixed into one flattering average:** (1) the 32 development sets, (2) the 9 real sets, (3) fresh made-up data, including data without groups. The goal is met when **each** is at .85 or more (real sets: plain accuracy, see the note on the measure below). "Consistent" is shown by the share of sets at .85 or more.
- **Start: .801** on the 32 sets (21 of 32 sets at .85 or more), from `code/ex/goal85.py`. HDBSCAN 1%: .775. Best of our four answers per set, chosen with the labels: .909.
- On real data the labels may not be groups at all. A classifier that is *told* the labels is run beside it; where even that stays under .85, no fair method can be expected to pass, and the owner is told so. The set still counts.
- The 32 sets have been used many times, so .85 there is a development figure. **The proof is one run on the 29 held-out sets, only when the owner says so.**
- T1 (99% of sets solved) stays as the far target.

## Time and second stage (the owner, 2026-12-23 04:24)
*"loop over tomorrow and day after tomorrow document research and try to get highest possibe score or 85% after that we can push it more to 98%"*
- **Run through 2026-12-24 and 2026-12-25.** Research and documentation count as work, as before.
- **Stage 1:** .85 on each collection. If it is not reached by the end of 2026-12-25: report the highest score honestly, with what blocks the rest, and ask the owner whether to go on (exams start 2026-12-28).
- **Stage 2, only after stage 1: 98%.** Read by the session as mean AR .98, same measures, same three collections, all sets; the owner may correct this. Reaching .85 therefore no longer ends the loop: report it, then go on to stage 2.
- Known now: with the labels, classifiers average AR .794 on the 9 real sets, and the best published answer per set, told the number of groups, averages .950 on the 32 sets. So .98 is above every ceiling measured so far. It stays the aim; no claim is made that it can be reached.

## One component, from error to pass
**0. Wake up.** `date`. Read this file, LAB-RULES (all, §13 first), SESSION-PROTOCOL, handoff section 0 and the last two entries of [experiment-log-ex.md](experiment-log-ex.md). List files changed since STATE. `code/lab.py check` must pass; if not, repair the records first. A running Kaggle job: check it, go on from the step STATE names.

**1. Sort the failures.** `code/ex/errormap.py` puts every failed set into the component that loses it. The table is in [error-classes.md](error-classes.md). Take the component with the most failures, unless STATE names one that is not finished.

**2. Say why it fails, before looking for a cure.** For each failed case: what went in, what came out, what was right, at which step it broke. One table. "Not known" is allowed; a guess is called a guess.

**3. Research, deep.** A card in `component-research/`, the four questions of rule 1b. At least three ways to do this job, from papers, with how each source was read; at least one main source read past its abstract. For each way: how it works, where it was shown to work, where it fails, does it answer the cause found in step 2? Choose one and say why not the others.

**4. Test cases for this component alone.** (a) The failed cases, for understanding. (b) Made-up look-alikes of each cause, with a design seed. (c) The same makers with a fresh seed, **and at least one kind of shape never used for design**: this is the validation. (d) Cases the old component got right: they must not break. (e) Data without groups.

**5. Pre-register.** Log entry `## EXn`: card, what changes, what is held, what was already seen, numbered predictions, **the validation threshold**, pre-mortem, what each outcome means.

**6. Build and check.** `code/ex/`, self-check against a slow definition, stand-ins down to the saved file, time the real sizes. Over about two minutes: Kaggle. **Expected time there = our processor time x 2 to 3, divided by 4**, every stage timed at full size, also the training at the end (learned from EX11).

**7. Validate.** Recount a second way that does **not** read the same intermediate file as the first. Compare with the old component on the same sets, gains and losses by name, 95% intervals.

**8. Passed?**
- **Yes:** the new part replaces the old one. Run the whole system on the 32 sets and the 9 real sets, write the new figure, go to step 1.
- **No:** sort *its* errors by cause (step 2) and go round again: research the largest cause, change that part, new seed. **The threshold does not move.** After three failed rounds on one component: write down what is known, park it with the reason, take the next component.

**8b. Redesign before the next run (the owner, 2026-12-23 21:12: *"if a test fail we need to use all research and learnings to be used to update and fix things in next experiment"*, *"u must have waited until full review and did make a new implementation plan for the system and runned it"*).**
- No experiment is run because it stands in a list. Lists of coming experiments are proposals.
- After every result: wait for the full review, then write a table **"what we learned → what it changes in the system"** with every result and paper since the last plan. A failure whose cause is known must be repaired in the next design, or the plan says why not.
- Then one new implementation plan, tested small first (parts switched on one at a time on the same sets), and only then a long run. Nothing is sent to Kaggle between a result and this plan.

**9. Records, at once.** The seven records of SESSION-PROTOCOL, [error-classes.md](error-classes.md), STATE. `lab.py check` passes before the next EX. Tell the owner in a few plain lines. Schedule the next round.

## Thresholds
The owner sets pass marks for the project (T1 = 99%). The thresholds for single components are **set by the session before each run, written in the log, and can be raised or changed by the owner**. They are for deciding "go on or repair", not for claims.

## Never
- Load, score or look at the 29 held-out sets.
- Move a threshold after a result, or choose a setting because of one benchmark set. The 32 sets have been used nine times: the validation of a component is on fresh data; the 32 sets are run once per rebuilt component.
- Report a pick made with the labels as a result.
- Install, use git, spend money, use subagents, stop a program we did not start, or write outside `Abstractions/`. Copy code whose licence forbids it.
- Put data that is not public or made-up on Kaggle.
- Write a claim wider than what was tested.

**Measure for the 9 real sets, changed 2026-12-23 04:31 with the owner's agreement, before any EX11 real-set score was fetched or seen:** the goal there is **mean plain accuracy .85** (each group matched to at most one class, the rest counts as wrong). The other two collections keep mean AR. Why: classifiers given the labels average AR .794 but accuracy .903. Two guards: (1) the "everything in one group" score is always shown beside it; (2) never write "85%" for the real sets without "plain accuracy" and the AR in the same line. The 98% stage is a direction for the real sets, not a mark. Script: `code/ex/accuracy.py [ex11.json]`.

| Nine real sets, mean | Plain accuracy | AR |
|---|---|---|
| everything in one group | .372 | 0 |
| HDBSCAN 1% | .557 | .345 |
| k-means, number by silhouette (2 to 20) | **.703** | **.536** |
| classifier told the labels (ceiling) | .903 | .794 |

**On real data the baseline to beat is k-means with silhouette, not HDBSCAN.**

**Ceiling, measured 2026-12-23 08:35:** the best answer in our list, picked with the labels, averages accuracy **.838** on these sets, so .85 cannot be reached there by a better judge alone. After number 14, component 2 (the proposer) comes next, for tables of real data ([error-classes.md](error-classes.md)).

**Where new methods come from:** [method-map.md](method-map.md) (57 branches: 11 tested, 2 tested once, 19 only read, 25 unseen). When a component needs a rebuild, look there first, and update the status after each test.

## Plan after EX15 (written 2026-12-23, before EX15's result)
**History since 2026-12-23 21:17: replaced by card [C38](component-research/C38-one-new-plan.md) (LAB-RULES §13G). The same holds for the day roadmap and the older plan below. Thresholds written here are not made easier.**
Why: the second report (`reports/Clustering plan after EX15.md`). It replaces steps 2 to 7 of the plan below; its thresholds were set before any result. Each step still needs its card, predictions and pre-mortem.

| Order | Step | What it answers | Go on if |
|---|---|---|---|
| 0 | **Close EX15** | first "one or several?", then the judge | its own thresholds, unchanged. **Passed:** its judge is the base for step 1. **Not passed:** component parked (round 3 of 3), EX14's judge is the base |
| 1 | **Practice tables** (card [C37](component-research/C37-practice-tables.md), idea I52): the same judge trained twice, on shapes only and on shapes plus five kinds of made-up tables | does varied practice carry over to a kind of table it never saw? | each table family left out in turn: mean AR at least .02 above the judge trained on shapes only, 95% interval above 0; left-out shapes not more than .01 lower |
| 2 | **New answers for tables** (cards [C33](component-research/C33-answers-for-real-tables.md), [C34](component-research/C34-torque-as-extra-answers.md), idea I53), one kind at a time: `tied` mixtures, pooled scaling, column weights, Torque, kernel PCA with Ward | does the best possible answer rise? | a kind stays if the best possible AR on the table families rises by .01 or more, 95% interval above 0, **and** the judge's own AR does not fall |
| 3 | **Better choosing** (card [C36](component-research/C36-choosing-like-hbcl.md), ideas I51, I54): a short list of 12, compared in pairs, with repeatability and weighted silhouette as extra measures | can the gap to the perfect choice shrink? | left-out AR at least .02 above step 2's judge, 95% interval above 0, no family more than .03 lower. **14:20: `look51.py` does not clearly favour pairs (+.010, interval touches 0), so pairs are only shown beside the main test and do not count for passing. First repair the short list: 12 answers lose .078 even with a perfect choice. 14:58: 24 answers with at most 2 per kind of method lose only .026 (`look52.py`, card C36, 6a); use that list instead of 12** |
| 4 | **"Is this pick right?"** set on left-out families | can it say when it does not know? | reported beside the score; it never drops a set from the mean |
| 5 | **The whole system once** on the 32 sets and the nine real sets | the goal | .85 on each collection, plain accuracy with AR beside it for the real sets |
| 6 | The owner's direction: attention as motion, sums over all tree cuts, levels | moving through the space | cards C29, C30, idea I41 |

- **Order changed 14:56, before any result of steps 1 to 3: step 3 (choosing) now comes before step 2 (new answers).** Why: in a first look the new answers raised the best possible AR by only .005 (card C33, 4c), while a perfect choice from today's list is far above our judge. Thresholds stay as written; step 3 is compared with the judge of step 1 instead of step 2. Step 2 then tests (16:04) `full` mixtures with five starts first (card C33, 4d), then only `weights` and `kernel`, and `tied` on real tables if ClusBench is allowed.
- **Numbers after the change (15:35):** EX17 = better choosing (step 3), EX18 = new answers (step 2). The day roadmap below still uses the old numbers.
- **If the owner says yes to ClusBench:** it becomes the check for steps 1 to 3, split by source table, our nine real sets and near copies left out by name. Extra threshold for step 1: mean AR at least .03 above k-means + silhouette there, 95% interval above 0.
- **If the owner says no or nothing:** made-up tables only. Weaker evidence; say so in every report.
- **If step 1 fails:** practice data is not our lever. Keep the shapes-only judge, go to step 2, and tell the owner that the papers' gain did not repeat.
- **Honest expectation (a judgement, not measured):** made-up data can reach .85; the 32 sets perhaps; the nine real sets probably not by 2026-12-25, since a perfect choice gives plain accuracy .838 (AR .704) today.

## Day roadmap, 2026-12-23 14:10 to 2026-12-24 morning (asked for by the owner)
Times are estimates from EX14 (153 min for about 1,540 sets). If one block is late, all later ones move; no check is skipped to catch up. Thresholds: "Plan after EX15".

| When | On Kaggle | In the session | Finished when |
|---|---|---|---|
| 14:10 to 16:20 | EX15 | result of `look51.py` into C36; write the five table makers (C37) with self-checks; time real sizes | a classifier told the labels can separate the groups in every family |
| about 16:20 to 17:30 | EX15 ends | fetch, recount, verdict, errors sorted, all records | `lab.py check` passes |
| about 17:30 to 20:00 | **EX16: practice tables** (plan, predictions and pre-mortem first). Reuses EX15's saved measures for the shapes, so only the table sets are computed | write the new answers for step 2 (`tied`, pooled scaling, column weights, kernel PCA + Ward; Torque is ready) | EX16 sent only after timing |
| about 20:00 to 20:45 | | EX16 verdict and records | keep or drop practice tables |
| about 20:45 to 24:00 | **EX17: new answers**, each kind counted alone | write the comparing judge and the two short-list measures (step 3) | EX17 sent |
| night | **EX18: better choosing**, after EX17's verdict | timer continues; research while waiting | records complete by morning |
| 2026-12-24 morning | | short report; whole system once (step 5) if steps 1 to 3 gave a gain, otherwise sort errors again | the owner has the scores of all three collections |

- **EX15 passes or fails:** the day stays the same; only the base judge changes.
- **EX16 fails:** shapes-only judge, EX17 goes on.
- **`look51.py` shows no gain for pairs:** EX18 tests only repeatability and weighted silhouette.
- **The owner allows ClusBench:** check of names and size first, then it becomes the check set from the next experiment on.

## Plan from the deep research (written 2026-12-23 10:05)
Why: the report (`reports/Clustering plan for unknown group number.md`). Each step still needs its card, predictions and pre-mortem. EX14's plan and thresholds are unchanged.

| Order | Step | What it answers | Go on if (set now, before any result) |
|---|---|---|---|
| 1 | **Close EX14** | does path distance repair thin shapes? | its own threshold, unchanged. **Done 2026-12-23 12:21: not passed (rings .592)** |
| 2 | **Practice tables.** With the owner's yes: ClusBench on Kaggle, first 1,000 rows, split **by source table** into practice and check. Our nine real sets and near copies are left out by name | nothing yet; it is the ground for 3 and 4 | names checked by the program before loading; a list of excluded names is saved |
| 3 | **New answers for tables** (component 2, card C33), one kind at a time: shared-shape mixtures, then Torque with straight and cosine distance (card [C34](component-research/C34-torque-as-extra-answers.md)), then medoids or mixtures of t | does the best possible answer rise? | a kind stays if it raises the best possible plain accuracy by .01 or more on the practice tables, 95% interval above 0 |
| 4 | **Judge trained on shapes and tables together** | does practice on real-like tables carry over to unseen tables? | on the check tables mean AR at least .03 above k-means + silhouette, 95% interval above 0; left-out shapes not more than .02 lower than before |
| 5 | **"One group or several?" on curved shapes and boxes.** Changed 2026-12-23 10:35: the gap statistic is out. It answers a case we already get right (EX11: 35 of 35 empty sets) and cuts rings ([dev-instruments](dev-instruments.md)) | are EX11's errors here (71 made-up sets called one group wrongly, 26 split wrongly) still there after EX14? | **count them again in EX14 first.** Rule, fixed 2026-12-23 10:55 before any EX14 result: `code/ex/trace14.py`, AR lost on the left-out made-up sets, both directions added together; worked on only if that is among the two largest causes. In EX11 it was the largest (74.8 of 185 AR lost). If yes: card, then threshold with its plan. Pruning neighbour trees (arXiv 1105.0540) was read and is out: its guarantee is empty at our sizes. **2026-12-23 12:21: yes, largest cause in EX14 (81.0 of 157.8), mostly "one group" too often; look at those sets first.** Candidate, doubtful for that direction because it is strict itself: **AuToMATo ([C26](component-research/C26-automato.md), EX10) as one more measure for the judge**, not as a gate that overrules it |
| 6 | **The whole system once** on the 32 sets and the nine real sets | the goal | .85 on each collection, measures as above |
| 7 | Then the owner's direction: attention without training, sums over all tree cuts, levels | levels, moving through the space | cards C29, C30, idea I41 |

- **If EX14 fails only on rings:** compare with their ceiling, park shapes, go to step 2. **If it fails elsewhere:** sort its errors first; that would be round 3 of 3.
- **If the owner says no to ClusBench:** steps 3 and 4 use made-up tables with touching, unequal, skewed groups and useless features. Weaker evidence; say so.
- **Honest expectation:** .85 on real tables in general is not supported by the papers read (best method .57 plain accuracy on 48 tasks, best per task with labels .71; AR not usable from that text). On our nine easier sets the start is plain accuracy .769, AR .614.

## Waiting time is research time (the owner, 2026-12-23)
While a job runs, a round does not just wait: it researches the directions being tried or next in line, for the four questions of rule 1b. **Every search is written into [research-log.md](research-log.md) at once**, also when nothing was found, with how it was read. What is worth building becomes a card. Nothing is built or changed in the running experiment because of it. The open questions at the end of the research log are the to-do list.

## Backup timer
Every 20 minutes (the owner, 2026-12-23) a job wakes the session with the line above and it catches up to the next thing. It never starts a second copy of a running round. When the loop stops, write "finished" or "stopped" as the Step and delete the job.

## When the loop stops
The owner, 2026-12-23: *"loop until we reach it dont stop until we do"*. So:
- **It stops when the owner says stop**, or at the end of 2026-12-25 with a report and a question (see "Time and second stage"). At .85 on all three collections it reports and goes on to stage 2. A parked component is not a reason to stop: take the next one, and come back with new research.
- After every 10 experiments, or after a compaction: handoff section 0 and a short report, then **go on**, with everything re-read from disk.
- If a collection cannot reach .85 by any fair method (shown by a classifier that is told the labels), say so to the owner with the numbers, and keep working on the rest. Never reach the goal by dropping sets, changing the measure, using labels to choose, or tuning on the 32 sets.
- Only installing, spending, git, the held-out sets or the owner's marks need the owner; put the question in the report and work on something else meanwhile.

## STATE (update after every step)
| | |
|---|---|
| Updated | 2026-12-24 17:25. **The rebuild loop is STOPPED.** Only single tests the owner asks for |
| Component | How a signal is joined with the judge: suggest, not force (card C43) |
| Current experiment | EX26 closed (better than the live app, not shown better than the simple recipe). look80 (facts as extra methods, the 555 only) runs |
| Step | **STOPPED.** The work goes on in [LOOP-NEWS.md](LOOP-NEWS.md) (news only, from 2026-12-24 evening) |
| Kaggle job | **`levels-dev-look80`**, sent 2026-12-24 17:25, expected 45 to 90 min. Do not resend |
| Deep research, asked for by the owner 2026-12-23 | **Done 2026-12-23 10:05, by the session alone.** Report in `reports/`, notes in `research_notes/`. A second one, for the time after EX15, done 14:08: `reports/Clustering plan after EX15.md`. Next steps: section "Plan after EX15". Waiting for the owner: may we use ClusBench on Kaggle? |
| Best so far, not told k, 32 development sets | 32 sets: EX5's pool mean AR .801, 17 solved; EX21's DW .776, 9 solved; always HDBSCAN 1% .775, 14. **Real sets, plain accuracy with AR:** EX11 .769 with .614; DW .733 with .592. **Made-up, unseen kinds:** DW .802 on EX21's mix with tables (shapes alone .829); EX14's judge .837 and .852 on shapes only, other draws |
| Goal now | .85 on each of the three collections: mean AR on the 32 sets and the made-up data, mean plain accuracy (AR beside it) on the 9 real sets |
| Experiments in this session of the loop | 15 (EX11 to EX25 closed) |
| Components passed / parked | none / 1 (number of groups + judge + gate), .837 and .852 on made-up data |
