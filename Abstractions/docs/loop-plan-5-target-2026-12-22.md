# Loop plan 5: the same loop, now aimed at a target (2026-12-22, 13:17)

> **Guide.** *What:* Record of past work. *Use it when* you ask how a result came about. *Watch out:* history: read, do not rewrite.

**The owner's words:** "run our system on the bench mark and then we will keep a target follow all the research first implementation and start the loop dont remove all the previous plans just update the plans according to target … catogerise classify the errors and back track them to architectural decisions and components".

Nothing earlier is removed. Loop plans 1 to 4, the ideas queue and the other targets stay; this page says **in which order they serve the target**. The method is unchanged: LAB-RULES §1b.

## The target
**T1 (survey 13): the Gagolewski battery, 61 sets, without being told k.** The figures to beat, all from methods that **are** told k (card [C15](component-research/C15-one-partition-from-a-tree.md)): Genie solves 35 of 61 with mean AR .85; Lumbermark (2026) is slightly better.
- **The mark, set by the owner at 13:22, before any score: 99%.** Their words: "lets target 99% i know its hard dead hard but still lets try".
  - Read here as **99% of sets solved** (AR ≥ .95), without being told k. With 61 sets that means all 61; on the locked run, all 29 held-out sets. *This reading is the session's; the owner can change it to mean AR ≥ .99 before the lock.*
  - For scale: Genie, told k, solves 35 of 61 (57%). Taking the best method for each set, told k and chosen by looking at the labels, solves 53 of 61 (87%). **99% is beyond anything published that we have read.**
  - The mark does not move after a result. If we fall short, the result is "failed at 99%, reached x%".
- **Steps on the way** (progress markers proposed by the session, not pass marks): (1) beat every method that is not told k; (2) 57%, level with Genie; (3) 87%, level with the best-of-all-methods oracle; (4) 99%.
- **Main risk:** a mark this high tempts us to add a special rule per data set. So a change must name a general cause, must hold on the real panel and the controls, and is never justified by one set alone.
- T2 (calibration) becomes a **guard**: no change is adopted if it adds false groups on one Gaussian. T3 (levels across branches) stays the long-term contribution.

## The cycle, one turn per component
1. **Baseline and trace.** Score the 32 development sets; put every failure in a class F1 to F5; each class names a component.
2. **Pick** the component behind the most failures.
3. **Research** it: a card with the four questions of rule 1b.
4. **Pre-register**: an experiment page with ranges and a pre-mortem.
5. **Build** it as a switch in `levels_v1.py`; the default stays v1.3.
6. **Validate** on the 32 sets, the 9-set real panel, and the made-up controls. A gain on the battery that loses the panel or the calibration is not adopted.
7. **Trace again**: which failures moved, and which new ones appeared.
8. **Record**: the seven records of SESSION-PROTOCOL.

**Held-out sets:** 29, never loaded by any program until one locked run, after the owner sets the marks.

## Tasks
| # | Task | Status |
|---|---|---|
| G0 | A12: baseline and trace on the 32 development sets | **done: 2 of 32; F2 13, F4 7** |
| G1 | Owner sets the target mark | **done 13:22: 99%** |
| G2 | Many methods, one judge (the owner's direction after A12): card C17, then A13 | **card written; A13 to be pre-registered** |
| G3 | Repeat G2 with the next largest class | |
| G4 | Lock and run the 29 held-out sets once | needs G1 |

## How the earlier plans serve the target
| Earlier item | Role now |
|---|---|
| X98 and the deeper tier (I17) | X98 finished by itself and was judged 19:20 on the owner's "continue": +4 classes, +19 false on fresh sets (AD3 failed). The tier adds groups, which T1 punishes, so it is not part of T1 |
| I2, boxes that are long, curved or of unequal density (H4: Ward favours round boxes) | **Moves up**: the battery is made of these |
| E14, E34 (rings and curves pass the luck test) | **Moves up**: C4 candidates if F5 is large |
| I19 (keep the tree, redraw with a kNN graph), C11, C12 | Candidate builders for G2, already partly tested |
| E35 (the luck test lacks power) | Next if F4 is large |
| I20, I13, I14, I5, I6, T3 | Kept, not worked on during T1 |
