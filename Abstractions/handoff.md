# Handoff: Abstractions, a maths and data science problem

> **Guide.** *What:* State of the research and how to go on. *Use it when* you continue the research. *Watch out:* section 0 first.

For whoever starts this thread: a group member, or an AI session opened in this folder. Written 2026-12-21. You should not need to read the Sociality documents to begin; links are given where detail lives.

---

## 0. Resume here (rewritten in full 2026-12-22 19:45 for a fresh session)
*Older copies of this section are kept in [docs/handoff-section0-archive-2026-12-22.md](docs/handoff-section0-archive-2026-12-22.md). Nothing below depends on a chat; every claim points to a file.*

### 0.0 Newest state (2026-12-27 17:03), before everything below
**19:11: the owner closed the phase. Nothing runs, nothing is half done.** Summary for everything: [Phase-2-closed](../documentation/Phase-2-closed.md). Read [docs/LOOP-PREDICT.md](docs/LOOP-PREDICT.md), STATE.
- **The ladder:** one equation, `decomposability = (differentiation - integration) / boundary cost`; all of it in [docs/LADDER-EQUATIONS.md](docs/LADDER-EQUATIONS.md). Passed on made-up data in time order: EX44, EX46, EX48. On 16 real people 3 of 4 marks (EX45). On news not passed (EX47). EX49 dropped.
- **In the library** since today: `../Abstractor`, version 1.1, `abstract(table, kind="series")`.
- **In Sociality** since today: `../pipeline/process/why.py`, "What ties it together"; it changes no story. On the laptop and in Atlas.
- **Ready, not sent:** EX50, 40 new people and a hidden Markov model as rival ([C105](docs/component-research/C105-new-people-and-the-real-rival.md)); marks V1 to V4 need the owner's yes.
- **Newest finding, 17:23:** small events are torn too, not by the time rule ([results/torn](results/torn/README.md)); many torn articles sit in a wrong story, because a join is never taken back. **EX51** (pull them back, [C107](docs/component-research/C107-pull-stray-articles-back.md)) **not passed**, 2 of 5: headline words cannot decide. **EX52 is planned** ([C108](docs/component-research/C108-more-than-the-headline.md)): opening sentences, missing in the app since 2026-12-23. **Not passed**, 3 of 5. **The lead:** openings in all three comparisons (I166), F1 +.14 on both sets, described only; to be confirmed on the other half of the news stream. Waits for the owner. Nothing runs.
- **Known weakness:** bursts, 36 of 40 ([idea book](docs/IDEA-BOOK.md) S9).
- **Every idea,** the owner's and ours: [docs/IDEA-BOOK.md](docs/IDEA-BOOK.md). A new one goes in the same hour.
Older loops named below do not run.

### 0.1 Start a new session like this
The owner opens Claude Code **in this folder** (`Abstractions`) and says:

> Read CLAUDE.md, SESSION-PROTOCOL.md, LAB-RULES.md (all of it, §13 first) and handoff.md section 0 from disk. Run `code/lab.py check`. Then tell me in a few lines where we stand and what you will do next. Do not start an experiment until the check passes.

The session then does exactly that and waits for the owner's word before new work.

### 0.2 Who, what, why (read this if you know nothing)
- **The owner** is a second-year student; this is their maths and data science project, a branch of their Sociality news project. They decide pass marks, what is kept, and anything that costs or installs. They want to understand each step. **Exams 2026-12-28 to 2027-01-02**: they study while the lab runs, so the records must let them catch up without asking.
- **The question:** find levels of abstraction (groups inside groups) in data automatically, keep a level only if it beats a named luck model, and check whether the same levels hold across branches of the data (agreed 2026-12-22; [research-plan.md](docs/research-plan.md)).
- **How we work** ([LAB-RULES.md](LAB-RULES.md)): research first (a card for every component, rule 1b) → predictions with a pre-mortem → build → validate on everything → trace each error to a component → records. Development data chooses; held-out data reports once, after a lock.
- **The deal:** freedom to try anything, **on one condition: everything is documented, at once**. On 2026-12-22 this was broken (about 70 experiments recorded late, components built without research, an unstoppable Kaggle run) and it cost the owner a day before exams. LAB-RULES §13 and `lab.py check` now enforce it.

### 0.3 What exists
| Thing | Where | State |
|---|---|---|
| The level finder, **system v1.3** | `code/system/levels_v1.py` (`find_levels`); described in [SYSTEM.md](docs/SYSTEM.md) | Ward tree + Kimes-style luck test (Gaussian with the node's eigenvalues) in the node's directions and all features, Meinshausen bar. Labels: island, replicated, agrees; evidence 0 to 3. `transfer()` carries levels to another branch |
| A09: levels in made-up nested data | [experiments/A09-zoom-only](experiments/A09-zoom-only/README.md) | **Passed** 2026-12-21 (the only locked test so far) |
| Loop 5: 103 experiments on v1.3 (X1 to X98) | [log](docs/experiment-log-loop5.md) (summary page at the top), [one row each](experiments/README.md#loop-5-experiments-one-row-each-added-2026-12-22-1930), [ledger](docs/Results-Ledger.md#loop-5-one-row-per-experiment-written-2026-12-22-from-1237-one-by-one-from-the-log) | Done; development only |
| Research cards C1 to C38 | [docs/component-research/](docs/component-research/README.md) | C17 to C26 belong to the EX loop. Each ends with what its experiments showed |
| Benchmark survey and the target | [survey 13](docs/survey-13-benchmarks-and-targets.md), [loop plan 5](docs/loop-plan-5-target-2026-12-22.md) | Target T1 set |
| A12: v1.3 on the benchmark | [experiments/A12-benchmark-battery](experiments/A12-benchmark-battery/README.md) | **Done: 2 of 32 solved**, HDBSCAN 14 (see 0.5) |

**Best figures so far (all development, nothing locked; [SYSTEM.md, "Where v1.3 stands"](docs/SYSTEM.md)):**
- 9 real sets, seed 8101: 11 of 43 classes, 8 false groups; over 3 seeds 34/129, 23 false. The best published method not told k is about level on classes with more false groups.
- 4 fresh sets: 5 of 54 classes, 38 false. **The panel results did not carry over** (E37).
- Across branches: 0 of 64 false groups carried by mutual transfer (95% CI 0 to 6%); 42% of real DSA groups carried. The core question works in development.
- Main limit: the tree stops early because the luck test lacks power on overlapping, elongated classes (E35); a stronger test breaks calibration unless the luck model changes too (E36).

### 0.4 The target
**T1, set by the owner at 13:22, before any score: 99% of the Gagolewski battery solved (adjusted Rand ≥ .95) without being told the number of groups.** Their words: "lets target 99% i know its hard dead hard but still lets try". For scale: Genie, *told* k, solves 57%; the best method per set, chosen with the labels, 87%. The mark never moves after a result. The battery (github.com/gagolews/clustering-data-v1 v1.1.0, AGPL-3, research use) is split: **32 development sets; 29 held out, never loaded until one locked run** after the owner sets the marks.

### 0.5 Where we are (updated 2026-12-23 21:17)
**Read first: [docs/LOOP-REBUILD.md](docs/LOOP-REBUILD.md), STATE.** The rebuild loop is running; EX1 to EX17 are closed.
- **2026-12-23 21:55: EX17 closed** (small test, +.015 against shuffled columns, +.004 to +.027; no full run). look59 read 22:20, no gain. **EX18 small test read 23:49: tables .536 to .675, shapes -.003, single long-tailed groups harmed.** look69 found a repair; **EX19 failed (read 2026-12-24 01:01, .785 to .768), repair dropped. EX20 (new plan, agreed by the owner) read 04:54: .763 to .803, category columns left out (card C42). EX21, the long run, read 07:14: fresh made-up .802, 32 sets .776, nine real sets .733 plain accuracy (AR .592): goal missed on all three.** Entropy ladder: card C40. **2026-12-24 00:35:** the owner's ideas tested, card C39: columns (small new part, candidate), heat (no gain).
- **2026-12-23 21:00: look58:** none of 18 simple picking rules beats the learned judge (card C36, 6d).
- **2026-12-23 20:56:** the judge's choice costs two to three times as much as missing answers; about 60% of it is the number of groups ([error-classes](docs/error-classes.md)).
- **2026-12-23 21:12, the owner's rule (LAB-RULES §13G):** full review, then everything learned goes into one new plan, then run. For EX18 that is card [C38](docs/component-research/C38-one-new-plan.md).

**History, night of 2026-12-22 to 23 and after (oldest first below; EX1 to EX10 were the first loop, which has stopped)**

**2026-12-23 14:05:** EX15 is running on Kaggle (sent 13:50). New direction from the owner: choose between methods as HBCL and Bay's lab do, card [C36](docs/component-research/C36-choosing-like-hbcl.md). **14:08:** second deep research done; what comes after EX15 is in `docs/LOOP-REBUILD.md`, "Plan after EX15" (first: practice tables, card [C37](docs/component-research/C37-practice-tables.md)). Live state: `docs/LOOP-REBUILD.md`, STATE.
- **The EX loop has stopped after ten experiments.** Start with [the morning report](docs/morning-report.md). Its rules and last state are in [docs/LOOP-EX.md](docs/LOOP-EX.md); it starts again only at the owner's word.
- A12 is done and recorded: v1.3 solved **2 of 32** development sets, HDBSCAN 14 ([result](experiments/A12-benchmark-battery/README.md)).
- **The owner changed the direction:** no loyalty to one method. Several methods propose groups, and a judge without labels picks. v1.3 is the old baseline.
- **EX1 done (22:15):** the best judge solves 16 of 32 against 14 for always HDBSCAN, not a shown gain. 13 sets are solved by no proposer. Groups are found on 30 of 35 empty sets. Next: EX2, more proposers (Genie and Lumbermark trees).
- **EX2 done (22:30):** Lumbermark's tree (our code, card [C18](docs/component-research/C18-lumbermark-without-k.md)) solves 22 of 32 told k, but only 15 when k is chosen without labels; always HDBSCAN 14. Groups found on 35 of 35 empty sets. Tree kept, rules for k not adopted. Next: EX3, the number of groups (branch B, idea I25).
- **EX3 done (22:55):** a luck cut-off on each split (card [C19](docs/component-research/C19-excess-mass-number-of-groups.md)) is poor at the number of groups (9 to 10 of 32) but good at "no groups": 5 false of 35 empty sets, against 30 for HDBSCAN. The pool with this gate solves 15, mean AR .83, and loses none of HDBSCAN's 14. Candidate only; panel not run. Next: EX4, levels (branch H).
- **EX4 done (23:27):** on made-up data the new tree holds all levels of rings and bars (80 of 80 sets, Ward 0 of 80), but A09's rule picks them exactly on only 46% and gives false levels on 32 of 100 empty sets (long tails). Card [C20](docs/component-research/C20-levels-on-the-new-tree.md). Next: EX5, judge a cut by both of its sides (idea I27).
- **EX5 done (23:55):** a split counts only if both sides beat luck on ground of their own local dimension. Alone 13 of 32 (always-HDBSCAN 14), so not adopted. In the pool **17, the highest so far, not shown to be better** (p = .38). False groups 5 of 35 against 30. Card [C21](docs/component-research/C21-each-side-against-its-own-ground.md). Next: EX6, branch D, merging answers.
- **EX6 done (2026-12-23 00:20):** merging answers does not help. 200 k-means runs merged solve 11 of 32; in the pool they lower 17 to 15; the answer most alike to the others gives 16. Not adopted. Best stays EX5's pool, 17 (not shown to beat always-HDBSCAN, 14). Card [C22](docs/component-research/C22-merge-the-answers.md). Next: EX7, levels (idea I28).
- **EX7 done (2026-12-23 00:53):** levels from two trees that must agree. Made-up data: 90% exact on known kinds (Ward 68%), 96% with 1,000 points, no false levels on 200 sets of five empty kinds, **but 32% on moons and mixed sets it had never seen**. Not adopted. Card [C23](docs/component-research/C23-levels-from-two-trees.md). Next: EX8, a judge that asks whether anything is left to split (idea I30).
- **EX8 done (2026-12-23 01:11, one error found and repaired since, scores the same):** a judge that rejects answers with something left to split: 14 of 32 against 17 for dunn. **Not adopted; best stays 17** (always-HDBSCAN 14, p = .38). A perfect judge would get 21 with these answers. Card [C24](docs/component-research/C24-is-anything-left-to-split.md). Next: EX9, why our splits cut whole long groups (stripes, target, windows).
- **EX9 done (2026-12-23 01:44):** the coarsest level as the single answer: 86% on new long, thick shapes (own-strict 50%, HDBSCAN 96%) but **0 of 20 when one group is far away**. No groups: 30 false of 120, HDBSCAN 120. **Not adopted; best stays 17 of 32.** The 17 that this rule alone gets on the 32 sets is fitted. Card [C25](docs/component-research/C25-which-level-is-the-answer.md). Next: EX10, AuToMATo (arXiv 2408.06958), a published method tested on the same benchmark collection.
- **EX10 done (2026-12-23 02:18):** AuToMATo, a published method (our own version): 11 of 32 alone, nothing new for the pool, but groups in only 1 of 35 and 8 of 72 empty sets (HDBSCAN 30 and 72). **Best stays 17 of 32**, not shown to beat HDBSCAN (14, p = .38). Card [C26](docs/component-research/C26-automato.md). **The loop has stopped after ten experiments; read [the morning report](docs/morning-report.md).**
- **NOW: the news loop, [docs/LOOP-NEWS.md](docs/LOOP-NEWS.md) (rules and STATE).** **THE REBUILD LOOP IS STOPPED (by the owner, 2026-12-24 about 15:20; EX25 closed 15:29). Do not restart it or send experiments unasked.** What follows is history. The owner: sort failures by component, research and rebuild the parts one by one, **do not stop until the average is 85%**. Extended 2026-12-23 04:24: run through 2026-12-25; after 85%, aim at 98%. Rules and live state: [docs/LOOP-REBUILD.md](docs/LOOP-REBUILD.md); failures: [docs/error-classes.md](docs/error-classes.md); all searches: [docs/research-log.md](docs/research-log.md); all branches of the field: [docs/method-map.md](docs/method-map.md). **Measured 2026-12-23 04:04, open for the owner:** classifiers given the labels average AR .794 (plain accuracy .903) on the nine real sets, so the owner agreed at 2026-12-23 04:31 to use plain accuracy .85 there, AR always beside it. Baseline there: k-means with silhouette, accuracy .703, AR .536. Start: mean AR .801 on the 32 sets. **EX11 closed 2026-12-23 06:31, not adopted** (a judge that learns): left-out made-up families .819 (HDBSCAN .619) but rings .579, under the floor of .60; 32 sets .747 (pool .801); 9 real sets plain accuracy .769 with AR .614. Main error: thin shapes cut too fine. **EX12 closed 2026-12-23 07:42, not adopted** (two published transformers: 32 sets .43 and .44, real sets AR .55 and .49). **EX13 closed 2026-12-23 09:30, not adopted** (cut fine, then join: .53 against .64 for HDBSCAN on fresh data). Now: **EX14 running (sent 2026-12-23 09:33, `levels-dev-ex14`)**, round 2 of the judge (number 14, planned and built: `code/ex/ex14.py`); details in STATE of the loop file. **Measured 2026-12-23 08:35: on the 9 real sets even a perfect judge over our answers reaches accuracy .838, below the goal of .85; better proposers are needed there.**
- **2026-12-23 04:00, the owner:** wants a transformer-like model for all kinds of data later ([case study](docs/case-study-deep-learning.md), idea I36), and first the published models run on our sets: **EX12** (TabClustPFN, TabK; card [C28](docs/component-research/C28-two-transformers-taken-apart.md)), plan and `code/ex/ex12.py` written; done, not adopted; Kaggle only.
- **2026-12-23 04:58:** after EX12 comes number 13, our own version of KNOB-SynC (cut fine, then join; card [C31](docs/component-research/C31-cut-fine-then-join.md)): plan with predictions in the log, `code/ex/knob.py` built and self-checked, not run on any test set. 2026-12-23 05:20: a second version (tree over the pieces) looks useful as a proposer for the learned judge, not alone. No one piece size suits all shapes (2026-12-23 06:18, log). Run script `code/ex/ex13.py` ready (2026-12-23 05:36).
- **2026-12-23 10:05: deep research done, plan updated.** Steps and thresholds: [LOOP-REBUILD](docs/LOOP-REBUILD.md), "Plan from the deep research"; reasons: report (`reports/Clustering plan for unknown group number.md`). Waiting for the owner: ClusBench as practice data on Kaggle.
- **2026-12-23 12:21: EX14 closed, not adopted** (rings .592, floor .60). Made-up left-out sets .837; 32 sets .745; real sets plain accuracy .742 with AR .599 (EX11: .819; .747; .769 with .614). Next: plan step 5, why the judge says "one group" too often (error E61); step 2 waits for the owner.
- **2026-12-23 16:27: EX15 closed, not adopted** (two steps .826, EX14's judge .852 on the same made-up sets). Component 1 parked; EX14's judge is the base. Next: EX16, practice tables (card C37), then EX17, choosing (card C36), then EX18, new answers (card C33).
- **2026-12-23 19:52: EX16 closed, not adopted** (practice on made-up tables: unseen tables +.061, shapes -.012 where .01 was allowed). Practice stays on shapes. Next: EX17, choosing, first as a small test in two notebooks (STATE in the loop file).
- **2026-12-23 13:36: EX15 is open** (first "one group or several?", then the judge; card [C35](docs/component-research/C35-one-group-or-several.md)): plan with predictions in the log, `code/ex/ex15.py`, `recount15.py` and two new test families (`worlds2.py`) written; sent to Kaggle 2026-12-23 13:50 as `levels-dev-ex15`, expected 2.5 to 3.5 h.
- Card [C17](docs/component-research/C17-many-methods-one-judge.md) is a first pass; some sources are only search summaries, marked there.

### 0.6 Next steps, in order (rewritten 2026-12-23 21:17)
1. Write, try and time `ex18.py`; the owner has been shown the plan.
2. Fill the waiting rows of card [C38](docs/component-research/C38-one-new-plan.md), write the plan of EX18, show it to the owner, small test first.
3. Then "is this pick right?", the whole system once on all three collections, and the owner's direction (moving through the space: cards C29, C30, idea I41).
4. The 29 held-out sets are run once, locked, only at the owner's word.

### 0.7 Waiting on the owner
- **ClusBench** (public tables) on Kaggle as practice and check data: yes or no ([decisions log](docs/decisions-log.md), C).
- Should this thread get a line in the owner's project index (`COLLEGE.md`)?
- The five points at the end of [the morning report](docs/morning-report.md).
- Marks for T2 (calibration) and T3 (levels across branches); T1 is set.
- Decisions (a) to (i), listed at the end of the "Read this first" page of the [loop-5 log](docs/experiment-log-loop5.md): which meaning of "level", the ring question, crossed against nested, promoting labels to the method, default scale, "survives reasonable changes" as the definition, text soft-score thresholds, the deeper tier (X98 says not as it is), two-tier transfer.
- Installing anything (e.g. Leiden): ask first.

### 0.8 After every experiment: the 7 records, in this order (enforced by `lab.py check` from X99 / A13)
| # | Record |
|---|---|
| 1 | the log entry (or `experiments/A1N/README.md`): result and verdict under the predictions |
| 2 | **its own row** in the [ledger](docs/Results-Ledger.md) (helper `code/records/add_ledger_rows.py`) and in [experiments/README.md](experiments/README.md) |
| 3 | its research card: a row in "What the experiments showed"; the [card index](docs/component-research/README.md) |
| 4 | [SYSTEM.md](docs/SYSTEM.md) and the `levels_v1.py` docstring, if code changed |
| 5 | [Hypotheses](docs/Hypotheses.md), [Ideas queue](docs/Ideas-Queue.md), [Component map](docs/Component-Map.md) errors |
| 6 | [decisions log](docs/decisions-log.md), [notebook](docs/Lab-Notebook.md) |
| 7 | this section 0; then `code/lab.py check` must print "all records agree" |

### 0.9 What went wrong on 2026-12-22, so it is not repeated
| What happened | Why | What now prevents it |
|---|---|---|
| About 70 experiments ran before their records were written; the owner had to ask twice | Records were treated as cleanup for later | LAB-RULES §13B: one experiment closed before the next; `lab.py check` fails on a missing ledger row, index row or card line |
| Components were built without a research card | Research was skipped inside a fast loop | §13A and the check: no card link, no experiment (from X99) |
| Rules and plans were forgotten mid-session | Automatic compaction of a very long chat summarised the context and dropped things (context poisoning) | §13D: re-read the rule files from disk after any compaction; keep sessions short; trust files, not summaries |
| X98 ran 2 h 13 min unseen and could not be stopped | Sent without timing; the API cannot cancel | §13E: time first; split runs that cannot be timed |
| *2026-12-23:* EX16 failed with a known cause, and EX17 still ran as listed; the owner had to point it out | Plans were a queue; results were only written down | LAB-RULES §13G and the check: no plan without "What we learned and what it changes" (from EX18) |
| *2026-12-23:* `Memory.md`, `README.md` and parts of this section were a day old | They were not on the list of records | SESSION-PROTOCOL, record 7 |
| Two sessions worked in the folder at once | The owner opened a second session | SESSION-PROTOCOL start step 4: list changed files before acting |
Details: [compliance audit](docs/compliance-audit-2026-12-22.md), [decisions log](docs/decisions-log.md).

### 0.10 Where every record is
| Record | File |
|---|---|
| Rules (read §13 first) | [LAB-RULES.md](LAB-RULES.md) |
| What a session does at start, during, end | [SESSION-PROTOCOL.md](SESSION-PROTOCOL.md) |
| Short state and decisions | [Memory.md](Memory.md) |
| The system and every option | [docs/SYSTEM.md](docs/SYSTEM.md) |
| Every experiment, one row each | [experiments/README.md](experiments/README.md) |
| Every figure | [docs/Results-Ledger.md](docs/Results-Ledger.md) |
| Research cards | [docs/component-research/README.md](docs/component-research/README.md) |
| Errors traced to components | [docs/Component-Map.md](docs/Component-Map.md) |
| Claims and status; ideas | [docs/Hypotheses.md](docs/Hypotheses.md); [docs/Ideas-Queue.md](docs/Ideas-Queue.md) |
| Decisions; daily notes | [docs/decisions-log.md](docs/decisions-log.md); [docs/Lab-Notebook.md](docs/Lab-Notebook.md) |
| Loops, their prompts, every Kaggle run | [docs/loops.md](docs/loops.md) |
| Surveys 1 to 13 | `docs/survey*.md` (list in [README.md](README.md)) |

**Environment:** Python only `C:\Users\srikr\.venvs\term2\Scripts\python.exe` (statsmodels not installed: use scipy). Kaggle token in `~/.kaggle/access_token`, never printed. Personal laptop: one heavy job, low priority, under 1 GB. No subagents, no git without asking. Clock times from `date`.

## 1. The problem in one sentence
**Given items and noisy evidence about which ones are "the same" at several levels of detail, build one nested hierarchy (a tree) that is consistent across levels, measure how good it is, and find where the data refuses to be a tree.**

## 2. Stated as maths
**Given**
- A set of items X = {x₁, …, xₙ}, each with a time tᵢ.
- For every pair, c similarity clues s(i, j) ∈ [0, 1]ᶜ (in our data: headline, title words, article text, names; c = 4).
- Partial labels at some levels: which pairs are the same copy, the same event, and so on.

**Find**
- A chain of partitions P₁ ≤ P₂ ≤ … ≤ P_L, where "≤" means "every group of the lower one sits inside one group of the upper one".
- Equivalently, an **ultrametric** u(i, j) ∈ {0, 1, …, L}: the lowest level at which i and j share a group. It obeys u(i, k) ≤ max(u(i, j), u(j, k)) (Johnson 1967).
- Equivalently, membership matrices H_l (n × k_l, one 1 per row) with H_{l+1} = H_l · M_l, where each M_l is 0/1 with one 1 per row.

**So that**
1. each level agrees with the labels for that level (pairwise precision, recall, F1);
2. nesting holds, so no group is split by the level above it;
3. anything counted per item can be counted per group by multiplication: totals per group = H_lᵀ v;
4. the items that need two parents (a non-tree structure) are found and counted, not forced.

**Sub-problems** (each is a classic maths/DS question)
| # | Sub-problem | Classic tools |
|---|---|---|
| 1 | **Build**: which linkage, and which distance (including time)? | single / average / complete linkage, Ward; MST + union-find |
| 2 | **Cut**: at what heights do the levels sit? | thresholds; minimum description length; information bottleneck |
| 3 | **Score**: how good is the tree as a whole? | per-level pairwise F1; cophenetic correlation; Dasgupta's tree cost |
| 4 | **Exceptions**: where is it not a tree? | partial orders / DAGs; formal concept analysis (lattices) |
| 5 | **Second axis**: "same kind" (domain, pattern) vs "same thing" (copy, event, story) | taxonomies; type vs instance in ontologies |

Full maths with a worked example: [docs/the-tree.md](docs/the-tree.md).

## 3. Why it is a real problem, not just tidying
- **Kleinberg (2002):** no rule that outputs one flat grouping can have scale invariance, richness and consistency together. So any one threshold per level is fragile.
- **Carlsson & Mémoli (2010):** outputting a whole tree removes that impossibility, and single linkage is then the unique, stable method under their axioms. **But** single linkage *chains*: a≈b≈c joins a and c even when they are far apart. Chaining is exactly the main failure seen in the news data (follow-up reports days apart joined into one event).
- **Open gap:** making time part of the distance so that a stable tree method stops chaining. Nothing in our survey solves this for dated documents.
- Sources and how each was read: [docs/survey.md](docs/survey.md).

## 4. Our instance: Sociality (Telangana news)
| Level | Name | "Same" means | Current method | Status |
|---|---|---|---|---|
| 0 | article | the same report | collected | 4,008 articles |
| 1 | bundle | the same text, copied | 5-word fingerprints; join only if an article matches **every** member (complete linkage); searched only *inside* events | Copy test 009 failed on precision |
| 2 | event | the same happening | four clues + time fading, **average linkage**, cut at similarity 0.30 | Final test on 2026-12-22 |
| 3 | story | events that continue each other | explored only (one average-link tree, the "ladder" study) | No method yet |
| kind | domain / pattern | the same *kind* of happening | not built | Planned |

Already known: on one average-link tree of the 555 labelled articles, the levels come in order (copy pairs join at a median similarity of 0.64, same event 0.38, same story 0.07, same kind 0.03, unrelated 0.02), and 96% of events stay whole in a low cut ([ladder](../documentation/1-ds-math/ladder.md)). Where our work sits on the tree, and where it breaks it: [docs/where-we-are.md](docs/where-we-are.md).

## 5. Data and code you can use (read only)
| What | Where | Notes |
|---|---|---|
| 555 hand-labelled articles in 427 events (event id per URL; split dev 278 / test 277) | `../pipeline/labels/events-2026-12-20.json` | All **already seen**: use for choosing and describing, not for a final test |
| 139 labelled article pairs, 34 of them copies (dev 70 / test 69) | `../pipeline/labels/copies-2026-12-20.json` | Fields `a`, `b`, `same_copy`, `split` |
| All articles | `../data/archive.db` (SQLite) | **Open read-only** (`?mode=ro`): the collector is writing to it |
| Per-article features from earlier studies | `../data/features.db` | Check its tables before relying on it |
| The app's current output (events with bundles inside) | `../data/events.json` | 1,079 events from 4,008 articles; bundles nested inside events by construction |
| Loader: the 555 articles with 4 similarity tables, hours, and story groups | `Lab` in `../pipeline/validate/compare_miranda.py` | Story groups are **computed** (headline similarity + time inside labelled events), not hand-labelled: treat them as weak labels |
| Pair scores with time fading | `../pipeline/process/network.py` (`pair_scores`) | Used by event test 012 |
| A worked tree study | `../pipeline/validate/study_ladder.py` | Builds the average-link tree, cophenetic heights, AUC per level |

Write your own code in `code/` and output in `results/` ([rules](code/README.md)). Never write into `../data/` or `../pipeline/`.

## 6. The news experiments (all drafts: not locked, not run)
| # | Question | Needs | Cost |
|---|---|---|---|
| [A01](experiments/A01-nesting.md) | Do copies of one text stay inside one event? (draft pass: ≤ 5% of copy pairs split) | 009 fingerprints, 012 grouping | Minutes |
| [A02](experiments/A02-tree-likeness.md) | How tree-like is the data? Cophenetic correlation for 4 linkages vs shuffled | `Lab`, SciPy | Minutes |
| [A03](experiments/A03-not-a-tree.md) | How often does an article need two parents? | Two people label 100 seen articles | An hour of labelling |
| [A04](experiments/A04-one-tree-many-cuts.md) | One tree cut at several heights vs a separate method per level | 22 Dec results first | Hours |
| [A05](experiments/A05-kind-tree.md) | Is "kind" a separate tree? | The domains study first | Later |

## 7. Your first session, step by step
1. Follow [SESSION-PROTOCOL.md](SESSION-PROTOCOL.md), starting with section 0 of this file.
2. For the maths, read [docs/the-tree.md](docs/the-tree.md). For the plan, read [docs/research-plan.md](docs/research-plan.md).
3. **Talk with the owner** about where things stand. The project is theirs, and they want to understand each step.

## 8. Rules that bind this thread
The full list is [LAB-RULES.md](LAB-RULES.md). The ones most easily broken:
- **This is a branch of the project, not a change to it.** Don't modify the existing Sociality code, data, docs, backend or website. Read from them; write only inside `Abstractions/`. If a result should go back into the main project, write it up here and let the user decide.
- **Method:** survey → pre-register → build → test. Tune on seen data, report on unseen data. Compare with a simple baseline. Report failures. Never invent a source or number; label how each source was read ([project rules](../documentation/Rules.md)).
- **Syllabus first:** sets, relations, linear algebra, graphs and trees, NumPy / pandas / scikit-learn / SciPy. No neural networks in version 1. If a step can't be explained in about a minute, it doesn't go in.
- **The 22 Dec test stays clean:** the main project labels articles published after 20 Dec on 2026-12-22. Until that is done, use only the 555 seen articles here, and don't open the new ones.
- **This laptop is personal:** one heavy job at a time, low priority (`nice -n 15`, `OMP_NUM_THREADS=2`, `OPENBLAS_NUM_THREADS=2`), aim under 1 GB of memory. Never start a second collector; one is already running for the main project.
- **Python:** only `C:\Users\srikr\.venvs\term2\Scripts\python.exe`. Ask before installing anything.
- **No subagents** (cost). Ask before any git, GitHub or push. Only the user merges.
- **Privacy:** never send the user's name, email or project details to outside services. The Atlas password stays in `../.env` and is never printed.
- **Milestones** (first result, first locked test passed) go in `D:\Potfoio -complex index of all projects\COLLEGE.md` with absolute dates.

## 9. Status
| Step | State | Date |
|---|---|---|
| Survey, first pass (21 sources, checked on OpenAlex) | Done | 2026-12-21 |
| Maths written up, with a worked example | Done | 2026-12-21 |
| Our work placed on the tree | Done | 2026-12-21 |
| A01–A05 drafted | Done | 2026-12-21 |
| Second survey: boundaries, order/disorder; A06–A08 drafted | Done | 2026-12-21 |
| Third survey: the general question beyond news | Done | 2026-12-21 |
| Fourth survey: searching for abstractions by descent, over time | Done | 2026-12-21 |
| Fifth survey: the explorer | Done | 2026-12-21 |
| Sixth survey: holes, missing dimensions, topology | Done | 2026-12-21 |
| Lab system: rules, session protocol, records, `code/lab.py` | Done | 2026-12-21 |
| A09 zoom only (made-up data) | Done, passed | 2026-12-21 |
| A01, A02 locked | Waiting (A02 needs a new baseline) | |
| A02 run | | |
| A01 run | | |
| Carlsson & Mémoli and Dasgupta read in full | To do (summary-read only) | |
| Level finder system v1 to v1.3 built | Done (development) | 2026-12-22 |
| Loops 3 to 5: 103 loop-5 experiments on real data | Done (development) | 2026-12-22 |
| Survey 13, benchmark target T1 = 99% set by the owner | Done | 2026-12-22 |
| A12, v1.3 on the benchmark's 32 development sets | Done: 2 of 32 solved, HDBSCAN 14 | 2026-12-22 |
| LAB-RULES §13 and `lab.py` record checks | Done | 2026-12-22 |

## 10. Dates that matter
- **2026-12-22 after 17:30 IST:** the main project's final event test (010/012). A04 waits for it.
- **2026-12-24:** the main project's build deadline. **2026-12-25 to 27:** learning days. **2026-12-28 to 2027-01-02:** exams.
