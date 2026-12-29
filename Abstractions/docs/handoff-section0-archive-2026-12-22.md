# Handoff section 0, archived 2026-12-22 12:24

> **Guide.** *What:* Record of past work. *Use it when* you ask how a result came about. *Watch out:* history: read, do not rewrite.

The running section 0 had grown into an append log of loop 5 (05:25 to 12:22). It is kept here unchanged; the new section 0 in handoff.md is a short resume page.

## 0. Resume here
*Rewritten at the end of every session. Last: 2026-12-22.*

**Stage:** 1 of 5, zoom only ([plan](research-plan.md)). **A09 is done and passed** on made-up data ([result](../experiments/A09-zoom-only/README.md)). A10 is in development.

**What we know:** build a Ward tree and score each grouping by how long it lasts as we zoom. Keeping a level only if it is more than luck **and** big enough gave 94.6% exact answers and 0.7% false levels. Size alone misses less but invents more. Close, unequal or similar-scale boxes are not solved, and on real frog calls this flat rule found nothing.

**Next steps, in order**
1. A10 development, rounds 1 to 3 are in [its page](../experiments/A10-real-levels/README.md): flat levels fail on the frogs, separate branches work better but are not ready. [Survey 8](survey-8-single-boxes.md) and round 4 gave a candidate: Kimes 2017 + empty space at least 3 times the usual neighbour distance + lasting. Round 5 (fresh check) held for about 240 points or more and boxes of 10 items or more. Round 6 (nested recordings): subtracting the recording mean removes every group, one point per recording is safe but misses about half, so boxes are now sorted into confirmed, possible and collection. Round 7 (frogs): the rule found **nothing**, because the "wide 3" check is too strict with 22 features and it stops at the top. Round 8 fixed that with width 1 + sqrt(8/features): confirmed on fresh seeds for 5 or more features, **not** for 2 (8.8% false). Round 9 (frogs): one species found in 5 of 12 repeats, 9 of 10 species never found, so A10 is **not ready** for pass marks. Next: idea I11 (a gap measure that one odd item cannot change), on made-up data with bridging items.
2. Develop on frogs, then propose pass marks, lock, and test once on birds. Do not open the bird data before the lock.

**New since the A10 rounds (2026-12-22):** surveys [9](survey-9-applications.md) (applications) and [10](survey-10-problem-terms.md) (the field names for our problem). Problem statement in field terms: *unsupervised discovery and cross-branch validation of characteristic hierarchical scales*. Our "lasts" is TBEST's tightness (2014), not ours. Closest paper: Wiest 2026 (tests given trees only).

**Survey 11** (Rosas 2024 closure) done by the loop.

**Loop 5, the experiment loop (05:25 to 09:21; the laptop slept from 08:12 to 09:20): 76 experiments, closed, all in [experiment-log-loop5.md](experiment-log-loop5.md). Start with its "Read this first" page.** Real panel of 9 public sets (iris, wine, breast cancer, digits, seeds, ecoli, yeast, penguins, glass), plus HAR (UCI 240), 20 Newsgroups (UCI 113) and penguins with sex and island; licences checked.
- **Where to resume:**
  - the owner reads the summary page and decides (a) to (g) at its end;
  - then the agreed items become [generality], and the evidence count gets a pre-registered test on fresh data sets (not the 9 seen ones).
- **X98, running on Kaggle (`levels-dev-outpanel3`, sent 12:22):** the deeper tier on the 4 fresh sets; predictions AD1 to AD3 in the log. Fetch: `code/kaggle_run.py fetch levels-dev-outpanel3 loop5`.
- **X97/X97b (12:10 to 12:21):** a labelled *deeper* tier = mixture-test extras with evidence ≥ 2. Over 3 seeds it keeps 12/17 real extras and 8/132 false; penguins 3/3 every seed; 0 groups on one Gaussian. **Owner decision (h):** show this tier or not.
- **X94 to X96b (11:59 to 12:09):** the penguins node's p of 0.06 is real (low power). The mixture likelihood-ratio statistic (card C14) with one-hump margins finds **penguins 3/3 with 0 false**, but adds false groups on glass, ecoli and iris (6 sets: 12 classes, 48 to 52 false, against v1.3's 7 and 1). Options only.
- **X93 (11:54 to 11:58):** the inheritance bar (card C13) changed nothing. The tree stops because the luck test has p 0.06 to 0.28 at the Adelie + Chinstrap node, not because of the bar. Next: test power (X94: is p 0.06 Monte Carlo noise?).
- **X92/X92b (11:45 to 11:51):** ours decides how many, spectral decides which: 37/129 classes with 14 false (tree alone: 34, 23) over 3 seeds. **Main limit found: our tree stops too early** (k below the truth on most sets). Next: research the stopping bar (X93).
- **X91/X91b (11:40 to 11:45):** our luck test on spectral splits gives 0 false groups on all 9 real sets, but only 7/43 classes (rejected as the default). The luck test stays calibrated under any split rule.
- **11:38 to 11:40:**
  - **X87:** the in-group proportion transfer finds 89% of real DSA levels but lets 66% of false groups through, failing P1.
  - **X87b:** the paper-style luck model also fails the real penguin levels.
  - **Result:** mutual transfer is strict (0/59 false); the IGP is lenient. Proposal: report both as two tiers.
  - **X90:** spectral clustering on a kNN graph finds 12/43 classes with 35 false groups; ours finds 11/43 with 8 false. Told the true k, spectral finds 17. Idea X91: our luck test on graph splits.
  - **E32 closed:** the sd scale is fine.
- **Research catch-up (11:00, at the owner's prompt):**
  - **C9:** our transfer test is prior work, Kapp & Tibshirani 2007's in-group proportion. It needs no clustering of the new branch. X87 is testing it on Kaggle.
  - **C10:** Hennig & Lin 2015 (read in full, sections 1 to 3.7): a luck model with one-hump margins.
    - X88: on made-up shapes it cuts false groups from 40 to 12, but on the panel it loses 4 of 11 classes.
    - X88b (rescaled) failed both predictions.
    - Kept as `null='unicopula'`, the strictest luck model; the default is unchanged.
  - X84 cannot be run: the gas files have no concentration. X85 (drift correction) was rejected.
- **Transfer across time (X83, gas sensor drift, 10:52): P2 fails.** Inside single batches the method finds mostly false groups (33 of 45; 4 batches give none), and no real group transfers. Transfer still let no false group through: **0 of 64 across 3 data sets.** Likely cause, not yet checked: concentration, not gas, is the main structure.
- **Transfer across branches, pre-registered on fresh data (X81b, 10:44): all 4 predictions pass.** On Daily and Sports Activities (8 people, nn scale), 0 of 26 false groups transfer to at least 4 of the 7 other people, and 77 of 183 real groups do. With HAR: 0 of 31 false transfer, 100 of 222 real. **The default sd scale failed on this data** (5 of 8 people gave 0 groups, X81/X82: E29 again); the nn scale fixed it.
- **Transfer across branches as evidence (X78, X79):** on HAR, 0 of 5 false groups transfer to at least half of the other people, while 23 of 39 real groups do. On penguins, all levels transfer between the sexes, even small ones that fail replication. It needs a fresh branch data set before it is believed.
- **Last check (X76, Dry Bean, never used before):** the careful option gave 3/21 classes with 0 false groups, against 6/21 with 2 false unfiltered. Same direction as the panel.
- **Current baseline after the E31 fix (X70):** v1.3 finds 11/43 classes with 8 false groups (seed 8101).
- **Two better operating points (X73, 2 seeds, 86 classes):**
  - **careful:** sd scale with evidence ≥ 2 (dip island), at 4 times the cost. **Over 3 panel seeds: 26/129 classes with 1 false group, against 34/129 with 23 unfiltered (X75).** **Corrected by X77 (09:50): on 4 fresh sets (Raisin, Rice, Pen digits, Vehicle) it removes only 15 of 38 false groups (4/54 classes kept). The false groups there are stable but impure (rice groups 85 to 97% one variety; mixed vehicle groups). The evidence count measures stability, not agreement with labels; the panel result was partly fitted to the panel.**
  - the "cheap" nn-alone option was withdrawn by X74: over 3 seeds, nn and sd are about equal;
  - v1.3 as it stands: 23 classes and 19 false.
  - The owner picks.
- **Three implementation bugs found and fixed tonight:**
  - **E29**, scaling: a component error, with `scale='nn'` as the fix offered;
  - **E30**, switches dropped in re-runs;
  - **E31**, labels shared the tests' random stream.
- **Best change: "both"** (test each split in the node's directions and in all features, keep it if either passes at half the bar). On the real panel it finds 12 to 13 of 43 classes over 5 seeds, against 7 to 10 for v1.1, with fewer false groups. It is equal on made-up data, and **beats every published method on the panel** (13 classes, 9 false; the best published method gets 11 classes, 18 false).
- The projected statistic finds most (19) but with GMM-level false groups (30).
- Rejected: k-way splits, stability gate, flattening, connectivity, density valley, border on all features.
- Learned: made-up data with level ratio 4 flattered "lasting" (E26). Power and false finds move together because the luck model is one Gaussian.
- **Owner question:** is a 2-D ring one level or two?
- **Main findings after 06:20:**
  - Two new labels on every level: **island or tendency** (two humps, or only a shift; X27) and **replicated** in independent halves (X28 to X30). Only 12 to 17% of false groups replicate.
  - **The core question works on penguins (X31).** Inside each sex the system finds all 3 species (pooled data: 1 of 3), and the levels transfer across sexes 8/8.
  - **Human Activity Recognition (X34):** in all 6 people tested, the system finds MOVING against STILL with no labels, and that level holds between every pair of people. The finer activities appear in 3 of 6 people.
  - **Crossed versus nested (X35, X36):** removing a branch that cuts across the levels (sex) reveals them (penguins 1 → 3 of 3 species). Removing one the levels sit inside (island) destroys them.
  - **Scaling bug, E29 (X43 to X49):** standardising each feature hides groups that live in one feature (0 of 72 found at 6 to 8 apart in 10 to 22 features). A nearest-neighbour noise scale (`scale='nn'`) finds 52 of 72. On real data at seed 8101 it gave 10/43 classes with 4 false, against 13/43 with 12; over 3 seeds the two scales are about equal (X74). Its extra made-up false groups are rings in 10 features, which the sd scale had been hiding (E14). Owner's choice; not the default yet.
  - **Strongest result of loop 5, the evidence count (X61 to X63):** each level gets agrees + replicated + island. A count of at least 2 keeps 28/47 real and 1/18 false on the real panel (2 seeds), and 59/59 real and 7/50 shape artefacts on made-up data. **But as a filter it halves the classes found** (X68: 6/43 classes with 1 false group, against 13/43 with 12). Wine and seeds are "tendencies" and are lost. Ranking or filter is the owner's choice.
  - **Best single evidence, scale agreement (X53, X55):** run with both scales and keep the groups that both find. On the real panel, 37 real and 0 false over 2 seeds. "Survives a reasonable change" may be the definition of a level ([generality] candidate).
  - **20 Newsgroups (X42, X56, X57):** with short posts, groups are either pure but small or big and mixed (1 of 20 newsgroups softly found). With long posts (≥ 100 words), 4 of 20, Mideast 96% pure and catching 83%. For the news archive, use full articles.
  - **HAR evidence (X64):** across 10 people, groups with evidence ≥ 2 are 30 real and 0 false.
  - **Dip island inside the evidence count (X71, clean after E31):** 9/43 classes with 1 false, against 6/43 with 1 false for one-hump. Recommended for the owner.
  - Definition question for the owner (X26): a level as "not one Gaussian" (finds real overlapping classes, plus shape artefacts) or as "more than one hump" (no artefacts, but misses most real classes)?

**System version 1.1 built (05:00 to 05:11, owner: "make it work somehow, documentation is everything"):** [docs/SYSTEM.md](SYSTEM.md). Every part is tagged **[generality]** (thought through together before experimenting) or **[experiment]** (my fixes). One entry point is `code/system/levels_v1.py` `find_levels`.
- Works: one Gaussian 0 false; groups 5+ noise units apart in 10+ features all found; planted levels 90 to 100%.
- Fails: 2-feature rings, spirals and curves; anything below about 4 to 5 noise units (frogs).
- Zoo: mammals, then cold-blooded water vertebrates against birds and arthropods.
- Rejected: v1.2 (E24). **For the owner:** read SYSTEM.md section 6 and decide which [experiment] items become [generality].

**Loop 4 running:** [loop-plan-4-2026-12-22.md](loop-plan-4-2026-12-22.md) (published methods versus ours, the Zoo failure, a better mammal data set). **Loop 3 (from 04:22):** [loop-plan-3-2026-12-22.md](loop-plan-3-2026-12-22.md), under the new rule LAB-RULES §1b (research each component first, then plan, build, validate on everything, trace every error to a component in [Component-Map.md](Component-Map.md)). Main job: C8 "what counts as a level", error class E4 "real levels without borders"; research card [C8-level-evidence](component-research/C8-level-evidence.md) (sc-SHC, CHOIR, barcode gap, GMYC). **Loop 3 closed 04:45, R0 to R5 all done**; conclusions and the proposed next tasks N1 to N4 are at the end of the loop plan. In short: the border check has a blind spot in many features, hidden by the old made-up data (now fixed with a borderless validation set); border, change of process and whole-tree switch each win a different case; frog species sit 3 to 4 noise units apart, below the 5 to 6 detection limit, so no rule can find them; PCA to the noise edge is the one clean improvement (limit 5 → 4 in 10+ features). **Loop 2 (V1 to V4, V6, V7 done; V5 on Kaggle, collected in loop 3 as R0):** see [loop-plan-2-2026-12-22.md](loop-plan-2-2026-12-22.md), built from [survey 12](survey-12-kimes-tendencies-superposition.md): our box rule = Kimes SHC2₂ + a border check (spread = 1 − Kimes CI exactly); offline, the border cuts empty false boxes from about 30% to about 1% at almost no cost on planted data; frogs show levels as tendencies without borders, so new instruments are added, the rule is not loosened. Loop 2 so far: V1 gap5 width by features; V2 level spectrum sensitive but not calibrated; V3 a crossing grouping is invisible to one tree and comes back after peeling; V4 on frogs species is a real, data-limited tendency while no unlabelled cut repeats; V6 unequal spreads hurt every method, Ward least; V7 closed Markov levels found by refining on block totals. V5 (detection limit) on Kaggle. Details: [dev-instruments.md](dev-instruments.md). **Loop 1 (finished):** see [loop-plan-2026-12-22.md](loop-plan-2026-12-22.md) for the task list and its status table. Development only, no locks. Latest: round 11 done (published methods on frogs; our rule finds fewest species, Kimes most; nobody above 2 of 10), round 12 done and confirmed (gap5 width 2.0 keeps 92% of boxes with 8 bridges vs 78 to 81%, at 4.2 to 4.6% false boxes on empty shapes, 5.8% at 5 features, mostly spirals). **Loop stopped about 03:25 with T1 to T7 done.** Next candidates: width per feature count for gap5; harder Markov chain (I12); detection-limit map (I15); I13/I14 after A10 and A11.

**Waiting on the owner:** (1) pass marks for A10, after development; (2) whether reading word vectors from a trained model breaks "no neural networks in version 1"; (3) whether to use product-export data as a development branch; (4) marks for the A11 draft; (5) idea I14: keep the bird data as the reserved test, or use its diet/habitat labels for development and choose a new test set once written.

---

## Copy of section 0 as it stood at 19:40 on 2026-12-22, before the full rewrite

### (old) 0. Resume here
*Rewritten 2026-12-22 13:05 at the owner's request. Earlier versions: [docs/handoff-section0-archive-2026-12-22.md](handoff-section0-archive-2026-12-22.md).*

**Start of every session (SESSION-PROTOCOL.md):**
1. Read this section.
2. Read **LAB-RULES.md in full** from disk (rules drifted out of context today; see the audit).
3. Read the top of [the notebook](Lab-Notebook.md).
4. Run `code/lab.py check`.
5. Check Kaggle: `code/kaggle_run.py status levels-dev-outpanel3`.

### The deal with the owner (said at the start of loop 5, repeated 12:31 and 12:37)
Freedom to try anything, **on one condition: everything is documented**, every experiment, every decision, every result written back into the research. Breaking this is the worst failure in this lab. After each experiment, update **all** of:

| # | Record |
|---|---|
| 1 | the log, [experiment-log-loop5.md](experiment-log-loop5.md) (predictions first, then result and verdict) |
| 2 | **its own ledger row**, [Results-Ledger.md, one row per experiment](Results-Ledger.md#loop-5-one-row-per-experiment-written-2026-12-22-from-1237-one-by-one-from-the-log) (helper: `code/records/add_ledger_rows.py <rows file>`) |
| 3 | the research card it used: add to its "What the experiments showed" table; card index [component-research/README.md](component-research/README.md) |
| 4 | [SYSTEM.md](SYSTEM.md) options table and the `levels_v1.py` docstring, if code changed |
| 5 | [Hypotheses.md](Hypotheses.md), [Ideas-Queue.md](Ideas-Queue.md), [Component-Map.md](Component-Map.md) errors |
| 6 | [decisions-log.md](decisions-log.md), [Lab-Notebook.md](Lab-Notebook.md) |
| 7 | this section 0, then `code/lab.py check` |

Every new experiment first gets `experiments/A1N-name/PREREGISTRATION.md`: predictions with ranges, pass marks, what each outcome means, a **Critic / pre-mortem** section, and a research card answering the 4 rule-1b questions with source tags. Clock times from `date` only.

### Where we are
- **System:** v1.3 ([SYSTEM.md](SYSTEM.md); `code/system/levels_v1.py`, `find_levels`). Ward tree + Kimes-style luck test against a Gaussian with the node's eigenvalues, Meinshausen bar, both views (`dirs='both'`). Labels: island, replicated, agrees; evidence 0 to 3.
- **Development panel (9 sets):** seed 8101, 11/43 classes with 8 false groups; 3 seeds, 34/129 with 23 false.
- **Fresh sets (X77):** the evidence filter removed only 15 of 38 false groups (39%, 95% CI 24 to 57%). The panel result did not carry over.
- **Across branches:** mutual transfer let 0 of 64 false groups through (3 data sets; CI 0 to 6%), and 77/183 real DSA groups (42%, CI 35 to 50%). This is the core question working, in development.
- **What limits the system (X93, X94, E35):** the tree stops early because the luck test lacks power on overlapping, elongated classes (penguins Adelie + Chinstrap p 0.06 to 0.31), not because of the bar. A more powerful statistic (gmm, X95) breaks calibration unless paired with a realistic luck model (X96: penguins 3/3, 0 false, but 52 false elsewhere).
- **Nothing is locked or tested.** Every loop-5 figure is development.

### State of the records (checked 13:05)
- Ledger: 103 per-experiment rows, X1 to X98, checked against every log heading (12:40).
- Documents brought up to date 19:30 to 19:36: experiments index (all 103 loop-5 experiments, one row each), loop-5 log summary (items 9 to 16), SYSTEM.md ("Where v1.3 stands", limits 4 to 8), research plan (stages 5 to 7), component map (E36, E37), A10, A11, where-we-are, folder README, Memory.md, decisions log, loops.md, session protocol, COLLEGE.md.
- Research cards: every card C1 to C16 now ends with "What the experiments showed" (C9 to C14 at 12:58, C1 to C8c at 19:26, C15 and C16 by the other session). C2, C3, C5, C6 were never written.
- `lab.py check`: all records agree.

### In progress
- **A12 on Kaggle** (`levels-dev-battery`, sent 19:24): v1.3, not told k, on the 32 development sets of the Gagolewski battery, plus baselines and the failure trace F0 to F5. Plan and predictions P1 to P7: [PREREGISTRATION.md](../experiments/A12-benchmark-battery/PREREGISTRATION.md). **Expected about 1 to 1½ hours**, from timings at 19:23 (Ward 1.5 s at 8,000 points; `find_levels` 14 s at 2,000 points with 10 groups; big sets 10 to 25 min each on one processor, 4 in parallel).
  - Check: `code/kaggle_run.py status levels-dev-battery`. When complete: `code/kaggle_run.py fetch levels-dev-battery a12`, judge P1 to P7 as written, classify failures, then the component behind the largest class ([loop plan 5](loop-plan-5-target-2026-12-22.md)).
  - `kaggle_run.py` cannot cancel a run; to stop it, the owner uses the Kaggle page.
- X98 done (fetched 19:20 on the owner's "continue"): the deeper tier adds 4 classes but 19 false groups on the fresh sets; AD3 failed.

### Next steps, in order
1. Judge A12 when it finishes ([plan, P1 to P7](../experiments/A12-benchmark-battery/PREREGISTRATION.md)), from this folder:
   - sent 19:24 with `code/kaggle_run.py push levels-dev-battery A12-benchmark-battery a12+system 8101 1 battery.py internet`
   - then `code/kaggle_run.py fetch levels-dev-battery a12`; classify failures F1 to F5; carry on with the component behind the largest class ([loop plan 5](loop-plan-5-target-2026-12-22.md)). Never open the 29 held-out sets.
   The T1 mark is set (99%, 13:22). Before 13:11 this step read: **Owner picks the benchmark targets and sets their pass marks** ([survey 13](survey-13-benchmarks-and-targets.md)). Proposed:
   - T2, calibration on 6 kinds of empty data (suggested first);
   - T1, the Gagolewski battery (61 sets, 81 labellings) **without being told k**, against the k-given leader Genie (repository AGPL-3: check before use);
   - T3, a levels-across-branches benchmark (none exists; we would build it).
   Goal-directed loop work starts only after the owner sets the marks (LAB-RULES §11).
3. Re-check cards C1 to C8c for results written back.

### Waiting on the owner
- Benchmark targets T2 and T3: order and pass marks (T1 is set: 99%).
- Decisions (a) to (g): end of the "Read this first" page of the log. (h): show a labelled "deeper, mixture-supported" tier (X97b)?
- Two-tier transfer report (mutual strict, IGP lenient; X87, card C9).
- Soft-score thresholds (purity 0.7, coverage 0.5) are mine, not agreed.
- Leiden comparison needs an install: ask first.
- Older: A10 pass marks; word vectors and the "no neural networks" rule; product-export data.

### Where every record is
| Record | File |
|---|---|
| Every experiment, its own row with figures | [Results-Ledger.md, one row per experiment](Results-Ledger.md#loop-5-one-row-per-experiment-written-2026-12-22-from-1237-one-by-one-from-the-log) |
| Every experiment, index to log lines | [Results-Ledger.md, loop 5 index](Results-Ledger.md#loop-5-experiment-index-added-2026-12-22-1235) |
| Every research card and what it showed | [docs/component-research/README.md](component-research/README.md) |
| Every decision, owner and session | [docs/decisions-log.md](decisions-log.md) |
| Options added today | [SYSTEM.md, last section](SYSTEM.md) |
| Claims and their status | [Hypotheses.md](Hypotheses.md), H16 to H22 |
| What to try next | [Ideas-Queue.md](Ideas-Queue.md), I16 to I21 |
| Rule breaches today | [compliance-audit-2026-12-22.md](compliance-audit-2026-12-22.md) |
| Benchmarks and targets | [survey 13](survey-13-benchmarks-and-targets.md) |
| Every loop started, the current loop prompt, how to restart it, every Kaggle run | [docs/loops.md](loops.md) |

### Loop 5 since 09:50, in brief (every number is in the ledger)
| Exp | What | Outcome |
|---|---|---|
| X77, X80 | Evidence count on 4 fresh sets | Overturned the panel claim |
| X78, X79, X81b | Transfer as evidence | 0 false transfers; X81b, all 4 predictions held |
| X83 to X86 | Gas drift | Method fails within batches; rejected |
| X87, X87b | IGP transfer (Kapp & Tibshirani) | Lenient: lets most false groups through |
| X88, X88b | One-hump luck model (Hennig & Lin) | Fewer shape artefacts, loses classes; option |
| X90 | Spectral on a kNN graph | 12/43 classes, 35 false (ours 11, 8) |
| X91, X91b | Our luck test on spectral splits | 0 false on 9 real sets, but 7/43 classes |
| X92, X92b | Our k, spectral's groups | 37/129, 14 false over 3 seeds (tree 34, 23) |
| X93, X94 | Inheritance bar; B = 200 check | The limit is test power, not the bar |
| X95 to X96b | Mixture likelihood-ratio statistic | Penguins 3/3 with gmm + one-hump margins; many false elsewhere |
| X97, X97b | Deeper tier = mixture extras with evidence ≥ 2 | Keeps 12/17 real (CI 44 to 90%), 8/132 false (CI 3 to 12%) |
| X98 | Same on the fresh sets | +4 classes, +19 false; AD3 failed; precision 27% (panel 60%) |

