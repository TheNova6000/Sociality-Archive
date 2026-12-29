# A12-benchmark-battery: How well does v1.3, not told k, do on the Gagolewski battery, and which component causes each failure?

Started 2026-12-22. **State: done 2026-12-22 (development). v1.3 solved 2 of 32 sets; the best simple baseline solved 14.** Plan: [PREREGISTRATION.md](PREREGISTRATION.md).

## Development log
<!-- Every design tried, with its figure, including the failures. -->
- 13:17: stand-in on made-up data passed (sets of 200 to 300 points, under 1.5 s each).
- 19:23, timing before sending (rule 7, the X98 lesson), on made-up 2-D data: Ward 0.06 s at 2,000 points and 1.47 s at 8,000; `find_levels` 1.2 s at 990 points (0 groups) and 13.7 s at 1,995 points (10 groups). Expected: 10 to 25 min per big set on one processor; about 1 to 1½ hours in all on 4.

## What was run
<!-- Command, time, number of data sets. -->
- 19:24: `code/kaggle_run.py push levels-dev-battery A12-benchmark-battery a12+system 8101 1 battery.py internet` (version 1). 32 development sets at seed 8101, plus seeds 8102 and 8103 on the 16 smaller sets.

## Result
<!-- Copied from the result file, with intervals, beside the baselines. -->

Seed 8101, 32 development sets, not told k unless said. Source: `results/a12/kaggle-a12-battery.json`; counts recomputed from it a second way.

| Method | Solved (AR ≥ .95) | Mean AR |
|---|---|---:|
| **v1.3 (leaves)** | **2 of 32, 6% (95% CI 2 to 20%)** | **.32** |
| v1.3, first split only | 1 of 32 (1 to 16%) | .21 |
| HDBSCAN, smallest group 1% | 14 (28 to 61%) | .78 |
| HDBSCAN, default | 11 (20 to 52%) | .65 |
| Spectral, relative gap | 11 (20 to 52%) | .58 |
| k-means + silhouette | 8 | .56 |
| Gaussian mixture + BIC | 6 (9 to 35%) | .51 |
| Spectral, largest gap | 5 (7 to 32%) | .34 |
| Ward + Calinski-Harabasz | 5 | .44 |
| *Told k:* Ward / single linkage | 7 / 12 | .57 / .47 |
| *Told k:* Lumbermark, its best setting here (f0.25, M5; picked afterwards) | 22 | .92 |

**Failures by class** (score, groups returned / true groups)
| Class | Sets | Which |
|---|---:|---|
| F0 solved | 2 | twodiamonds, x1 |
| F1 scale | 2 | chameleon_t5 .00 (1/6), mk3 .86 (3/3) |
| F2 builder | 13 | square .00, stripes .13, chameleon_t4 .37, chameleon_t8 .45, chainlink .18, atom .00, ring .00, ring_noisy .00, ring_outliers .00, labirynth .23, mk2 .01, mk4 .67, isolation .01 |
| F3 no tree holds it | 4 | s3 .00 (1/15), s4 .33 (12/15), parabolic .38 (9/4), graph .44 (14/10) |
| F4 stops early | 7 | s1 .25 (9/15), a1 .13 (5/20), a2 .09 (7/35), a3 .17 (21/50), target .00 (1/6), x2 .91 (3/4), x3 .00 (1/4) |
| F5 splits too far or wrongly | 4 | s2 .90 (15/15), engytime .83 (2/2), windows .13 (16/5), mk1 .93 (3/3) |

The other seeds changed little: of the 16 small sets, only mk1 crossed .95 (.93, then .97 and .97).

## Predictions: held or failed
| | Predicted | Found | Verdict |
|---|---|---|---|
| P1 | v1.3 solves 2 to 8 | 2 | Held, at the bottom edge |
| P2 | mean AR .35 to .60 | .32 | **Failed** |
| P3 | Genie, told k: mean .78 to .92, solves 14 to 22 | no Genie scores | **Not judged**, our bug (see Amendments) |
| P4 | the best method not told k beats v1.3 and is an HDBSCAN | HDBSCAN 1%: 14 against 2 | Held |
| P5 | F2 the largest class, 9 to 18 | 13 | Held |
| P6 | F5 outnumbers F4 | 4 against 7 | **Failed** |
| P7 | mean AR ≥ .70 on a1 to a3 and s1 to s4 | .27 | **Failed badly** |

## What we learned, and the next question
- **One failed test loses everything below it.** The search goes top-down and stops at the first split that does not beat luck. On s1 the half of 2,294 points was split almost perfectly; the half of 2,706 failed one test, so about 8 groups stayed in one lump (AR .25, though our tree holds the 15 groups at .98). a1 has the same (1,800 of 3,000 points) and a3 (2,856 of 7,500).
- **On 9 of 32 sets the very first test failed**, so nothing was returned: square, s3, chameleon_t5, target, atom, ring, ring_noisy, ring_outliers, x3.
- *Not tested:* why the test fails there. Our guess is that many groups side by side look like one wide blob when cut in two.
- **The methods fail on different sets.** Picking the right method each time would solve 19 of 32 without k. That pick used the labels, so it is a ceiling.
- **Next question (the owner's direction):** stop relying on one method; let several propose and build a judge. Card [C17](../../docs/component-research/C17-many-methods-one-judge.md).

## What this does not show
- Development sets, one main seed, related families: the intervals are too narrow.
- A bug in v1.3 or in the read-out has not been fully ruled out; the saved output and the code agree with the "stops early" explanation.
- Nothing about levels across branches: the benchmark scores one flat grouping.

## Amendments
<!-- Dated, with the reason. -->
- **2026-12-22: Genie's scores are missing (our bug).** `battery.py` looked for columns starting `Genie_0.3`; the authors' script names them `Genie_G0.3`. No other score uses that name. The name is corrected in the program; Genie has not been rerun, so P3 stays not judged.
