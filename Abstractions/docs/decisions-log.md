# Decisions log (started 2026-12-22 12:35)

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Every decision about the Abstractions work: who made it, when, why, and where it is recorded. The owner's words are quoted exactly as written.
- Times come from `date` or the log. "Time not recorded" means no record holds it.
- Earlier decisions (before 2026-12-22) are in the [notebook](Lab-Notebook.md).

## A. Decisions by the owner
| When (2026-12-22) | Decision | The owner's words | Where it acts |
|---|---|---|---|
| About 05:00 | Make the system work and document everything | "make the system work somehow; documentation is everything" (as recorded in loop plan 4) | System v1.1 (05:00 to 05:11); [SYSTEM.md](SYSTEM.md) |
| Time not recorded (night) | Tag every doc item [generality] (agreed by hand first) or [experiment] (Claude's fixes) | (the "generality / experiment" bookmark message) | SYSTEM.md, the log |
| Time not recorded (night) | Loop = keep trying any tweak until the system narrows down; document all of it | "dude i said u need to loop until we narrow down and make our system correct…try anything but document them all…form of explorory research" | Loop 5 |
| Time not recorded (night) | Prefer real data over made-up data | "why r we using made up datasets why cannot we always use real datasets…" | Real panel X1 on; HAR, DSA, gas |
| 09:30 | Continue the loop | "continue the loop" | Loop 5 from X77 |
| 10:58 | Run the loop all day; my choice of branch | "i think u going in loop is the correct form of development and exploration we need … u carry on dont stop u can just explore other branch if need your wish" | Memory: experiment-loop-keep-going |
| 11:00 | Research before every new mechanism | "r u doing deep research looping i mean i didnt see u do research recently" | Cards C9 to C14; memory: research-first-component-loop |
| About 11:10 | Why research first | "research papers modules journals all have a collection of knowledge which them self can be taken and used purely … thats why im pushing research first implementation and error validation through architectural component" | LAB-RULES §1b (already the rule) |
| About 12:23 | **Switch to goal-directed work** against the field's real, highest benchmark; and follow pre-registration and pre-mortem | "lets loop in a way to achive goal or target … what can be ultimate bench mark" / "u r not following pre registration too pre mortum dude read all the rules once" | [Survey 13](survey-13-benchmarks-and-targets.md); [audit](compliance-audit-2026-12-22.md); memory: preregistration-and-premortem, benchmark-target-goal |
| About 12:31 | Every piece of research and every decision must be documented | "update all the research and document every decision every thing we did all night as we agreed" | This file; the ledger index; the card index; SYSTEM.md options; hypotheses H16 to H22; ideas I16 to I21 |
| 13:11 | **Run the system on the benchmark, then set a target;** keep every earlier plan and re-order it for the target; classify each error and trace it to a component | "run our system on the bench mark and then we will keep a target … dont remove all the previous plans just update the plans according to target … catogerise classify the errors and back track them to architectural decisions and components" | [Loop plan 5](loop-plan-5-target-2026-12-22.md); [A12](../experiments/A12-benchmark-battery/README.md) |
| 13:22 | **Target mark for T1: 99%** (read as sets solved, without k; set before any score) | "lets target 99% i know its hard dead hard but still lets try" | [Loop plan 5](loop-plan-5-target-2026-12-22.md) |

## B. Decisions by the session (development only; each logged with its reason)
| When | Decision | Why | Record |
|---|---|---|---|
| 06:19 | Default changed to v1.3, "both" views (`dirs='both'`) | Most classes with fewer false groups on the panel over 5 seeds (X6, X13, X19, X24) | Log X24; SYSTEM.md v1.3 |
| 06:26 to 06:33 | Labels added: island (X27), replicated (X30) | They separate real from false on the panel | Log |
| 07:26 | `scale='nn'` added as an option, not the default | Fixes E29, but over 3 seeds about equal to sd (X74) | SYSTEM.md |
| 07:24 to 07:32 | Label `agrees` and the evidence count added | X53, X61 | Log; SYSTEM.md |
| 07:38 to 07:45 | Bugs E30 and E31 fixed at the root | Switches dropped in re-runs; labels shared the tests' random stream | [Component map](Component-Map.md) |
| 09:50 | The panel claim for the evidence count corrected everywhere, including COLLEGE.md | X77 on fresh sets: only 15 of 38 false removed | Log X77; notebook |
| 10:32 | X81 re-run with the nn scale (a stated deviation) | 5 of 8 people gave 0 groups under sd (E29) | Log X81b |
| Night to 12:21 | Rejected: k-way splits, flat bar, flattening, stability gate, border on all features, connectivity, density valley, sparse view, tail-matched luck, Ward/average agreement, half-features survival, drift ranking (X85), region luck for IGP (X87b), rescaled margins (X88b), spectral splits as default (X91), λ2 statistic (X91b), inheritance bar (X93), gmm alone (X95), tie snapping (X96b) | Each failed its predictions or lost classes; reasons in each entry | Log; [ledger index](Results-Ledger.md#loop-5-experiment-index-added-2026-12-22-1235) |
| 11:38 to 12:21 | Kept as options only: unicopula, IGP, gmm + unicopula, deeper tier | Gains on some sets, losses on others | SYSTEM.md options table |
| 12:22 | X98 sent to Kaggle **without a stand-in run** | My error (rule 7) | [Audit](compliance-audit-2026-12-22.md) |
| 13:15 | Battery split into 32 development and 29 held-out sets, by family, drawn with seed 20261222 before any score | Near-copies must not sit on both sides; later loop steps would overfit the whole battery | A12 plan |
| 13:16 | Compare with the published partitions of Genie and Lumbermark instead of installing them | No install needed | Card C15 |

- **12:37, owner:** "go one by one and fix everything … 70 experiments … document everything". Session response: one ledger row per experiment (103 rows), checked against the log headings.

- **13:39, owner:** "stop x98". X98 stopped with no result; the owner stops it on the Kaggle web page because the API cannot cancel by notebook name.

- **19:18, owner:** "continue", read as yes to fetching X98 (asked just before). Fetched 19:20 and judged as written.

- **19:22, owner:** "until then run bench mark of our current version of model, then do checking while it checks"; 19:23: "my target is 99%". Session: A12 sent as pre-registered at 13:22 (no change to its plan), after timing it (rule 7). Checking meanwhile: research cards C1 to C8c written back.
- **19:26, owner:** "write documentation all of them memory and more". Session: project Memory.md, experiments index, the portfolio's COLLEGE.md row, and the session's own memory files updated.

- **19:36, owner:** the long chat was poisoned by compaction (research forgotten mid-way); a fresh session will start; "write hand off rules and all documentation such that this never happens ever again". Session: LAB-RULES §13, enforcement in `lab.py check`, full rewrite of handoff section 0.

- **About 21:20, owner, after the A12 score:** "we dont need to be loyal to any method we can test modify adopt learn from concepts combine … one method can be good at some form of data and other method can be opposite we can combine both and cover both areas". Also: "this is what i was pointing from morning to do deep research but u failed it every time". Session: the work changes from tuning v1.3 to several methods with a judge (card C17, planned A13). v1.3 stays as the old baseline; T1 stays at 99%; the 29 held-out sets stay closed. The claim that v1.3 beats every published method on the panel is withdrawn.

- **About 21:35, owner:** "loop from docs research first implementation let call it ex 1 … u do what u want to do … do research before every implementation and document everything". About 22:07: "try everything try every branch". Session: LOOP-EX with eight branches, an hourly backup timer (owner: "yea use that").
- **22:15, session:** EX1 is not adopted; near-neighbour Dunn is kept as the candidate judge. Next branch: more proposers, because 13 failures are theirs and 3 the judge's.
- **22:30, session:** EX2: Lumbermark's tree is kept as a proposer; none of the four rules for k is adopted. Next branch: the number of groups, because the answer is in the tree for 23 sets and the best rule finds 15.
- **22:55, session:** EX3: the luck cut-off is not adopted for the number of groups; it is a candidate for saying "no groups". EX4 will be about levels, because the loop asks for that at least every fourth experiment.
- **23:27, session:** EX4: Lumbermark's tree is kept for levels; A09's rule is not adopted on it. EX5 joins EX3's z (both sides dense) with the level question.
- **23:55, session:** EX5: the switch on local dimension is not adopted. The pool with it (17) is the best so far, gain not shown. EX6 takes branch D, merging answers, which has had no experiment.
- **2026-12-23 00:20, session:** EX6: evidence accumulation and the weighted merge are not adopted. Best stays EX5's pool (17). EX7 is about levels (idea I28).
- **2026-12-23 00:53, session:** EX7: the two-tree level rule is the best on known shapes but is not adopted, because it fails on new ones. EX8 takes the judge that asks whether anything is left to split (I30).
- **2026-12-23 01:06, session:** EX8: the "left to split" judge is not adopted (14 against 17 of 32) and work on judges rests. EX9 looks at the false splits of long, thick groups.
- **2026-12-23 01:44, session:** EX9: the coarsest level is not adopted as the single answer (86% on long shapes, 0% with a far group). EX10 brings in AuToMATo from the paper.
- **2026-12-23 02:18, session:** EX10: AuToMATo is not a new main method (11 of 32); it is the candidate for the "no groups" gate. The loop stops after ten experiments, as written in LOOP-EX.
- **2026-12-23 03:49, owner:** a new loop: sort failed test cases by component, research and rebuild each part, go over the errors when a threshold is not met; goal: 85% on average over the data sets, easy or hard; do not stop until it is reached; wake up every 20 minutes. **Session:** 85% is measured as mean AR on each of three collections; first part: a judge that learns (EX11).
- **2026-12-23 03:56, owner:** asked for a case study of deep learning and transformers for this problem, to come back to later. **Session:** written ([case-study-deep-learning.md](case-study-deep-learning.md), idea I36); EX11 goes on first.
- **2026-12-23 04:02, owner:** use waiting time for deep research and document all of it. **Session:** new [research log](research-log.md), rule added to LOOP-REBUILD, card C29.
- **2026-12-23 04:04, measured, open for the owner:** classifiers given the labels average AR .794 (plain accuracy .903) on the nine real sets, so a mean AR of .85 there is very unlikely; goal unchanged, the owner decides ([research log](research-log.md)).
- **2026-12-23 04:10, owner:** map all branches of clustering, seen and unseen. **Session:** [method-map.md](method-map.md), 43 branches: 11 tested, 2 running or ready, 11 only read, 19 unseen.
- **2026-12-23 04:16, owner:** look at HBCL and Bay's lab for use here; no language model, a pure mathematical system that moves through high-dimensional space; the list of methods is not complete, show where we searched. **Session:** card C30, section J and "Where we searched" in the [method map](method-map.md): 57 branches: 11 tested, 2 running or ready, 18 only read, 26 unseen.
- **2026-12-23 04:16, owner, the direction:** *"we want to build a system where it can learn understand hyper space and nagivate over the space"*. **Session's reading, to be confirmed by the owner:** learn the shape of the space from the data (where it is dense, where the valleys are), move through it at any zoom, and report the groups and levels met on the way.
- **2026-12-23 04:24, owner:** loop through 2026-12-24 and 2026-12-25, document the research, reach the highest score possible or 85%, then push towards 98%. **Session:** written into [LOOP-REBUILD.md](LOOP-REBUILD.md), "Time and second stage"; 98% read as mean AR .98 on the same three collections.
- **2026-12-23 04:31, owner agreed ("sure as u wish") to the session's recommendation:** the 85% goal on the 9 real sets is plain accuracy, with AR and the one-group score always beside it; AR stays for the other two collections. Decided before EX11's real-set scores were seen. EX11's predictions and validation threshold are unchanged (AR).
- **2026-12-23 04:37, session:** order of methods changed: KNOB-SynC (C31) first; UniForCE taken off the top, because C24 had already tested and dropped it.
- **2026-12-23 07:42, session (line added 14:18, it was missing):** the two published transformers of EX12 are not adopted; both are below our judge on average.
- **2026-12-23 09:36, session:** trees of pieces taken out of EX14 before it was sent, because EX13 showed that they add .003 to the best possible answer (needed .01). How EX14 will be counted is fixed in `code/ex/recount14.py`, written before any result.
- **2026-12-23 09:59, the owner:** deep research over all branches with Firecrawl and OpenAlex, then update the implementation plan. Research helpers are used for this one job only, because /deep-research works that way.
- **2026-12-23 10:00, the owner:** "dont use sub agents mate". Helpers stopped after a few minutes, nothing of theirs is used. No subagents from now on, also when a skill is built on them.
- **2026-12-23 10:05, session:** plan updated from the deep research (LOOP-REBUILD, "Plan from the deep research"): practice on real-like tables, new answers (`tied`, Torque), then a judge trained on both. Thresholds written before any result. EX14 unchanged.
- **2026-12-23 10:35, session:** gap statistic taken out of the plan (step 5): it repairs an error we do not have. Whether a gate is needed is decided by counting EX14's errors.
- **2026-12-23 12:21, session:** EX14 not adopted: rings .592 against a floor of .60 set before the run. The floor stays. By the plan, shapes are parked and the next steps are practice tables (needs the owner) and "one group or several?" (step 5, does not need the owner).
- **2026-12-23 14:08, the owner:** deep research over everything for the plan after EX15. **Session:** "Plan after EX15" in LOOP-REBUILD, thresholds written before EX15's result. Changed order: practice tables made by ourselves come first and do not wait for ClusBench; ClusBench, if allowed, is the check.
- **2026-12-23 14:20, session:** the comparing judge is not adopted from `look51.py`; it stays a side test in step 3. Aiming at the loss against the best answer is dropped.
- **2026-12-23 14:56, session:** plan order changed: better choosing (step 3) before new answers (step 2), because a first look found the new answers add about .005 to the best possible AR on made-up tables. Thresholds unchanged. The owner may turn it back.
- **2026-12-23 14:58, session:** short list for step 3 changed before its plan is written: 24 answers, at most 2 per kind of method, instead of the 12 best.
- **2026-12-23 16:27, session (by the thresholds set before):** EX15's two-step judge is not adopted; component 1 is parked after three rounds; EX14's judge (one forest) is the base from here. The component's threshold was met by both judges on this draw, but not counted as passed, because EX14's judge missed it on its own test.
- **2026-12-23 19:52, session (by the threshold set before):** EX16's practice tables are not adopted; the judge practises on shapes only.
- **2026-12-23 19:49, the owner:** test the next version small first, current and updated judge on the same sets; two notebooks at once. One agent allowed for the review of EX17.
- **2026-12-23 21:13, the owner:** after a failed or finished test, all research and learnings go into a redesigned next experiment, after the full review and before anything runs; a list of planned experiments is not run as it stands. Done by the session: loop step 8b; the full run of EX17 is dropped.
- **2026-12-23 21:00, session:** simple picking rules (look58) are not used; **21:10:** correcting the judge's scores for noise (look62) is dropped.
- **2026-12-23 21:17, the owner:** the rule goes into all rule documents. **Session:** LAB-RULES §13G, SESSION-PROTOCOL, CLAUDE.md, handoff, loop step 8b, and a test in `lab.py check`.

- **2026-12-23 21:55, session (by the rule set before, and the owner's decision of 21:13):** EX17 closed as a small test without pass or fail; its seven columns become one part of EX18.

- **2026-12-23 22:01, the owner:** install a library that looks after memory and programs. **Session:** `psutil` installed in the `term2` Python (shared with the main project), `code/guard.py` written.

- **2026-12-23 22:21, session (by the rule set before):** choosing by expected agreement (I59) is dropped; its main form has no interval above 0.

- **2026-12-23 22:32, the owner:** *"yea go on loop over dude everything is your chooice and all documentation all memeory and all and start loop with research first implementation and feedback"*. EX18 may be sent; design choices inside the loop are the session's. What the lab rules reserve for the owner stays with the owner.
- **2026-12-23 22:40, session:** judge BD (EX17's columns + practice on tables, without step C) added to EX18 before sending; its long-run threshold fixed in the log.

- **2026-12-23 23:46, session (by the rule set before):** idea I65 (weight of a group above its border) dropped, look68: .000 against the shuffled control.

- **2026-12-23 23:56, session:** EX18's judge D is not sent to a long run as it is, since it would miss the floor for single long-tailed groups; EX19 repairs the cause first. The rule that names the judge for the long run is fixed before EX19 runs.

## C. Waiting on the owner
- **2026-12-23 10:05: may the practice tables be ClusBench** (public, modelled on real tables, Kaggle only, our nine sets excluded; no licence file found for the repository, its sources are CC BY 4.0 and MIT)? Replaces the question below.
- **2026-12-23 09:36: may component 2 practise on other public real tables** (downloaded by Kaggle)? Card C33, section 5.
- (a) to (g): end of the "Read this first" page of [experiment-log-loop5.md](experiment-log-loop5.md). (a) the meaning of "level"; (b) the 2-D ring; (c) the crossed/nested rule; (d) promote "both", island and replicated; (e) the default scale; (f) "survives reasonable changes" as the definition; (g) the soft score and its thresholds.
- (h) Show the deeper, mixture-supported tier (X97b)?
- The two-tier transfer report (I20).
- **Benchmark targets T1 to T3, their order and pass marks** (survey 13, I16).
- Leiden needs an install (I21).
- **2026-12-24 01:01, session (rule set before the run):** EX19 failed; own-radii number dropped; fallback judge C named for a long run.
- **2026-12-24, about 01:05, the owner:** *"dont run ex20 lets discuss it and then do"*. Nothing named EX20 or EX21 is sent before that talk.
- **2026-12-24, about 01:25, the owner:** one agent allowed for an adversarial review of the new system.
- **2026-12-24 01:47, session (rule set before the run):** the guide stays out of EX20 (look77, N1 failed).
- **2026-12-24 01:51, session:** EX20 draft withdrawn after the review. A new plan waits for the owner.
- **2026-12-24, about 01:57, the owner:** *"document everything dude go on dude lets test it on kaggle ... pre registration feedback from research and learned things for next implementation and all use research first implementation"*. The hold is lifted for the **new** EX20 (rounded columns, thin shapes), through the full process: cause, research, plan, laptop trial, then Kaggle. The withdrawn draft stays withdrawn. Held-out sets, new real data, installs, git, spending, further agents stay the owner's.
- **2026-12-24 01:58, the owner, going to sleep:** *"after ex20 dont stop go forward test other things fix do research figure whats can be best next step from research and reasoning"*. After EX20 the loop goes on by itself: full review, research, one new plan, small test, then Kaggle.
- **2026-12-24, about 02:03, the owner:** *"dude dont run the code on my laptop use kaggle dude"*. Experiments and looks run on Kaggle only; the laptop edits, checks records and sends. This replaces the local trial before a push: a small Kaggle trial takes its place.
- **2026-12-24 03:23, session (rule set before the run):** category columns are left out before grouping (look79, W2). EX20 tests it against judge D on all sets; practice on `cat-` tables dropped.
- **2026-12-24 04:55, session (rule set before the run):** DW (judge D, category columns left out) becomes the working judge and goes to the long run EX21, which reads the 32 development and nine real sets once.
- **2026-12-24 07:15, session (rules set before the run):** EX21 passed against D and failed against A on `drops`; DW stays the working judge; the goal is missed on all three collections.
- **2026-12-24, about 09:07, the owner:** heuristics "must never force but just gives high weightage"; take the suggestion step from HBCL. Card C43; it is the next line after EX22.
- **2026-12-24 09:28, session (rule set before the run):** magnets do not enter the judge as columns (EX22); voting of three forests not adopted as a gain.
- **2026-12-24, about 09:18, the owner:** a new adversarial review; one agent used, on EX23 and what it stands on.
- **2026-12-24 09:33, session:** EX23 rebuilt after the review; the full run goes out with the new plan.
- **2026-12-24 09:35, the owner:** *"we need to discuss before sending ex23 remember mate"*. The session had sent the measuring part and a trial at 09:34; the judging is held until the owner agrees. From now on a new experiment is explained and agreed before it goes out while the owner is awake.
- **2026-12-24, about 09:44, the owner:** *"yes go on ex23 on kaggle document everything and pre registration"*, after the proposals per part. Hold lifted for EX23 with both changes: push by doubt, votes for the number of groups.
- **2026-12-24 10:53, session (rule set before the run):** the guided judge with all hints does not go on (EX23); magnets are closed for this judge. Next step is talked over with the owner first.
- **2026-12-24, about 11:27, the owner:** *"yes to both, build ex24 and document everything loop over read rules and docs"*. (1) EX24, the ladder as the only hint, is built and sent. (2) ClusBench may be used on Kaggle, first as a check, without our nine sets and their relatives (card C44).
- **2026-12-24 11:29, session, a repair:** since about 03:35 the updates of STATE's "Step" in LOOP-REBUILD.md had gone into the header of an older table, so the real row was out of date (review R16 had seen it). Header restored, row now right; the run records were not touched by this.
- **2026-12-24 14:43, session:** EX24 passed by its fixed rule; the working judge is now DW with the entropy ladder as a suggestion. The strength limit (.16, mostly chosen) is not raised after the result. Next is EX25, the ClusBench check; its plan goes to the owner before anything is sent.
- **2026-12-24 14:49, the owner:** *"i said start the loop dude"*, after being asked for a yes to EX25. Taken as that yes: EX25 is built and sent as described (half A of ClusBench only, 27 names blocked).
- **2026-12-24 15:26, the owner:** *"i think we need to stop this madness because this thing is not moving forward"*. The rebuild loop is **stopped**, timer removed. No new experiment is planned or sent. EX25 was already on Kaggle and cannot be cancelled; it is read once, to close its entry. Whether the work goes on after the exams, and how, is the owner's choice.
- **2026-12-24 15:29, session:** EX25 read once and closed. EX26 is not started. The ladder is not to be used on tables without a new test.
- **2026-12-24, about 15:50, the owner:** *"yes lets try dude use kaggle lets run and see if our system is better then already existing system"*, with changes for news first and /adversarial-review. EX26: numbers of the labelled articles (cosines, hours, event numbers; no words, links or names) may go to a private Kaggle notebook. One reviewer. The rebuild loop stays stopped.
- **2026-12-24 16:29, the owner:** *"run a test on this making it method work somehow"*, *"run it on kaggle"*: look80, facts as extra methods, on the 555 only; number versions of the articles on a private notebook.
- **2026-12-24 17:31, the owner:** *"i want u to loop over the system im going to study ... its enough just news data"*. A new loop, **news only**, rules and state in [LOOP-NEWS.md](LOOP-NEWS.md); one reviewer at a time is allowed in it. The rebuild loop stays stopped; Sociality's live app is not changed.
- **2026-12-24, about 17:32, the owner:** asked whether everything is documented (Memory.md, experiments, research, decisions) and for the loop to go **research first, then implementation**. Audit: Hypotheses, Component-Map, error classes and Memory.md lacked EX26 or the news loop; repaired 17:33. The cycle is now written in LOOP-NEWS.md.
- **2026-12-24 17:53, the owner:** *"your wish u r incharge"* on the missing article text. **The session:** first the best recipe from headline and excerpt (look81); saving more article pages only if the tests show it is worth asking the papers' sites.
- **2026-12-24 18:19, session:** facts are not used for grouping (look80 missed its bar; first of three misses). The recipe with "main points" that looked best afterwards is not taken up: it was seen after the result.
- **2026-12-24 18:30, the owner:** *"yes save this document but dont implement so we r in safe zone now so lets go deep trying to increase the accuracy and high score more /adversarial-review and do a deep research and also u must be in loop to trying to increase the score by any way"*. Read as: nothing goes into the live app; the news loop does not end after three misses, but makes a full review and a new direction then; the end 2026-12-27 20:00 stays. "Any way" does not open the fresh test set, move a bar or tune on test labels.
- **2026-12-24, about 18:45, the owner:** *"we have a small cloud computer ... we can run scripts so in a way we can try to extract and get content ... when we get rss feed use some way of web scraping using firecrawl webscraper api or something or other ways"*. This replaces the session's own choice of 17:53 (no page requests). **The session:** the main project's own reader (`capture.py`, unchanged) is run on the server for the 317 fresh articles whose papers allow it: own folder `~/sociality-text`, own database, 12 seconds between pages of a site, 220 MB limit; the collector is not touched. **No scraping service:** Rules.md says "If a site refuses, stop. No proxies or disguises"; Times of India, The Hans India, NDTV, Indian Express and DNA are not asked. Running it for every new article from now on is a change to the server's regular work: asked, open.
- **2026-12-24 18:44, session, after the outside review:** the fresh labels are corrected before any scoring, a rule for "one event" is written, and the fresh test has one deciding comparison (EX27).
- **2026-12-24 19:18, session:** EX27 passed by its fixed rule. The recipe is offered to the owner, not switched on. The fresh set is development data from now on; the next clean test uses articles published after 2026-12-24 07:15 UTC, labelled first.
- **2026-12-24 19:23, session:** look82 missed its bar (first miss since EX27). Next I89, meaning by SVD on our own archive. A ready-made sentence model (I87) would break two rules (no neural networks in version 1; only numbers of news on Kaggle): asked, open.
- **2026-12-24, about 19:33, the owner:** *"u r in loop dude read rules.md loops and other docs and upate them and try to take best option tbh idk the better option"*. **The session:** no neural network and no news text to Kaggle, since both rule files exclude networks from version 1; SVD is not repeated (tried twice); GloVe word vectors are tried (card C47). The main project's Memory.md and handoff.md are updated with the news results at this request.
- **2026-12-24, about 19:37, the owner:** *"start the implementation loop for trying different methods from deep research ... real methods solved methods if they work better then us we just learn break down and adopt its workings ... do deep research every time we get time and document it ... take the feedback from last experiment"* and *"all i want u to try to increase score on sociality system"*. The loop now works through [methods-from-papers.md](methods-from-papers.md), in batches with one fixed test.
- **2026-12-24 19:45, session:** third miss in a row (look82, look84, look85). By rule 5 no further batch of the same kind. New direction, in this order: (1) **how high can the score be?** a second, independent labelling of the same articles, to know how far two readers agree; (2) article text for more articles, the one steady lead; (3) results on two levels, event and story, since most wrong joins are the same story.
- **2026-12-24 19:49, session:** the second reading changes the picture: every allowed word method stays under .67, a reader reaches .96 on the same input. A small sentence model is now the best supported next step, but Rules.md excludes neural networks from version 1 and news text from Kaggle needs a yes: put to the owner as a clear choice. Until then: GloVe (allowed) when the word file is ready.
- **2026-12-24 21:10, session, after the outside review:** the recipe is not run on the 32 sets and nine tables (answer known from EX11's table); generalisation is tested on data of the same kind. The Gun Violence Corpus is proposed to the owner (download needs a yes).
- **2026-12-24 21:25, session:** EX28 not passed. The claim for the recipe stays: better on fresh Telangana news (EX27), not a general method. Article text goes first in the next test on new days.
- **2026-12-24 21:45:** the owner chose HBCL's language model as a clue; tested, no gain. Bay's Chat not used (separate research); its memory is noted for timelines.
- **2026-12-24 21:59:** the owner asked to reuse Bay's lab as modules; done, read only. The session's first judgement (C52: not usable) was wrong and is corrected. MEMORY and SLOW go into the next clean test as described rows, not as candidates.
- **2026-12-24 22:08:** three memory blocks built and tested at the owner's word on both data sets: no gain for grouping. Kept from the lab: slow forgetting. The blocks are kept as an idea for timelines and trust in facts.
- **2026-12-24 22:20:** the owner's idea of joining like concepts and articles with the same information was built and tested (card C54): right direction, not shown. Kept for when more article text is there.
- **2026-12-24 22:29:** the owner asked whether their plan (tokeniser, vectors, rotation, navigating the space) had been tested. It had not. Researched at their word; the levels are the point of it, not the event score.
- **2026-12-24 23:03:** the owner corrected the use of word vectors (no averages); tested, right. Order from here: matching (done), arranging by descent, adjusting the space (OWNERS-VISION).
- **2026-12-24 23:15, the owner:** the idea gets its own file, "Abstractor". The laptop's battery is worn: as little as possible runs on it.
- **2026-12-24 23:23, the owner:** `Abstractor/` is the basis for the next experiments; everything used is imported there. New work is done and recorded there.
- **2026-12-24 23:45, the owner:** no further Kaggle runs until decided together (look94, look96 wait).
- **2026-12-24 23:56, the owner:** "lets go with the levels test first": one run, look94.
- **2026-12-25 00:00, session:** look94 not passed; bars left as they were. Kaggle on hold again.
- **2026-12-25 00:29:** the owner asked for the best next experiment, to build it and test it once: read as a yes for one Kaggle run (look97). Kaggle is on hold again after it.
- **2026-12-25 00:52:** the owner asked for an adversarial review of the zoom-in plan; one reviewer; plan corrected (card C59). No run.
- **2026-12-25 01:04:** the owner: "build multiple experiments"; one run with twelve questions (look98). Kaggle on hold again.
- **2026-12-25 01:13:** the owner said yes to labelling new news and preparing the clean test; the session set its size (about 1,900) and froze the system.
- **2026-12-25 01:29:** the owner asked for the best next experiment out of all results, with adversarial review; plan look100 fixed (card C61), not run.
- **2026-12-25 02:05, the owner:** loop on towards 80 to 90%, research first, document everything, at most two helper agents. Read by the session as leave for private Kaggle runs inside this loop. New datasets, installing, publishing still need a yes.
- **2026-12-25 08:01, the owner:** yes to the sentence model as a comparison; it was in the cache, nothing downloaded or installed. Then: use helpers, and an adversarial review.
- **2026-12-25 08:20, the owner:** *"i dont want to use small llm or anything it defeats everything here"*. No language model, small or large, in any version. look104 stays as a measurement; ideas I112 and I113 are closed.
- **2026-12-25 08:32, the owner:** debug mode; helpers are to be used **for development too** ("i said to use sub agents for development u dont do that").
- **2026-12-25 08:34, the owner:** credits until 2026-12-26 01:00, helpers may be used freely (the session stays with two at a time unless told otherwise).
- **2026-12-25 09:45, owner:** yes to downloading the Miranda news stream and the News Category headlines on Kaggle and to one private run for each test (EX31 suggestions, EX32 attention). Session: the stream comes from the copy released with USTORY, only that one file, because the authors' server is broken.
- **2026-12-25 10:18, owner:** "lets stop and think": meaning vectors after attention are the base of everything, suggestions are for heavy items (date, time, place). Session: EX31's real run waits until the design is agreed.
- **2026-12-25 10:29, owner:** "we want already trained working system which has vector for places locations and things lets use some pre trained components dude". Session: read as yes to trained **tables** of vectors, loaded on Kaggle; the rule against language models stands.
- **2026-12-25 10:39, session, after the review the owner asked for:** no further mixtures on the five used sets; EX31's real run is not sent; next steps wait for the owner.
- **2026-12-25 11:09, owner:** use an AI over the Google AI Studio key to check our groups on a new dataset, one group at a time. Session: judge of the test only; exam against the owner's answers first.
- **2026-12-25 11:22, owner:** "run this on kaggle lets test our model if its actually good if we have doubt on label then lets change dataset": yes to OG2021 (titles version) and one test, EX33.
- **2026-12-25 11:56, owner:** "lets just test on miranda news stream lets test last time": one run, EX34; after it no further experiments.
- **2026-12-25 12:41, owner:** "can we try to generalise this to other data type like others can we just try this one last time": EX35, one run.
- **2026-12-25 13:10, owner:** folder `Abstractor` in the main folder for friends; test easy, medium, hard one by one; new data apart from old: EX36.
- **2026-12-27, owner:** "document everything to abstracction only work on abstraction folder and only working system goes on abstractor", "initialise the research first loop and lets start by adoption the system": LOOP-PREDICT, JEPA's idea without a neural network. Session: marks of EX40 proposed, not set; no run before the owner has seen the plan.
- **2026-12-27 12:32, owner:** "Yes, send trial", asked whether the three marks of EX40 are accepted and the trial may go to Kaggle. The full run is asked for again after the trial.
- **2026-12-27 12:40, owner:** "Drop it, new plan" (EX40); "do a deep research and extract the sub systems from jepa" (card C94). Session: marks of EX41 proposed, not set.
- **2026-12-27 12:40, owner:** "Yes, send trial", asked whether the three marks of EX41 are accepted and its trial may go to Kaggle.
- **2026-12-27 12:45, owner:** "Send full run" (EX41).
- **2026-12-27 13:05, owner:** wants a new entropy ladder, "a piece of math pure applied math to any domain", and to use it in Abstractor. Session: theory in C95; it goes into the library only after it has passed, by the owner's own rule of the same day.
- **2026-12-27 13:15, owner:** "what if we r only focusing on one side ... engineer a system which link both sides with entropy": EX42 is planned anew with both forces (C96). Session: marks E1 to E4 proposed, not set.
- **2026-12-27 13:18, owner:** "Yes, write the code", asked whether the four marks of EX42 are accepted. Trial and full run are asked for on their own.
- **2026-12-27 13:20, owner:** "Yes, send trial" (EX42).
- **2026-12-27 13:59, owner:** "i want u to do the research and continue the implementation", after the talk on three misses. Session: EX42 dropped, not run in full; EX43 written; its marks are proposed, not set.
- **2026-12-27 14:01, owner:** wants the system made good without hurry, and the forces named by real terms. Session: chose differentiation and integration (survey 14); the owner may change them.
- **2026-12-27 14:02, owner:** asks for deep research on e-means (Meta). Session: not adopted as the splitter (card C98); EX43 stays as written; three ideas queued.
- **2026-12-27 14:05, owner:** "Yes, send trial" (EX43), asked whether the four marks are accepted: F1 to F4 are set. The full run is asked for on its own.
- **2026-12-27 14:06, slip of the session:** the trial of EX43 was sent while `lab.py check` still said that handoff section 0 was out of date (the command did not stop on the failed check). Records repaired at once; the trial itself, its seed and marks are not affected. From now on the check runs as its own step and must say "all records agree" before a push.
- **2026-12-27 14:08, owner:** "Send full run" (EX43: seed 8404, scale 1, marks F1 to F4 as set at 14:05).
- **2026-12-27 14:22, owner:** "Yes, find out" (where EX43 loses the small groups). Session: look43 sent and read, EX44 planned with one change; its marks G1 to G4 are proposed, not set.
- **2026-12-27 14:29, owner:** "Yes, send trial" (EX44), asked whether the four marks are accepted: G1 to G4 are set. The full run is asked for on its own.
- **2026-12-27 14:30, owner:** "Send full run" (EX44: seed 8405, scale 1, marks G1 to G4 as set before the trial).
- **2026-12-27 14:48, owner:** "Real movement data", asked what the ladder is tested on next. Session: chose PAMAP2 and MHEALTH (never used here, CC BY 4.0); marks R1 to R4 proposed, not set; nothing downloaded.
- **2026-12-27 14:49, owner:** "Yes, send trial" (EX45): marks R1 to R4 are set, and Kaggle may download PAMAP2 and MHEALTH. The full run is asked for on its own.
- **2026-12-27 14:51, owner:** "Send full run" (EX45: 16 other people, seed 8406, marks R1 to R4 as set before the trial).
- **2026-12-27 15:00, owner:** "Yes, plan it" (own spread for every part). Session: EX46 planned on made-up data; marks S1 to S4 proposed, not set.
- **2026-12-27 15:00, owner:** "Yes, send trial" (EX46), asked whether the four marks are accepted: S1 to S4 are set. The full run is asked for on its own.
- **2026-12-27 15:05, owner:** "Send full run" (EX46: seed 8407, scale 1, marks S1 to S4 as set before the trial).
- **2026-12-27 15:13 to 15:18, owner:** wants a small test on news, then: "we have a working build on sociality so in a way take that and change the main part of system with ours". Session: a copy of `events.py` in `code/newsbits/`, the live app untouched; EX47 planned on public news sorted by people; marks N1 to N4 proposed, not set.
- **2026-12-27 15:33, owner:** "Yes, run it" (EX47): marks N1 to N4 are set, one run on the public Olympics news.
- **2026-12-27 15:40 to 15:45, owner:** asks whether the trouble with big groups is a phenomenon or our fault, then "do a deep research on this". Session: survey 15 written; EX48 planned, marks T1 to T4 proposed, not set.
- **2026-12-27 15:46, owner:** "there is no pure single ladder they r many but we choose one". Session: written down in full (OWNERS-VISION, survey 15 section 9), test designed as I147, not planned as an experiment yet.
- **2026-12-27 15:48, owner:** "document every idea we get every single idea is a gold mine from u and from me". Session: [idea book](IDEA-BOOK.md) begun, a line in LAB-RULES section 12, ideas I148 to I153 written down.
- **2026-12-27 15:51, owner:** does not enter the field of many ladders now; wants to choose the ladder: events, bundles, later event patterns. Session: I147 parked, O14 and I154 written down.
- **2026-12-27 15:52, owner:** "Yes, send trial" (EX48), asked whether the four marks are accepted: T1 to T4 are set. The full run is asked for on its own.
- **2026-12-27 15:55, owner:** "Send full run" (EX48: seed 8409, scale 1, marks T1 to T4 as set before the trial).
- **2026-12-27 16:08, owner:** "i think we can just add it to sociality project". Session: advises against replacing the decision (EX47 not passed), proposes the *why* line (I156); nothing in the main project is changed, the owner chooses.
- **2026-12-27 16:11, owner:** the many ladders are called **views** from now on; events are the basis, other views (fire, accident) lie over them. Session: written down (O18, I157); view and ladder kept as two words.
- **2026-12-27 16:13, owner:** "Yes, in a copy" (the *why* line, I156). Session: `code/newsbits/why.py` and a local page of ten events, drawn by a fixed rule (seed 8411); wording and phrases were tuned on ten others (seed 8410). The main project is not changed.
- **2026-12-27 16:15 to 16:23, owner:** wants vectors beside words; asks for real research on H-JEPA ("answers being too close"). Session: card C104; vectors suggest above a strict line in the copy; EX48 read, passed.
- **2026-12-27 16:33, owner:** "Yes, plan it" (new people, the old rival beside them). Session: EX50 written (C105); its practice run showed a blind spot of the ladder, so EX49 (C106) comes first. Marks W1 to W4 proposed, not set.
- **2026-12-27 16:35, owner:** stays with one fixed ladder now; later from unsupervised to semi-supervised, a few labels choose the ladder. Session: written down (O21, I163), a look on saved numbers; no experiment planned.
- **2026-12-27 16:35, owner:** "Yes, send trial" (EX49), asked whether the four marks are accepted: W1 to W4 are set. The full run is asked for on its own.
- **2026-12-27 16:37 to 17:03, owner:** "i want to finish the session and update sociality with what we already have and update abstractor with already existing unsupervised model". Session: EX49 dropped; the ladder of EX48 in the library (1.1); the *why* line in Sociality on the laptop; Atlas not touched.
- **2026-12-27 17:10, owner:** "Yes, update Atlas". Session: only the field `why` was set; every story read back and equal to the laptop.
- **2026-12-27 17:23, owner:** asks for a test of small events ("do tests by using other events some small and more"). Session: a look, no marks; the owner's claim holds, the session's earlier reason (48 hours) was wrong for small events.
- **2026-12-27 17:24, owner:** "Yes, plan it" (second look at near misses). Session: the most it could gain was calculated first and is too small; planned instead: pull stray articles back (C107, EX51). Not sent.
- **2026-12-27 17:26, owner:** "Yes, write the code": yes to marks Q1 to Q5 of EX51. Session, 17:34: code written and self-checked, not sent.
- **2026-12-27 17:35, owner:** "Yes, run it" (EX51). Read 17:44: not passed, 2 of 5; nothing changed in the app.
- **2026-12-27 18:01, owner:** "Yes, plan it" (opening sentences). Session: EX52 planned, card C108; nothing built, nothing fetched.
- **2026-12-27 18:22, owner:** "Yes, write the code": yes to marks R1 to R5 of EX52. Session, 18:24: code written and rehearsed, not sent.
- **2026-12-27 18:25, owner:** "Yes, run it" (EX52). Read 18:46: not passed, 3 of 5; nothing changed in the app.
- **2026-12-27 19:11, owner:** "lets wrap up everything on abstractor, and then on sociality". Session: no new experiment; library checked, documents closed; I166 waits.
- **2026-12-27 19:18, owner:** "update all the documents all the things all the new parts explain each part in detail why how what". Session: done; no experiment, no change of the app.
