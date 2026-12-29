# Abstractions

> **Guide.** *What:* Front door of the research. *Use it when* you want to know what was asked and found. *Watch out:* newest state stands in handoff.md section 0.

Started 2026-12-21. A research thread on the **general** problem that Sociality is one case of.

*All equations of the ladder in one place: [LADDER-EQUATIONS.md](docs/LADDER-EQUATIONS.md).*
***Every idea in clear words: [the idea book](docs/IDEA-BOOK.md).***
*Why big groups break, and what a zoom must be: [survey 15](docs/survey-15-why-big-groups-break.md).*
*Newest: the two forces of a ladder, their names and laws: [survey 14](docs/survey-14-the-two-forces.md).*

## The idea in one paragraph
Sociality keeps building groups on top of groups: copies of one text become a **bundle**, reports of one happening become an **event**, events that continue each other become a **story**, stories of the same shape become a **pattern**. Each level is an *abstraction* of the one below: it forgets detail and keeps what is shared. Mathematically, each level is a **partition** (a way of splitting a set into groups), and levels that fit inside each other form a **tree**. A tree of nested groups is exactly the same thing as a special kind of distance, an **ultrametric** (Johnson 1967). So "abstraction" here has a precise meaning: *a chain of nested partitions, or equivalently one ultrametric*. Our studies so far (copies 009, events 003/010/012, the [ladder](../documentation/1-ds-math/ladder.md)) each find **one level** of that tree. This thread studies the whole tree: what theory says it can and can't do, how to score it, how to store and query it, and where real news stops being a tree.

## Why bother
- **One structure for everything.** Bundles, events, stories, domains and patterns stop being separate features and become levels of one object, which is what an AI-facing archive should expose ([project vision](../documentation/Memory.md)).
- **Going up and down is just arithmetic.** Counts at any level (papers per event, independent texts per story) are matrix products ([the-tree.md](docs/the-tree.md) §4).
- **Theory explains our trouble.** A known theorem says no single "flat" grouping rule can be fully consistent (Kleinberg 2002); allowing a tree fixes that (Carlsson & Mémoli 2010). That's part of why each of our one-level pass marks has been fragile.
- **It tells us what to test next**, without new data: do our levels actually nest? How tree-like is our data? ([experiments](experiments/README.md))

## Where it stands (2026-12-23 21:17)
- **Now:** a loop on Sociality's news only ([LOOP-NEWS](docs/LOOP-NEWS.md)). The general rebuild loop was stopped by the owner on 2026-12-24, goal not reached. Until then a loop rebuilt the system part by part ([LOOP-REBUILD](docs/LOOP-REBUILD.md)): many methods propose groupings, a learned judge picks one without labels. Goal .85 on each of three collections; best so far .837 and .852 on made-up data, .801 on the 32 benchmark sets (AR), .769 plain accuracy with AR .614 on nine real sets. Development figures; the 29 held-out sets are untouched.
- **What limits it:** choosing the right answer, above all the number of groups ([error-classes](docs/error-classes.md)). EX20 (2026-12-24): leaving category columns out lifts the judge from .763 to .803 on 1,020 made-up sets. EX21, the long run: fresh made-up .802, 32 sets .776, nine real sets .733 plain accuracy with AR .592 ([log](docs/experiment-log-ex.md)).

*Before that (2026-12-22 19:36):*
- A working level finder, **system v1.3** ([SYSTEM.md](docs/SYSTEM.md)), developed over 103 experiments in loop 5 ([index](experiments/README.md#loop-5-experiments-one-row-each-added-2026-12-22-1930)). Development figures only; nothing locked.
- **Target set by the owner (13:22):** 99% of the Gagolewski clustering battery solved without being told the number of groups ([loop plan 5](docs/loop-plan-5-target-2026-12-22.md)). Baseline A12: 2 of 32 solved, HDBSCAN 14.

## Read in this order
| File | What it holds |
|---|---|
| [handoff.md](handoff.md) | Status, what's done, what's next, how to continue |
| [SESSION-PROTOCOL.md](SESSION-PROTOCOL.md) | What every session does: start, during, end |
| [LAB-RULES.md](LAB-RULES.md) | The rules every experiment follows |
| [research-plan.md](docs/research-plan.md) | The questions, the stages and the dimensions of the problem |
| [Hypotheses.md](docs/Hypotheses.md), [Results-Ledger.md](docs/Results-Ledger.md) | Every claim and its status; every measured figure |
| [Lab-Notebook.md](docs/Lab-Notebook.md), [Ideas-Queue.md](docs/Ideas-Queue.md) | What happened, by date; what to try next |
| [Memory.md](Memory.md) | The short state of this thread and its decisions |
| [the-tree.md](docs/the-tree.md) | The maths, from sets to matrices, with one worked example |
| [survey.md](docs/survey.md) | What others proved and built; every source checked on OpenAlex |
| [survey-2-boundaries.md](docs/survey-2-boundaries.md) | Where one level ends and the next begins; order and disorder; our proposal |
| [survey-3-general.md](docs/survey-3-general.md) | Beyond news: is there a general theory of abstraction, and is it possible? |
| [survey-4-search-by-descent.md](docs/survey-4-search-by-descent.md) | Can gradient descent search for abstractions, and follow them over time? |
| [survey-5-explorer.md](docs/survey-5-explorer.md) | Can a method explore the space of abstractions by itself, and who has done it already? |
| [survey-6-missing-dimensions.md](docs/survey-6-missing-dimensions.md) | Can a system tell that its data is incomplete? Holes, missing dimensions, topology |
| [survey-7-real-data.md](docs/survey-7-real-data.md) | Testing on real data: why labels are not the truth, and which data to use |
| [survey-8-single-boxes.md](docs/survey-8-single-boxes.md) | Is one single branch a real box, and how data collection hides patterns |
| [survey-9-applications.md](docs/survey-9-applications.md) | Where an explicit, cross-validated level finder is needed: AI models, biology, medicine, data, ontologies |
| [survey-10-problem-terms.md](docs/survey-10-problem-terms.md) | The field names for our problem, what is solved, and the one open part |
| [survey-11-closure.md](docs/survey-11-closure.md) | Rosas et al. 2024 closed levels vs our order/disorder levels, and a bridge to test |
| [loop-plan-2026-12-22.md](docs/loop-plan-2026-12-22.md) | The unattended research loop: tasks, rules, status |
| [survey-12-kimes-tendencies-superposition.md](docs/survey-12-kimes-tendencies-superposition.md) | Kimes taken apart and mapped to our rule; levels without borders; stacked structures (an "FFT for groupings") |
| [loop-plan-2-2026-12-22.md](docs/loop-plan-2-2026-12-22.md) | Loop 2: new instruments from survey 12 (tendency, spectrum, peeling, detection limit) |
| [experiment-log-loop5.md](docs/experiment-log-loop5.md) | **Loop 5, the experiment loop**: every tweak tried on the system, with its result, kept or rejected |
| [SYSTEM.md](docs/SYSTEM.md) | **The level finder, system version 1**: every component tagged [generality] or [experiment], with its evidence, scorecard and limits |
| [Component-Map.md](docs/Component-Map.md) | Pipeline components, every error class traced to one, and the main job now |
| [component-research/](docs/component-research/README.md) | Research cards written before each build (LAB-RULES §1b), each ending with what the experiments showed |
| [loop-plan-5-target-2026-12-22.md](docs/loop-plan-5-target-2026-12-22.md) | The current plan: the 99% target, tasks G0 to G4, and the cycle each change goes through |
| [experiments/A12-benchmark-battery](experiments/A12-benchmark-battery/README.md) | The benchmark run: v1.3 on 32 development sets of the battery, predictions P1 to P7 |
| [Results-Ledger, one row per experiment](docs/Results-Ledger.md#loop-5-one-row-per-experiment-written-2026-12-22-from-1237-one-by-one-from-the-log) | Loop 5: every experiment X1 to X98 with its figures and verdict |
| [loops.md](docs/loops.md) | Every loop that was started, its owner's words and outcome; the loop prompt and how to restart it; every Kaggle run |
| [LOOP-REBUILD.md](docs/LOOP-REBUILD.md) | **The current loop**: goal, rules, plan and live STATE |
| [experiment-log-ex.md](docs/experiment-log-ex.md) | Every experiment from EX1 on: plan, predictions, result |
| [error-classes.md](docs/error-classes.md) | Which part loses how much, and what was tried |
| [research-log.md](docs/research-log.md), [method-map.md](docs/method-map.md) | Every search; all branches of the field, seen and unseen |
| `reports/` | Three deep-research reports of 2026-12-23 |
| [decisions-log.md](docs/decisions-log.md) | Every decision, the owner's and the session's, and what waits on the owner |
| [survey-13-benchmarks-and-targets.md](docs/survey-13-benchmarks-and-targets.md) | The field's benchmarks and the proposed targets T1 to T3 |
| [compliance-audit-2026-12-22.md](docs/compliance-audit-2026-12-22.md) | Where the rules were broken on 2026-12-22, and the fixes |
| [loop-plan-3-2026-12-22.md](docs/loop-plan-3-2026-12-22.md) | Loop 3: research first, implement, validate; main job C8 / E4 |
| [dev-instruments.md](docs/dev-instruments.md) | Loop 2 results: level spectrum, peeling, tendency and growth curve on frogs, detection limit |
| [where-we-are.md](docs/where-we-are.md) | Our existing work placed on the tree, and where the tree breaks |
| [experiments/](experiments/README.md) | One row per experiment, with its state |
| [code/](code/README.md), [results/](results/README.md) | Scripts and their output |
| [learn.md](docs/learn.md) | One-minute explanations for the viva |
| **[Abstractor/](Abstractor/README.md)** | **The owner's idea explained in full: space, matching, descent, levels, what is proven and what is not** |
| **[OWNERS-VISION.md](docs/OWNERS-VISION.md)** | **The idea of the project in the owner's own words. Read before planning** |
| [presentation-news.md](docs/presentation-news.md) | The news result in plain words: recipe, clean test, what was dropped, questions for the viva |

## Rules
The project [Rules](../documentation/Rules.md) apply unchanged: survey → pre-register → build → test; never move a pass mark; label every source by how it was read; syllabus-explainable first.
