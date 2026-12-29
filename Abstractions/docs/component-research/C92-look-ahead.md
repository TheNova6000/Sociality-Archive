# C92. Looking ahead: group items by where they will be

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-27. First component of [LOOP-PREDICT](../LOOP-PREDICT.md); the idea comes from JEPA ([C91](C91-jepa-prediction-as-the-ladder.md)).

## 1. Research (rule 1b)
**The same component elsewhere.** Molecule simulation has had this problem for years: a molecule shakes fast and changes its shape slowly. The method is called TICA (time-lagged independent component analysis): give all directions the same spread, then take the eigenvectors of the covariance between now and later.

| Source | What it says | Read |
|---|---|---|
| Schultze and Grubmüller 2021, doi 10.1021/acs.jctc.1c00273 | **TICA on pure random walks gives smooth waves and even clusters** that look like those of real proteins. Slow is not the same as real | [passages, abstract] |
| Lorpaiboon and others 2020, 2007.08027 (IVAC) | one distance ahead is fragile: large errors when it is too short or too long. **Take several distances together** | [passages] |
| Pérez-Hernández and others 2013, doi 10.1063/1.4811489 | TICA as the way to slow directions for Markov models | [abstract] |
| McGibbon and Pande 2015, doi 10.1063/1.4916292 | check slow directions on data not used to find them | [abstract] |
| Röblitz and Weber 2013, doi 10.1007/s11634-013-0134-6 (PCCA+) | groups from the slow eigenvectors | [title only] |
| Huang and others 2009, doi 10.1142/9789814295291_0025 | grouping states is the same as looking at coarser time; models at several resolutions | [abstract] |
| Schreiber and Schmitz 1996, doi 10.1103/physrevlett.77.635 | copies of a time series that keep its memory and lose everything else | [abstract] |
| Harris 2020, doi 10.1101/2020.11.29.402719 | two slow signals look related by chance; ordinary tests are fooled | [abstract] |
| Kinetic map (weights = how well a direction predicts itself) | distance between items in slow directions | [known, not re-read] |

**Other ways for the same job:** hidden Markov models (need the number of states); a moving average and then groups (very simple: **our main rival**); a trained JEPA (neural network, out).
**Proven?** In molecules yes. For levels with a luck test at every split: **not found** in this search of three queries; no claim that it is new.
**Is it the right component?** Yes for data with an order of time. Useless for a table without one.

## 2. What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| clusters appear in random walks | Schultze 2021 | **shuffling the time is not enough as luck** (that was the plan in C91). Copies must keep the memory and lose the groups |
| one distance is fragile | IVAC | directions from 1, 2, 4 and 8 steps together |
| the entropy ladder melts everything | C40, C91 | the guard: every direction gets spread 1 first |
| closure and prediction each see half | look73 | an item's predicted place is what the group must keep; closure itself is measured later |
| one unlucky draw closes a branch | EX39 | not changed here; written down |
| a simple mean often wins | look103, look107 | the moving average is a full rival, not a footnote |

## 3. The method, in five steps (`code/predict/predict.py`)
1. **Guard.** Every direction of the data gets spread 1 (SVD).
2. **Look ahead.** C(t) = how much the place now says about the place t steps later. Eigenvectors of the mean of C(1), C(2), C(4), C(8) are the directions.
3. **Fade.** For t = 1, 2, 4, 8 ... every direction has a number r(t): 1 = predicts itself fully, 0 = not. A direction stays at t only if r(t) beats 19 copies with shuffled time. An item's place times r(t) is **its predicted place t steps ahead**.
4. **Climb down.** Start at the farthest t. Take Ward's highest split of the predicted places. If it is real, split and go on inside; if not, look less far ahead.
5. **Luck.** A split is real only if it beats 19 copies **with the same memory but without groups**: the waves of the series keep their size, their starting points are drawn anew (the same for all columns). What was split already is taken out first.

*Example:* moving or resting changes every hour, arm up or down every second. One minute ahead, only "moving or resting" can be predicted. So it is the higher level.

## 4. EX40: plan
**Question:** does looking ahead find two levels in time data, and invent none where there are none?

**Data, made up** (1,200 steps, 20 columns, noise 1): 3 slow states, inside each 3 fast ones (stay 10 steps on average). Slow centres 8 apart, fast ones 6. Development seed **8401** (seeds from 9000 on are for locked tests), 40 sets of each kind.
| Kind | What |
|---|---|
| `x1`, `x2`, `x4`, `x8`, `x16` | the slow states last 1, 2, 4, 8, 16 times as long as the fast ones |
| `noisy` | x8 with 40 more columns of pure noise |
| `drift` | x8 with 5 more columns that wander slowly and mean nothing |
| `white`, `memory`, `walk`, `wave` | **no groups:** noise; smooth slow signals; random walks; a daily wave |

**Arms**
| Arm | What | Tells |
|---|---|---|
| **AHEAD** | the method above | |
| ONCE | Abstractor as it is | what we have today |
| PLAIN | all columns, no looking ahead, luck with memory | is it the prediction, or only the better luck? |
| **SMOOTH** | moving average over 64, 16, 4, 1 steps, same climb, same luck | the simple rival |
| BELL | AHEAD with the old luck (one bell curve) | is the new luck needed? |

**Marks, agreed by the owner 2026-12-27 12:32, before any run; they do not move**
| Mark | |
|---|---|
| **A1** | AHEAD finds both levels (fit .9 or more for each) on at least **32 of 40** sets of `x8` |
| **A2** | AHEAD invents groups in at most **4 of 40** sets of **each** of the four empty kinds |
| **A3** | fit of the fast states over all seven kinds with levels: AHEAD minus the **better** of ONCE and SMOOTH, 95% interval above 0 |

All three: it goes on to movement data. A2 missed: the luck is repaired first. A3 missed: the simple rival is taken, and we say so. **Nothing goes into the library from made-up data alone.**

**Predictions**
- P1: A1 passes, 60%. Range 24 to 38 of 40.
- P2: A2 passes for `white` 95%, `memory` 80%, `wave` 75%, `walk` 50%; all four 40%.
- P3: A3 passes, 35%. SMOOTH is strong, because it uses neighbours in time and AHEAD looks only at the present step.
- P4: at `x1` the two levels are not told apart by time; at `x2` hardly.
- P5: BELL invents in `memory` and `walk` in more than half of the sets.
- P6: `drift` costs AHEAD more than `noisy` does.

**Pre-mortem: how could it pass and still be wrong?** The made-up states jump, real ones slide. Our copies have bell-shaped values, so anything not bell-shaped (steps, spikes) may pass as "groups". A long series has few slow changes: at `x16` about seven, so the slow level rests on little. The settings 8 and 6 were chosen by thought so that single steps can be told apart; at smaller distances the present step alone cannot do it, whatever the method. *How could it fail for a dull reason?* The wrap from the last step to the first makes a jump in the copies of `walk`; too few items in a small group.

**Cost:** not known yet. A trial of 2 sets of each kind on Kaggle tells the time before the full run.

## 5. Trial of EX40 (2026-12-27 12:35; 2 sets of each kind, 110 s; `results/ex40try/read40.txt`). No verdict: too few sets
| | AHEAD | ONCE (Abstractor) | PLAIN (new luck only) | SMOOTH |
|---|---|---|---|---|
| fit of the fast states, seven kinds, mean gain of AHEAD over it | | -.234 | -.228 | +.005 |
| both levels found, of 14 | 4 | 12 | 11 | 0 |
| empty sets with invented groups, of 8 | 4 | 5 | **0** | 2 |

The full run would take about 37 minutes.
**What the trial shows about the plan (causes marked * are my reading, not tested)**
1. **The data are too easy.** Abstractor alone reaches .96 on six of seven kinds, so there is almost nothing to gain and A3 can hardly be passed. My mistake in the plan: I chose the distances so that single steps can be told apart, and forgot that Abstractor then needs no time.
2. **AHEAD invents in plain noise** (32 groups in one of two sets). *One direction beat the shuffled copies by chance. After a first false split each half is no longer a bell, so the next splits look real too.
3. **AHEAD cuts wrong at far distances** (`x8`, set 1: fit .52 where Abstractor has 1.00). *Far ahead there are few changes, so chance directions look slow, and the climb splits there first and cannot take it back.
4. **`drift`: nothing found** in both sets. The meaningless slow columns take over, the known weak spot of JEPA (Sobal 2022).
5. **A good sign that was not the question: PLAIN**, Abstractor's way with the luck that keeps memory, invented nothing in 8 empty sets and found almost as much (11 of 14). Abstractor itself invented in 5 of 8 of these time series: its luck test does not know that neighbouring steps are alike. Two sets a kind, so a lead only.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| EX40, trial only | does looking ahead find levels and invent none? | no verdict; clearly behind Abstractor (-.23), and the data were too easy | **dropped by the owner 2026-12-27 12:40, a miss.** Its control goes on as [C93](C93-luck-with-memory.md) |
