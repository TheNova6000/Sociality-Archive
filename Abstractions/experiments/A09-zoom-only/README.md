# A09-zoom-only: Can we find the real levels of nested data, and say "none" when there are none?

Started 2026-12-21. **State: done 2026-12-21. PASSED on made-up data: 94.6% right with levels, false levels on 0.7% of empty data.** Plan: [PREREGISTRATION.md](PREREGISTRATION.md).

## Development log
All on made-up data. "Right" is defined in the plan. Output: `results/a09/dev*` and `log-*`.

| Round | What | With levels, right | Empty, right |
|---|---|---:|---:|
| 1 | Ward + both luck models + raw strength (best of 24 designs) | 98% of 60 | 97% of 160 |
| 2 | Same design, easy settings, new seeds | 57 / 60 | 380 / 400 |
| 2 | Gap statistic on Ward, one answer / every peak | 19 / 60, 24 / 60 | 296 / 400, 174 / 400 |
| 3 | Same design, 99 luck runs, 5% strictness | 223 / 240 | 390 / 400 |
| 3 | Stricter: 2% | 217 / 240 | 395 / 400 |
| 4 | **Fixed cutoff 0.85, no luck check** (tuned on round 3's data) | 97.1% of 240 | 95.8% of 400 |

**Kaggle trial (seed 4000, quarter size, still development).** Source: `results/a09/kaggle-trial-4000.json`.

| Rule | With levels (familiar + new) | False levels, familiar | False levels, new |
|---|---:|---:|---:|
| Luck check | 174 / 180 | 10 / 240 | 10 / 120 |
| Fixed cutoff | 177 / 180 | 13 / 240 | 0 / 120 |
| **Both** (thought of after seeing this trial) | 174 / 180 | 3 / 240 | 0 / 120 |

The luck check was fooled mostly by the triangle shape (8 of 40), the cutoff by long flat boxes (9 of 30). They fail on different shapes, which is why requiring both helps. "Both" was worked out from the saved finds.

**Where our design fails (round 2):** boxes 3 apart in 2 features (3 / 30), levels only 2.5 times apart in size (39 / 60), unequal box sizes (45 / 60). False levels appear most on ring and skewed shapes (up to 16%).

**Tried and dropped**
- Annealing: ranked the true levels first as often as Ward (59 / 60 against 60 / 60) but took 39 seconds against 0.7. With the luck check it hit a 7-minute limit and gave no figures.
- Bertoni & Valentini 2007, in our own version: 0 right in round 1. It has no "none" answer, and our version may not be a fair copy, so it is left out of the test and nothing is claimed about the published method.
- Strictness of 1 to 3%: fewer false levels, but more third levels missed.

## What was run
Kaggle, private notebook `levels-test-a09`, seed 9000, full size, once: 2,760 data sets in 26 minutes on 4 processors. Source: `results/a09/kaggle-test-9000.json`. A sample of rows was recomputed on the laptop with other library versions (`code/check_a09.py`, output in `results/a09/log-check-test.txt`).

## Result
"Right" with a 95% interval.

| Rule | Familiar, with levels (480) | Familiar, empty (1,320) | New, with levels (240) | New, empty (480) | Hard, with levels (240) |
|---|---:|---:|---:|---:|---:|
| **Both rules (the one tested)** | **94.6%** (92.2 to 96.3) | **99.3%** (98.7 to 99.6) | 97.5% | 100% | 63.8% |
| Fixed cutoff alone | 98.3% (96.7 to 99.2) | 96.5% (95.4 to 97.4) | 100% | 100% | 71.2% |
| Luck check alone | 95.0% (92.7 to 96.6) | 97.0% (95.9 to 97.8) | 97.5% | 100% | 65.8% |
| Gap statistic, every peak | 48.1% | 42.7% | 41.7% | 94.4% | 39.2% |
| Gap statistic, one answer | 30.4% | 77.7% | 33.3% | 100% | 27.5% |

**Marks**
- At least 90% right with levels: **passed** (94.6%).
- False levels on at most 5% of empty data: **passed** (0.7%, 9 of 1,320).
- Both rules earn their place over the cutoff alone: **passed as written**. They are right on 2.8 points more of the empty data (1.9 to 3.7).

**The price, which the marks did not ask about:** both rules find 3.8 points fewer exact answers with levels than the cutoff alone (2.1 to 5.6). The cutoff alone would also have met the 90% and 5% marks.

**Shapes above 10% false levels:** none for both rules. For the cutoff alone, long flat boxes (20.8%) and curves (12.5%).

## Predictions: held or failed
| # | Outcome |
|---|---|
| P1 both rules, familiar | Held: 94.6%, 0.7% |
| P2 cutoff alone | **Failed narrowly**: 98.3% right, above the 94 to 98% range. False levels 3.5%, as predicted |
| P3 luck check alone | Held: 95.0%, 3.0% |
| P4 new data | First half held (0% false). **Second half failed**: luck check and cutoff were equal, both at 0% |
| P5 gap statistic under 50% | Held: 30.4% and 48.1% |
| P6 three levels harder | Held: 85.0% against 99.4% for two |

## What we learned, and the next question
1. The strength of a level, how long a grouping lasts as we zoom, is a good signal. It carried most of the result on its own.
2. The two rules trade off. The cutoff misses less; both together invent less. Which is better depends on whether a missed level or a false level costs more.
3. Nearly all misses are the third level. The luck check asks every level to beat the **best** level in luck data, and that is strict for fine levels.
4. Next: does any of this hold on **real data with known levels**?

## What this does not show
- Anything about real data, or about boxes that are long, curved or of unequal density.
- That the method travels to new shapes in general. The three new empty shapes turned out to be **too easy**: even the one-answer gap statistic got all 480 right.
- Hard settings are not solved: about a third of the exact answers are lost when boxes are close, unequal, or of similar scale.
- That we beat the gap statistic at its own job. It was built to choose one grouping, not several levels.

## Amendments
None.
