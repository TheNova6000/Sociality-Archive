# Loops: every loop that was started, and how to run one

> **Guide.** *What:* Every run that was sent, and how to send one. *Use it when* before a Kaggle run. *Watch out:* never send a second copy of a running one.

Written 2026-12-22 13:10 at the owner's request ("even write the started loops and more"). One place for every loop: who started it and with what words, what it did, where its records are, how it ended, and how a new session restarts it. Figures are not repeated here; they are in the [ledger](Results-Ledger.md) and each loop's own page.

## What a "loop" is in this lab
- The owner starts it, usually while they study, and the session works through ideas without asking at each step.
- **The deal** (owner, loop 5): try anything, but document everything. Every attempt, kept or rejected, is written up; predictions come before the run; nothing is locked or tested inside a loop (development only).
- Since loop 3, **research first** (LAB-RULES §1b): a research card before any new mechanism.
- Since 12:23 on 2026-12-22, **goal-directed**: aim at the field's real benchmark (targets in [survey 13](survey-13-benchmarks-and-targets.md), marks set by the owner).

## Register of loops

| Loop | Started (2026-12-22 unless stated) | Owner's words / trigger | Plan or log | What it did | How it ended |
|---|---|---|---|---|---|
| 0, the first research loop | 2026-12-21 | Owner started the research loop and asked for the HBCL lab's method (rules, records, handoff) | [Lab-Notebook](Lab-Notebook.md), 2026-12-21; A09, A10 | Lab set-up (LAB-RULES, SESSION-PROTOCOL, `lab.py`); A09 development rounds and the first locked test (passed, made-up data only); A10 rounds on frogs | Continued into loop 1 |
| 1 | 02:35 (stop by about 08:35) | Owner away about 5 to 6 hours, studying; unattended loop | [loop-plan-2026-12-22.md](loop-plan-2026-12-22.md) | T1 to T7: survey 11 (closure), A10 round 11 and 12, A11 draft, trade data scouted (nothing downloaded) | T1 to T7 done by 03:25; T8 not started; replaced by loop 2 after survey 12 |
| 2 | about 03:55 | Rebuild after survey 12 (Kimes) | [loop-plan-2-2026-12-22.md](loop-plan-2-2026-12-22.md) | V1 to V7: level spectrum, peeling, growth curve, detection limit (Kaggle `levels-dev-limit`) | V1 to V7 done or moved by 04:04. **Owner's correction:** predictions were written but no research per component, giving LAB-RULES §1b |
| 3 | 04:22 | Research first, implement, validate (the new §1b) | [loop-plan-3-2026-12-22.md](loop-plan-3-2026-12-22.md) | R0 to R5 on component C8 (what counts as a level), cards C7, C8, C8b, C8c, C1, C4 | Closed 04:45, all tasks done |
| 4 | about 04:45 | Is it the data or our pipeline? Then new data | [loop-plan-4-2026-12-22.md](loop-plan-4-2026-12-22.md) | Q1 published methods against ours; Q2 copula luck model; **Q2b system v1** (owner 05:00: "make the system work somehow; documentation is everything"); Q4, Q5 system v1.1 | Q3 (mammal traits) paused: no confirmed licence. Became loop 5 |
| 5, the experiment loop | 05:25 (first experiment X1 at 05:29) | Owner: "dude do anything all from the documentation document what u did just try to make the system work … documentation is everything" | [experiment-log-loop5.md](experiment-log-loop5.md); one [ledger row per experiment](Results-Ledger.md#loop-5-one-row-per-experiment-written-2026-12-22-from-1237-one-by-one-from-the-log) | X1 to X76 by 09:21: system v1.3, labels, scales, real panel, transfer across branches. The laptop slept 08:12 to 09:20 | Paused when the laptop slept |
| 5, continued | 09:30 | "continue the loop"; 10:58: run all day, my choice of branch, until told to stop | same log | X77 to X98: fresh sets, transfer as evidence, IGP, luck models, spectral baseline, mixture test | X98 stopped at 13:39 by the owner; waiting on targets |
| 5, research check | 11:00 and 11:10 | Owner: no research recently; research first | cards C9 to C14 | Cards before X86 onward | Rule kept from then on |
| 5, goal-directed | 12:23 | Owner: reach a target against the real benchmark; follow pre-registration and pre-mortem | [survey 13](survey-13-benchmarks-and-targets.md), [audit](compliance-audit-2026-12-22.md) | Benchmark survey; targets T1 to T3 proposed | **Waiting on the owner** for targets and marks |
| 5, target 99% | 13:17 to 13:56 (another session) | Owner: "run our system on the bench mark and then we will keep a target"; 13:22: "lets target 99%" | [loop-plan-5-target-2026-12-22.md](loop-plan-5-target-2026-12-22.md), A12 | Target T1 at 99% of sets solved without k; A12 pre-registered, cards C15, C16 | A12 sent 19:24 |
| 5, documentation | 12:31, 12:37, 12:58, 13:05, 13:08 | Owner: document everything; one row per experiment; update research docs; handoff; all docs for a new session; this page | [decisions log](decisions-log.md), [notebook](Lab-Notebook.md) | 103 ledger rows; results written back into C9 to C14; entry docs updated | Done 13:10 |
| 5, aimed at the target | 13:11 | Owner: run on the benchmark, then keep a target; same research-first loop; classify errors and trace them to components; keep all previous plans | [loop plan 5](loop-plan-5-target-2026-12-22.md) | A12 baseline on 32 development sets, then one component per turn | **Running** |

## How the loop runs in this tool (Claude Code)
- The owner types `/loop <prompt>` with no interval, so the session paces itself.
- After each step the session schedules its next wake-up (`ScheduleWakeup`) with the **same prompt**, shorter when a Kaggle run is about to finish, longer when waiting.
- The loop lives only inside the chat session. **Closing the session stops it.** A new session must be started again with `/loop` and the prompt below.
- `kaggle_run.py` **cannot cancel** a Kaggle run: the public API gives no run-session id for a notebook name (13:39); with the notebook id it answers 403, permission denied (14:11). To stop one, the owner uses the Kaggle web page, or the session uses it through the Chrome extension when connected. So time a stand-in first and size every run before sending it.
- Heavy runs go to Kaggle, one at a time; the loop checks them with `code/kaggle_run.py status <name>` and fetches with `code/kaggle_run.py fetch <name> loop5`.

### The current loop prompt (as given at the last firing, 2026-12-22)
```
Abstractions experiment loop 5, continued at the owner's word ("continue the loop", 09:30; at 10:58 they asked for it to run all day, with my choice of branch, until they say stop). Work in D:\College\Year 2\Term 2\Sociality News Archive\Abstractions. Read docs/experiment-log-loop5.md, take the next open idea (or invent a new one), try it as a variant of code/system/levels_v1.py, score it on the real panel AND the made-up controls, and document every attempt, kept or rejected, in the log. RESEARCH FIRST: any new mechanism gets a literature check and a card in docs/component-research/ before it is built (C14 is the latest). Development only, no locks, no bird data, no subagents, no git, check licences before downloads, heavy runs on Kaggle (one at a time), local runs about a minute in parallel parts, clock times from date. In progress: X98 on Kaggle (levels-dev-outpanel3, sent 12:22): check `code/kaggle_run.py status levels-dev-outpanel3`; when complete, fetch into results/loop5, judge AD1-AD3 from the log, log it, update the ledger, handoff §0, then run lab.py check. Update handoff §0 and run code/lab.py check after each experiment.
```
**To restart in a new session:** first do the SESSION-PROTOCOL start steps, then edit the "In progress" sentence to match [handoff section 0](../handoff.md), then type `/loop` followed by the prompt. Since 12:23 add: "goal-directed: work towards the targets the owner picked in survey 13; every experiment gets a PREREGISTRATION.md with a pre-mortem; one ledger row each; write results back into the research card."

## Every step of a loop (the checklist)
The full list is in [SESSION-PROTOCOL.md](../SESSION-PROTOCOL.md), "After every experiment". In short: research card, then predictions with a pre-mortem, then run, then log, its own ledger row, the card's results table, SYSTEM.md if code changed, hypotheses, ideas and the component map, the decisions log and notebook, handoff section 0, and `lab.py check`.

## The loop now running: EX (from 2026-12-22 21:45)
Prompt, rules and state in one file: [LOOP-EX.md](LOOP-EX.md). Log: [experiment-log-ex.md](experiment-log-ex.md). It replaces the loop-5 prompt above.

## Kaggle runs started by the loops
All private, neutral names, development seeds only. Status of each run is in its experiment's entry.

| Kaggle notebook | Loop | Experiment | Recorded in |
|---|---|---|---|
| `levels-dev-limit` | 2 → 3 | V5 / R0, detection limit | loop plan 2, dev-instruments |
| `levels-dev-r2frogs` | 3 | R2 step C, frogs | dev-instruments |
| `levels-dev-animals` | 4 | R6 | dev-instruments |
| `levels-dev-baselines2` | 4 | R7, published methods | dev-instruments |
| `levels-dev-copula` | 4 | Q2, copula luck model | dev-instruments |
| `levels-dev-system1b` | 4 | Q2b, system v1 | loop plan 4, SYSTEM.md |
| `levels-dev-panel` | 5 | X4, 4 more real sets | loop-5 log |
| `levels-dev-x20` | 5 | X20, Zoo and frogs | loop-5 log |
| `levels-dev-penguins3` | 5 | X31, penguins by sex and island | loop-5 log |
| `levels-dev-har`, `-har2`, `-har3`, `-har4`, `-har5` | 5 | X34, X37, X52, X64, X79 | loop-5 log |
| `levels-dev-news20`, `-news20b`, `-news20c` | 5 | X42, X56, X57 | loop-5 log |
| `levels-dev-bean` | 5 | X76, Dry Bean | loop-5 log |
| `levels-dev-outpanel`, `-outpanel2` | 5 | X77, X80, four fresh sets | loop-5 log |
| `levels-dev-dsa`, `-dsadiag`, `-dsa2` | 5 | X81 (invalid), X82, X81b | loop-5 log |
| `levels-dev-gas` | 5 | X83 (X84 to X86 on the same data) | loop-5 log |
| `levels-dev-igp` | 5 | X87 | loop-5 log |
| `levels-dev-battery` | 5, target T1 | A12, v1.3 on the 32 development sets of the battery | A12 README; sent 19:24, **complete: 2 of 32** |
| `levels-dev-ex1` | EX | EX1, judges choosing between three methods | EX log; sent 21:44, **complete** (28.5 min) |
| `levels-dev-ex2` | EX | EX2, Lumbermark's tree with k chosen without labels | EX log; sent 22:20, **complete** (3.4 min) |
| `levels-dev-ex3` | EX | EX3, a luck cut-off on each split | EX log; sent 22:41, **complete** (6.7 min) |
| `levels-dev-ex4` | EX | EX4, levels on the new tree (made-up data) | EX log; sent 23:02, **complete** (19 min) |
| `levels-dev-ex5` | EX | EX5, each side of a split against its own ground | EX log; sent 23:38, **complete** (11.5 min) |
| `levels-dev-ex6` | EX | EX6, merging answers (evidence accumulation) | EX log; sent 12-23 00:04, **complete** (11 min) |
| `levels-dev-ex7` | EX | EX7, levels from two trees that must agree (made-up data) | EX log; sent 12-23 00:26, **complete** (10 min) |
| `levels-dev-ex9` | EX | EX9, the coarsest level as the single answer (new thick shapes, 9 real sets) | EX log; sent 12-23 01:19, **complete** (20 min) |
| `levels-dev-ex10` | EX | EX10, AuToMATo on the 32 sets, empty data and thick shapes | EX log; sent 12-23 01:48, **complete** (26 min) |
| `levels-dev-ex11` | rebuild | EX11, a judge that learns | EX log; done 12-23 06:22 after 145 min, not adopted |
| `levels-dev-ex12-small` | rebuild | EX12, small pass: two published transformers | EX log; sent 12-23 06:31, done; TabK ran, TabClustPFN failed on an R import |
| `levels-dev-ex12-small2` | rebuild | EX12, small pass again, R import replaced | EX log; sent 12-23 06:42, done, both models ran |
| `levels-dev-ex12` | rebuild | EX12, full pass | EX log; done after 42 min, not adopted; sent 12-23 06:54, expected 55 to 120 min |
| `levels-dev-ex13` | rebuild | EX13, cut fine then join | EX log; done after 86 min, not adopted; sent 12-23 07:43, expected 45 to 70 min |
| `levels-dev-ex14` | rebuild | EX14, the learned judge, round 2 | EX log; done after 153 min, not adopted; sent 12-23 09:33, expected 2 to 3.5 h |
| `levels-dev-ex15` | rebuild | EX15, first "one or several?", then the judge | EX log; done after 145 min, not adopted; sent 12-23 13:50, expected 2.5 to 3.5 h |
| `levels-dev-ex16` | rebuild | EX16, practice on made-up tables | EX log; done after 194 min, not adopted; sent 12-23 16:28, expected 2 to 3 h |
| `levels-dev-look58` | rebuild | Simple picking rules from papers, 300 fresh made-up sets (a look, not an experiment) | card C36, 6d; sent 12-23 18:33, seed 7781, expected 15 to 25 min; **done, fetched 20:59, 142 min: no simple rule beats the judge** |
| `levels-dev-look59` | rebuild | Idea I59: expected agreement instead of the top score, 450 fresh made-up sets (a look, not an experiment) | card C36, 6g; sent 12-23 20:18, seed 7782, expected 50 to 90 min; **done after 121 min, fetched 22:20, no gain** |
| `levels-dev-ex17-a`, `levels-dev-ex17-b` | rebuild | EX17, small test: old, new and blank judge on the same sets, 450 sets in each notebook | log, EX17; sent 12-23 20:44, blocks 0 and 1, scale .2, expected 35 to 60 min each; **done, 63 and 70 min at most, fetched 21:47 and 21:54** |
| `levels-dev-ex18-m0`, `levels-dev-ex18-m1` | rebuild | EX18, measuring: step C on 900 known sets, all measures on 240 new sets | log, EX18; sent 12-23 22:40, seed 8903, expected 20 to 45 min; **done, 21 and about 30 min, 1,140 sets, no errors** |
| `levels-dev-ex18-j0`, `levels-dev-ex18-j1` | rebuild | EX18, judging: seven judges, shapes and tables + drops | log, EX18; sent 12-23 23:15, expected 40 to 80 min; **done, 23 min (j1); fetched 23:44 and 23:49; valid** |
| `levels-dev-ex19` | rebuild | EX19, small test: a number of groups that knows long tails | log, EX19; sent 2026-12-23 23:56, expected 55 to 80 min; **done, 59 min, valid; failed** |
| `levels-dev-look79-try` | rebuild | look79, trial at scale .05: three scalings for category columns | card C42, section 4; sent 2026-12-24 02:06, expected under 20 min; **done, 258 s, no errors, W0 repeats the saved table** |
| `levels-dev-look79` | rebuild | look79 in full: 60 `steps` + 60 new `cat-` sets, three scalings, judge D | card C42, section 4; sent 2026-12-24 02:15, expected 60 to 85 min; **done, 64 min, no errors; W2 chosen** |
| `levels-dev-ex20-try-m`, `-try-j` | rebuild | EX20, trials at scale .05 | done 03:34, clean |
| `levels-dev-ex20-m` | rebuild | EX20, measuring | log, EX20; sent 2026-12-24 03:34, expected 35 to 50 min |
| `levels-dev-ex20-j0`, `levels-dev-ex20-j1` | rebuild | EX20, judging D and DW, three forests | log, EX20; sent 04:10; **done 04:54, valid** |
| `levels-dev-ex21-m0` to `-m4`, then `levels-dev-ex21-j0` to `-j3` | rebuild | EX21, the long run: measuring (5 parts), judging (4 quarters) | log, EX21; sent 2026-12-24 04:55, expected about 60 min, then about 105 min; **done 07:14, valid: 95 min measuring, 36 min judging** |
| `levels-dev-ex22-try-m0` to `-m2`, `-j0` | rebuild | EX22, trials at scale .05 | done 07:27, clean |
| `levels-dev-ex22-m0` to `-m2`, then `-j0`, `-j1` | rebuild | EX22: magnets in judge DW, forests voting together | log, EX22; sent 2026-12-24 07:28, expected 45 to 60 min, then 30 to 45 min; first run failed (seed of unused practice kinds), sent again 08:14 ; **done 09:27, valid** |
| `levels-dev-ex23-try-m0` to `-m2`, `-j0` | rebuild | EX23, trials at scale .05 | done 09:25, clean; strengths up to .32 seen, too strong for a suggestion |
| `levels-dev-ex23-m0` to `-m2`, `-try-j1`, then `-j0`, `-j1` | rebuild | EX23: suggest or force, rebuilt after the review | log, EX23; sent 2026-12-24 09:34, expected 25 to 40 min, then 45 to 70 min |
| `levels-dev-ex23-v0` to `-v2`, `-try-k1` | rebuild | EX23: votes for the number of groups; trial of the changed judging | log, EX23, plan changed with the owner; sent 2026-12-24 09:46, expected 15 to 30 min; **done 10:07, clean; judging `-j0`, `-j1` sent 10:07, done 10:52, valid** |
| `levels-dev-ex24-try-m0` to `-m4`, `-try-j1`, `-try-j3` | rebuild | EX24, trials at scale .05 | done 11:45, clean |
| `levels-dev-ex24-m0` to `-m4`, then `-j0` to `-j3` | rebuild | EX24: the entropy ladder as the only hint | log, EX24; sent 2026-12-24 11:47, expected 60 to 95 min, then 110 to 150 min; **done 14:40, valid, passed** |
| `levels-dev-ex25-try-m0`, `-try-m1`, `-try-j`, then `-m0`, `-m1`, `-j` | rebuild | EX25: our judge on 54 life-like tables (ClusBench half A) | log, EX25; trials 14:52, full measuring sent 2026-12-24 14:55, expected 10 to 20 min, judging 30 to 40 min; **done 15:28, valid: level with k-means** |
| `levels-dev-ex26-try-news`, `-try-same`, then `-news`, `-same` | one test for the owner | EX26: the system on Sociality news | log, EX26; trials 16:05, full sent 2026-12-24 16:09; **done, read 17:25, valid** |
| `levels-dev-look80-try`, then `levels-dev-look80` | one test for the owner | look80: facts as extra ways to group news | card C45, section 4; trial sent 2026-12-24 16:29; trial clean, full sent 17:25, expected 45 to 90 min; **done, read 18:19: not shown** |
| `levels-dev-look81-try`, then `levels-dev-look81` | news loop | look81: recipe from headline and excerpt alone | card C45, section 6; trial sent 2026-12-24 18:19; **done, read 18:30: bar missed** |
| cloud server, `~/sociality-text/read_pages.py` (once, not a service) | news loop | text features of 317 fresh articles | sent 2026-12-24 18:38, **done 19:16, 313 of 317 read**; fetch `text.db` with `code/reader/server.sh` into `results/news-text/` |
| `levels-dev-ex27-try`, then `levels-dev-ex27` | news loop | EX27: the clean test on fresh news | log, EX27; **done 19:18, valid, better than the live app** |
| `levels-dev-look82` | news loop | look82: pair rule from public headlines | card C46; sent 2026-12-24 19:21, expected under 15 min; **done, read 19:22: bar missed** |
| `levels-dev-glove` | news loop | a small file of public word vectors, no data of ours | card C47; sent 2026-12-24 19:34; still loading after 35 min, not needed any more (cannot be cancelled) |
| `levels-dev-glove2`, `levels-dev-look83` | news loop | the word file from a smaller copy; look83: meaning from word vectors | card C47; **done, read 20:12: no gain** |
| `levels-dev-look84-try`, then `levels-dev-look84` | news loop | look84: eight published ways to form groups | card C48; sent 2026-12-24 19:38; version 1 stopped at its self-check, version 2 **read 19:42: none better** |
| `levels-dev-look85` | news loop | look85: eight published ways to compare articles | card C49; sent 2026-12-24 19:44; **done, read 19:45: none passes** |
| `levels-dev-look86` | news loop | look86: which part made the gain; the recipe on HLGD | card C50; sent 2026-12-24 21:05; **done, read 21:10** |
| `levels-dev-gvc-look`, `-gvc-try`, `levels-dev-gvc` | news loop | EX28: shape of the corpus; made-up trial; the recipe on the Gun Violence Corpus, once | log, EX28; sent 2026-12-24 21:23; **done, read 21:25: not passed** |
| `levels-dev-look87` | news loop | look87: the surprise clue from HBCL | card C52; sent 2026-12-24 21:44; **done, read 21:45: no gain** |
| `levels-dev-look88`, `levels-dev-gvc-slow` | news loop | look88: news memory from Bay's lab; power-law forgetting on the Gun Violence Corpus | card C53; sent 2026-12-24 21:58; **done, read 21:59: not passed; slow forgetting is a lead** |
| `levels-dev-look89`, `levels-dev-gvc-memory` | news loop | look89: three memory blocks on our news and on the Gun Violence Corpus | card C53; sent 2026-12-24 22:06; **done, read 22:08: no gain** |
| `levels-dev-look90` | news loop | look90: same information in other words | card C54; sent 2026-12-24 22:19; **done, read 22:20: not shown** |
| `levels-dev-look89` and `levels-dev-look90`, version 2 each (Kaggle allowed no new notebooks) | news loop | look91: navigating the space, events in our news, levels in HLGD | card C55; sent 2026-12-24 22:33; **both done, read 2026-12-25 00:04: navigation fails; story level found by the control** |
| `levels-dev-look88`, version 2 | news loop | look92: word-by-word matching; entropy ladder on likenesses | card C56; sent 2026-12-24 23:01; **done, read 23:03: level with the recipe** |
| `levels-dev-look88`, version 3 | news loop | look93: gradient descent on the likenesses | card C56; sent 2026-12-24 23:09; **done, read 23:36: pull and push level, no resting places** |
| `levels-dev-look88`, version 4 | news loop | look95: likeness as a profile | card C57; sent 2026-12-24 23:43; **done, read 23:44: .647, not shown** |
| `levels-dev-look88`, version 5 | news loop | look94: levels test, rung by rung | `Abstractor/docs/PLAN-LEVELS-1.md`; sent 2026-12-24 23:56; **done, read 00:00: not passed** |
| `levels-dev-look88`, version 6 | news loop | look97: the recursion, stories in our news | card C58; the owner said yes to this one run; sent 2026-12-25 00:26; expected 5 to 20 minutes; **done in 73 s, read 2026-12-25 00:29: not passed** |
| `levels-dev-look88`, version 7 | news loop | look98: zooming in, taken apart into 12 questions | card C59; owner: "build multiple experiments"; sent 2026-12-25 00:58; expected 5 to 25 minutes; **done in 4 minutes, read 2026-12-25 01:04: zooming passed, weights not** |
| `levels-dev-look88`, version 8 | news loop | look100: text and first sentences; old tools one by one; closure and bits | card C61; the owner said yes; sent 2026-12-25 01:36; expected 3 to 15 minutes; **done in 19 s, read 2026-12-25 01:39: passed** |
| `levels-dev-look88`, version 9 | news loop | look101: the suggestion system | card C63; the owner: "try again"; sent 2026-12-25 01:48; expected 2 to 10 minutes; **done in 2 minutes, read 2026-12-25 01:51: not passed** |
| `levels-dev-look88`, version 10 | news loop | look102: a judge of groups, learned; body map; four sets, each left out once | card C65; sent 2026-12-25 02:41; expected 5 to 30 minutes; **done in 1 minute, read 2026-12-25 02:44: failed** |
| `levels-dev-look88`, version 11 | news loop | look103: adjust the space on three sets, check on the fourth | card C66; sent 2026-12-25 02:45; expected 10 to 40 minutes; **done in 3 minutes, read 2026-12-25 02:49: equal weights go on** |
| `levels-dev-look88`, version 12 | news loop | **EX30, the clean test, once** | cards C64, C66; sent 2026-12-25 03:25; expected 1 to 5 minutes; **done, read once 2026-12-25 03:27: not passed** |
| `levels-dev-real-look`, versions 1 to 4 | news loop | does the public news load on Kaggle: counts and field names only | card C73; owner: "yes download both and run the two tests"; 2026-12-25 09:40 to 09:50; versions 1 to 3 failed or found the authors' server broken; **version 4: both load** |
| `levels-dev-ex32-try`, version 1 | news loop | EX32, small trial on articles set apart | card C73; 2026-12-25 10:01; clean, 1 minute, control at chance; scores not used |
| `levels-dev-ex32`, version 1 | news loop | **EX32, attention on 32 subjects, the one real run** | card C73, owner's yes; code fingerprint 954773be199c71ee; sent 2026-12-25 10:01; expected 20 to 60 minutes; **done in 35 minutes, read 2026-12-25 10:37: not passed** |
| `levels-dev-ex31-try`, version 1 | news loop | EX31, trial on the learning part only | card C73; sent about 10:16; clean, 3 minutes, read 2026-12-25 10:21; the list of cuts ends too high; real run on hold |
| `levels-dev-tables`, version 1 | news loop | what Wikipedia2Vec and word2vec know: fixed public names, no news | card C74; owner: "lets use some pre trained components dude"; sent 2026-12-25 10:29; expected 10 to 25 minutes; **done in 9 minutes, read 2026-12-25 10:41** |
| `levels-dev-ex33`, version 1 | news loop | **EX33, our frozen system on the Tokyo Olympics news, sorted by people, once** | card C76, owner: "run this on kaggle"; code fingerprint 554f4c07e7f43a3b; sent 2026-12-25 11:22; expected 2 to 10 minutes; **done in 35 seconds, read 2026-12-25 11:24: PASSED** |
| `levels-dev-ex34-try`, version 1 | news loop | EX34, trial on the learning part only | card C77; 2026-12-25 11:56; clean, 22 seconds; nothing changed after it |
| `levels-dev-ex34`, version 1 | news loop | **EX34, the last test: our system on the Miranda news stream, once** | card C77, owner: "lets test last time"; code fingerprint 204f656d23d85549; sent 2026-12-25 11:56; expected 2 to 15 minutes; **done in 123 seconds, read 2026-12-25 12:00** |
| `levels-dev-ex35-load`, versions 1 and 2 | owner, one last time | do the five kinds of data load, sizes only | card C78; version 1 showed wrong movement labels (wrong file), repaired; clean |
| `levels-dev-ex35`, version 1 | owner, one last time | **EX35, one machine and five translators, once** | card C78; code fingerprint f9e7ad05ef75f2bb; sent 2026-12-25 12:41; expected 10 to 60 minutes; **done in 11 minutes, read 2026-12-25 12:54: G1, G2 passed, G3 not** |
| `levels-dev-ex36`, version 1 | the owner: easy, medium, hard | **EX36, the ladder, once** | card C79; code fingerprint cb845621e4f369fb; sent 2026-12-25 13:10; expected 3 to 15 minutes; **done, read 2026-12-25 13:27** |
| `levels-dev-ex37`, version 1 | repair of a fault | **EX37, luck dealt from the raw pieces, old against new, once** | card C80; code fingerprint 94661bccabd55224; sent 2026-12-25 13:17; expected 10 to 40 minutes; **done, read 2026-12-25 13:27** |
| `levels-dev-luck-practice`, version 1 | owner: "lets fix the luck test first" | five variants of the luck test on practice data | card C81; sent about 13:40; expected 5 to 45 minutes; **done, read 2026-12-25 14:19: by its rule OLD stays** |
| `levels-dev-ex38`, version 1 | owner: "fix the luck test and test it on kaggle" | **EX38, less strict luck against old, fresh data, once** | card C81, four marks; code fingerprint f3d0b70f22b8b094; sent 2026-12-25 14:19; expected 20 to 90 minutes; **done, read 2026-12-25 14:38: N4 not passed** |
| `levels-dev-look111`, version 1 | owner: "get that experiment ... see if it fits" | bundles inside five events, word numbers only | card C82; **done, read 2026-12-25 14:51** |
| `levels-dev-look112`, version 3 | owner: "yes build the trial on trump eisenkot and run it on kaggle" | known, changed, new | card C83; versions 1 and 2 cut sentences wrongly, never read; **done 2026-12-25 15:20**, K1 waits for the owner |
| `levels-dev-look113`, version 2 | owner: "yes run it on 3 new events with a fresh judge" | known or new, line .30 | card C83; **done 2026-12-25 15:47: M1, M2 not passed** |
| `levels-dev-look114`, `levels-dev-look114b` | owner: "yes try this in kaggle but after this review", "yes add version 3 and run all three" | development of C84 on used events | **done 2026-12-25 16:10** |
| `levels-dev-look114c`, `levels-dev-look115` | owner: "yea lets make this possible and the timeline" | larger attention steps; the one test | **done 2026-12-25 16:23: S1 passed** |
| `levels-dev-ex39`, `levels-dev-ex39b` | owner: "recursive ladder can somehow find more inner classes we can test this" | card C90 | **done 2026-12-25 18:36: not passed** |
| `levels-dev-ex40` (name reserved) | owner: "initialise the research first loop and lets start by adoption the system" | EX40, card C92, [LOOP-PREDICT](LOOP-PREDICT.md) | **dropped by the owner, full run never sent.** Trial `levels-dev-ex40-try` (scale .05) done 2026-12-27 12:35, 110 s |
| `levels-dev-ex41` (name reserved) | owner: "Drop it, new plan" | EX41, card C93 | **full run done 2026-12-27 13:12, 26 min: not passed** Trial `levels-dev-ex41-try` (scale .05) done 2026-12-27 12:42, 72 s |
| `levels-dev-ex42` (name reserved) | owner: "Yes, write the code" | EX42, card C96 | **dropped, full run never sent.** Trial `levels-dev-ex42-try` done 2026-12-27 13:21, 24 s |
| `levels-dev-ex43-try` (14:06, scale .05); `levels-dev-ex43` (name reserved) | owner: "do the research and continue the implementation" | EX43, card C97 | trial done 2026-12-27 14:07, 29 s, no faults; full run sent 14:08 after the owner's yes, read 14:19: **not passed**, 3 of 4 marks |
| `levels-dev-look43` (2026-12-27) | owner: "Yes, find out" | look43, card C99 | done, read 14:25; no marks |
| `levels-dev-ex44-try` (scale .05); `levels-dev-ex44` (name reserved) | owner: "Yes, send trial" | EX44, card C99 | trial done 2026-12-27, 41 s, no faults; full run sent 14:30 after the owner's yes, read 14:44: **passed**, 4 of 4 marks |
| `levels-dev-ex45-try`, `levels-dev-ex45` (names reserved) | owner: "Real movement data" | EX45, card C100 | trial done 2026-12-27 14:51, 49 s, no faults; full run sent 14:51, read 14:56: **not passed**, 3 of 4 marks |
| `levels-dev-ex46-try`, `levels-dev-ex46` (names reserved) | owner: "Yes, plan it" | EX46, card C101 | trial done 2026-12-27 15:02, 63 s, no faults; full run sent 15:05 after the owner's yes, read 15:31: **passed**, 4 of 4 marks |
| `levels-dev-look46` (2026-12-27) | owner: "Time data first" | look46, card C103 | done, read 15:43; no marks |
| `levels-dev-ex48-try`, `levels-dev-ex48` (names reserved) | the same | EX48, card C103 | trial done 2026-12-27 15:55, 83 s, no faults; full run sent 15:55 after the owner's yes, read 16:23: **passed**, 4 of 4 marks |
| `levels-dev-ex49-try`, `levels-dev-ex49` (names reserved) | owner: "Yes, plan it" (new people) | EX49, card C106: a blind spot found while planning | trial done 16:38, 98 s, no faults, no gain; **dropped by the owner** |
| `levels-dev-ex50-try`, `levels-dev-ex50` (names reserved) | the same | EX50, card C105: 40 new people, needs internet | **not sent**; after EX49 |
| `levels-dev-ex47` (name reserved) | owner: "take that and change the main part of system with ours" | EX47, card C102 | sent 15:33, read 15:34: **not passed**, 2 of 4 marks |
| `levels-dev-ex51` | owner: "Yes, run it" | EX51, card C107 | sent 17:35, read 17:44: **not passed**, 2 of 5 marks |
| `levels-dev-ex52` | owner: "Yes, run it" | EX52, card C108 | sent 18:25, read 18:46: **not passed**, 3 of 5 marks |
| cloud server, `~/sociality-text/read_pages.py list3.json text3.db` (once) | news loop | text features of all new English articles, every paper that allows it, not only Telangana (the owner) | started 2026-12-25 01:58; about 2,090 pages, 16 sites at once; expected 60 to 90 minutes; fetch into `results/news-server/`; articles themselves already there (`articles-2026-12-24.json`, 3,979); **stopped at 02:39 for lack of memory with 1,266 texts; started again 2026-12-25 02:41 with 7 sites at once**; **finished 03:23, 1,940 texts** |
| cloud server, `~/sociality-text/read_pages.py list2.json text2.db` (once) | news loop | text features of the 166 new articles, 134 allowed | the owner said yes; started 2026-12-25 about 01:33; expected 15 to 20 minutes; fetch into `results/news-text2/`; **done, fetched 2026-12-25 01:48** |
| `levels-dev-ex21-try-m0`, `-m3`, `-j3`, `-m4`, `-r3` | rebuild | EX21, trials at scale .05 (measuring, judging, then again with the real sets) | **all done by 04:04, clean** |
| `levels-dev-look68` | rebuild | Idea I65: weight of a group above its border, 900 known sets (a look) | card C38, section 7; sent 12-23 22:44, expected 45 to 80 min; **done, 55 min of work, fetched 23:45, no gain** |
| `levels-dev-outpanel3` | 5 | X98, deeper tier on fresh sets | loop-5 log; stop asked 13:39, could not be stopped; **finished by itself** (complete at 19:16; ran 2 h 13 min); fetched 19:20, AD3 failed |

## Lessons about running loops (from the audit and the owner's corrections)
| Lesson | Where it came from |
|---|---|
| Research each component before building, not only write predictions | Loop 2 correction, LAB-RULES §1b |
| Re-read LAB-RULES from the file in long loops; rules drift out of context | 12:23 correction, [audit](compliance-audit-2026-12-22.md) |
| Every experiment: predictions with ranges, pass marks, a pre-mortem | 12:23 correction |
| One ledger row per experiment, never a range row | 12:37 correction |
| Write each result back into its research card | 12:58 question, "did u update the research docs?" |
| Check a cause exists in the data before naming it | X84, X96b |
| Three seeds and per-set results before a claim about false groups | X74 |
| A panel result must be checked on fresh sets before it is believed | X77 |
| Stand-in run and library versions before every Kaggle push (rule 7) | X98 breach |
| Time the real sizes before sending (X98 ran 2 h 13 min unseen and could not be cancelled) | X98; A12 timed at 19:23 before sending |
| Another session may be working in the same folder: list files changed since you last looked before acting | 19:22: found A12, C15, C16 and loop plan 5 from another session |

## Starting fresh (2026-12-22 19:45)
The owner plans to start a new session instead of continuing the long, compacted one. Use the opening prompt in [handoff section 0.1](../handoff.md). Do not restart a `/loop` from an old prompt until the new session has read the rule files and `lab.py check` passes; a loop prompt is a pointer to the files, not a replacement for them.

## Rebuild loop (running, added here 2026-12-23 04:24)
Prompt, goal and live state: [LOOP-REBUILD.md](LOOP-REBUILD.md). Started 2026-12-23, runs through 2026-12-25 at the owner's word. A timer wakes the session every 20 minutes; it lives only while that Claude Code session is open. To restart in a new session: `/loop 20m` followed by the line at the top of that file.
