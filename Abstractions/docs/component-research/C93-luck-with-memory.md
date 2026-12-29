# C93. A luck test for data in the order of time

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-27 after EX40 was dropped ([C92](C92-look-ahead.md), section 5). Loop: [LOOP-PREDICT](../LOOP-PREDICT.md).

**The fault it is meant to repair.** Abstractor compares a split with copies in which every item stands alone. In a time series neighbours are alike. A slow wave or a random walk therefore looks "better than luck" though it has no groups: in the trial of EX40 Abstractor invented groups in 5 of 8 such sets, the control with memory in 0 of 8. Two sets of each kind: a lead, not a result.

## 1. Research (rule 1b)
| Source | What it says | Read |
|---|---|---|
| **Prichard and Theiler 1994**, comp-gas/9405002 | copies of several series at once: every wave keeps its size and gets a new starting point, **the same for all columns**. Memory and the relation between columns stay. This is our `same_memory`; so it is **known, not ours** | [abstract] |
| **Schreiber and Schmitz 1999**, chao-dyn/9909037 | the weak spot: if the series begins and ends at different heights, the copies get false fast wiggles and the test finds things that are not there. Repair: cut the series so that its ends meet, and measure the jump | [passages] |
| Liégeois and others 2021, doi 10.1101/2021.03.30.437514 | the same copies for brain signals, beside a simpler kind: **every step depends only on the step before** (AR-1). Both led to similar conclusions there. Beating the copies can also mean "not bell-shaped" or "changes its nature", not only "groups" | [passages] |
| Kugiumtzis 1999, physics/9905021 | variants that also keep the values can fail to keep the memory | [abstract] |
| Cliff and others 2020, 2003.03887 | tests that ignore memory can be wrong up to 100% of the time | [abstract] |
| Kimes and others 2017, doi 10.1111/biom.12647 | our test at every split, for items that stand alone | [passages, from card C4] |
| Weather regimes (Strommen 2021, 2104.03196; Mukhin 2025, doi 10.1038/s41598-025-14696-4) | the same question in weather: are there groups or only slow change? No agreed definition | [abstract; passage] |

**Other ways for the same job:** take only every tenth step (loses items); shuffle blocks of steps (keeps the groups too, so it is no luck); hidden Markov models (need the number of states).
**Joined with a test at every split of a tree:** not found in these five searches; not claimed as new.
**Right component?** Yes for data in the order of time; for anything else the old luck stays.

## 2. What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| my data were so easy that nothing could be gained | EX40 | three distances: easy, medium, hard |
| several new parts at once hid the good one | EX40 | **one change only: the luck.** Same tree, same table, no looking ahead |
| in noise a false first split went on and on | EX40 | the number of invented groups is written down too, not only yes or no |
| ends at different heights spoil the copies | Schreiber 1999 | an own kind of data for it: `trend` |
| what is not bell-shaped may pass as groups | Liégeois 2021 | an own kind for it: `bursts` |
| a simpler copy may be enough | Liégeois 2021 | AR-1 as the rival |

## 3. EX41: plan
**Question:** does a luck test that keeps the memory stop Abstractor from inventing groups in time data, without losing the real ones?

**Data, made up,** 1,200 steps, 20 columns, seed **8402** (fresh; 8401 was seen in the trial), 40 sets of each kind.
| Kind | What |
|---|---|
| `easy`, `medium`, `hard` | 3 slow states with 3 fast ones inside, slow ones last 8 times as long; centres 8 and 6, 6 and 4, 4 and 3 apart (noise 1) |
| `easy2`, `medium2`, `hard2` | the same, slow ones last only twice as long |
| `white`, `memory`, `walk`, `wave` | no groups: noise, slow smooth signals, random walks, a wave |
| `trend`, `bursts` | no groups, **known weak spots:** a straight rise; signals that are quiet and then shoot up |

**Arms.** The tree and the table are the same in the last three; only the luck differs.
| Arm | Luck |
|---|---|
| ONCE | the library as it is (reference) |
| BELL | one bell curve, every item alone |
| **WAVES** | copies with the same memory (candidate) |
| STEP | every step depends only on the one before (AR-1, rival) |

**Marks, agreed by the owner 2026-12-27 12:40, before any run; they do not move**
| Mark | |
|---|---|
| **B1** | WAVES invents in at most **4 of 40** sets of **each** of `white`, `memory`, `walk`, `wave` |
| **B2** | it loses little: fit of the fast states over the six kinds with levels, WAVES minus ONCE, the whole 95% interval above **-.03** |
| **B3** | it is needed: ONCE invents in at least **12 of 40** sets of at least two of the four kinds |

All three: next step is real movement data; only after that the library, with the owner's yes. B1 missed: try STEP if it held, else back to research. B2 missed: not adopted. `trend` and `bursts` are described and do not decide.

**Predictions**
- P1: B1 60%. `white` 0 to 3, `memory` 0 to 4, `wave` 0 to 4, `walk` 0 to 8.
- P2: B2 50%. In the trial the same arm lost .03 on two sets of `x8`-like data and nothing elsewhere; small groups cost most.
- P3: B3 85%. All three together 30%.
- P4: `trend`: WAVES invents in more than 20 of 40. `bursts`: too.
- P5: STEP is about level with WAVES and better on `trend`.
- P6: on `hard` every arm finds the slow states but not the fast ones.

**Pre-mortem: how could it pass and still be wrong?** The empty kinds are bell-shaped by making, so WAVES has its own null as the exam: B1 is not a hard test, and `trend` and `bursts` show what happens outside it. Real data are rarely bell-shaped. The states jump at once; real ones slide. *Dull reasons to fail:* 19 copies are few; one unlucky copy closes a branch.

**Cost:** about 480 sets with 4 arms; from the trial of EX40 (5 s a set and arm) roughly 30 to 40 minutes on Kaggle. A trial of 2 sets a kind comes first.

## 4. Trial of EX41 (2026-12-27 12:42; 2 sets of each kind, 72 s; `results/ex41try/read41.txt`). No verdict: too few sets
| | ONCE (Abstractor) | BELL | WAVES (candidate) | STEP (rival) |
|---|---|---|---|---|
| invented groups, four deciding kinds, of 8 sets | 6 | 6 | **0** | **0** |
| the same, `trend` and `bursts`, of 4 | 2 | 3 | 0 | 1 |
| fit of the fast states, six kinds | .77 | .79 | .80 | .80 |

1. It runs; the full run would take about 24 minutes.
2. The data are hard enough now: fast states .98 on `easy`, about .6 on `hard`.
3. Abstractor invents in both sets of `memory`, `walk` and `wave`.
4. **A gap in our marks, seen now:** the fit does not punish needless pieces. The true tree has 16 groups; WAVES made 112 and 38 in the two sets of `hard2` and 40 in one of `medium2`, Abstractor 4 to 14. Part of its better fit may be paid with too many pieces. The marks stay as they are. The reader now also prints the number of groups (true: 16), described only; **this must be settled before anything goes into the library.**
5. P4 (invents in `trend`) looks wrong so far.

## 5. Result of EX41 (sent 12:45, read 2026-12-27 13:12; 480 sets, seed 8402, 26 min; `results/ex41/read41.txt`; counted again with other code: the same)
Sets of 40 without groups in which groups were invented:
| | ONCE (Abstractor) | BELL | WAVES (candidate) | STEP (rival) |
|---|---|---|---|---|
| `white` | 0 | 0 | 3 | 0 |
| `memory` | 17 | 17 | **5** | 1 |
| `walk` | **40** | 40 | **20** | 7 |
| `wave` | **39** | 37 | 2 | 28 |
| `trend` (described) | 37 | 33 | 1 | 9 |
| `bursts` (described) | 0 | 10 | 4 | 2 |

| Mark | Result |
|---|---|
| **B1** at most 4 of 40 in each of the four kinds | **NOT PASSED** (`memory` 5, `walk` 20) |
| **B2** little is lost | **PASSED**, +.003 (-.006 to +.011) |
| **B3** it is needed | **PASSED**, three kinds: 17, 40, 39 |

**So the luck with memory is not adopted.** STEP does not hold either (`walk` 7, `wave` 28).
**What is now known for sure (on these data): Abstractor must not be used on time series as it is.** It invents groups in nearly every random walk, wave and trend.

*Reading; causes marked * are not tested*
1. `walk`: *the copies join the end of the series to its beginning; a walk ends elsewhere than it began (Schreiber 1999). It was in the pre-mortem.
2. `wave`: STEP knows only the step before and cannot copy a rhythm.
3. The two fail in different places: both together invent in 4 of 40 walks, 2 waves, 1 `memory`, 0 `white`. *Seen afterwards, so a lead only, never a pass.*
4. **A false first split runs away:** in `white` two sets got 298 and 310 groups. *After a false cut the halves are no longer bells, so everything after looks real. The same as in EX40.
5. **Too many pieces:** on `hard` 63 and on `hard2` 73 groups where 16 are true, Abstractor 7. The gain in fit there (.63 against .54) is partly paid with pieces.
6. The trial (0 of 8) looked much better than the truth. Two sets a kind show only that a program runs.

*Predictions:* P1 `white` right, `wave` right, `memory` 5 (said 0 to 4) and `walk` 20 (said 0 to 8) wrong; B1 60%: no. P2 B2 50%: passed. P3 85%: right. P4 wrong for `trend` (1) and `bursts` (4). P5 wrong: STEP is worse on `trend`. P6 right.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| EX40, trial | control arm PLAIN | 0 of 8 empty sets, 11 of 14 sets with both levels | lead only |
| EX41 | does the luck with memory stop invented groups without losing real ones? | **B1 NOT PASSED** (`walk` 20, `memory` 5 of 40), B2 and B3 passed. Abstractor invents in 40 of 40 walks | not adopted; the fault of Abstractor on time series is shown |
