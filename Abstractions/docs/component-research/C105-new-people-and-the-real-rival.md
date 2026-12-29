# C105. New people, and the rival we had not faced

> **Guide.** *What:* Card of one component: data, rival, plan, result. *Use it when* someone asks whether the ladder is better than what exists. *Watch out:* the ladder is frozen; nothing may be tuned on these 40 people.

Opened 2026-12-27 16:28. The owner: *"Yes, plan it"*, asked about new people with the strongest older rival beside them. Follows [C103](C103-the-shorter-of-two.md) (EX48 passed) and [C100](C100-real-movement.md) (EX45: 3 of 4 marks on 16 other people). Idea I155.

## 1. New people
| | HARTH | HAR70+ |
|---|---|---|
| People | 22 adults | 18 people of 70 to 95 years, five with walking aids |
| Setting | **real life,** 90 to 120 minutes of a working day | about 40 minutes, half free |
| Sensors | thigh and lower back, movement in three directions, 50 a second | the same |
| Labels | 12 activities, **by experts from a camera on the chest,** agreement .96 | 7 activities, the same way |
| Licence, size | CC BY 4.0, doi 10.24432/C5NC90, 296 MB | CC BY 4.0, doi 10.24432/C5CW3D, 42 MB |

**Never used in this lab** (searched in all files). Harder than EX45: two sensors instead of three, no turning rate, no script; long sitting, short walks, and people come back to the same activity many times.

## 2. The rival: a hidden Markov model
**In plain words:** the person is in a hidden state (sitting, walking). Each state has its own typical signal and a chance to change into another. The model is older than all of us in this field and made for exactly this.
How many states? One tries 1 to 20 and takes the one with the best **BIC** (fit less a price for size), or **ICL**, which also asks that every moment belongs clearly to one state.
**Four versions,** so that it is not made weak by us: states whose columns are independent or free to move together, each with BIC and with ICL. **The mark is against the best of the four,** chosen afterwards by its score. That favours the rival.
*Known weakness:* with BIC it finds more states than there are when the data are not exactly as assumed (Pohle and others 2017, 1701.08673; Dupont and others 2024, 2411.18826) [abstracts]. That is the place where our ladder should be better, if anywhere.
*Not run:* the sticky form with a free number of states (Fox 2009, 0905.2592) and models with memory inside a state: too large for this test. This stays a limit.

## 3. Sources
| Source | What it gives | Read |
|---|---|---|
| Logacjov and others 2021, PMC8659926 | HARTH, labels, agreement; the best taught model reaches F1 .81 | [abstract, page of the data set] |
| Ustad and others 2023, PMC10006863 | HAR70+ | [abstract, page of the data set] |
| Pohle 2017; Dupont 2024 | too many states by BIC | [abstract] |

## 4. The table, fixed before any look
The recipe of EX45 without the turning rate: one row = 2 seconds; mean acceleration and log of its spread for 2 sensors x 3 directions = **12 columns**. A row counts for the score if 90% of it has one label.

## 5. EX50: plan. The ladder is frozen
| Arm | What |
|---|---|
| ONCE | Abstractor, for the comparison with the past |
| **BEST** | the ladder of EX48, unchanged (EX49 was dropped) |
| HMM-1 to HMM-4 | independent or free columns, BIC or ICL |
| KNOWN | Ward cut at the true number of activities |

**Data without states:** 2 copies of every person's table that keep its memory and lose its states.
**Trial:** the first person of each set, for faults and time only; **left out of the full run.** Full run: 21 + 17 = **38 people**, 76 copies. Seed 8410.

**Marks, proposed; they count after the owner's yes**
| Mark | |
|---|---|
| **V1** | BEST invents groups in at most **7 of 76** copies |
| **V2** | agreement with the activities (ARI): BEST not behind the **best of the four HMMs** by more than .05 (whole 95% interval over people) |
| **V3** | not behind KNOWN by more than .05 (whole 95% interval; the mark EX45 missed) |
| **V4** | at most **40** boxes a person on average |

Reported beside them: in how many copies each HMM invents states; BEST minus ONCE; the two sets apart.
**Predictions:** V1 90%, V2 35%, V3 45%, V4 65%; all four 20%.
**Pre-mortem:** (1) long sitting is not one bell: every shift of the leg is a new posture, and the ladder may cut it into many boxes; the labels punish that strongly, since sitting is most of the time. The HMMs have the same trouble. (2) Data of daily life have bursts, our known weakness (36 of 40). (3) Two sensors tell standing from shuffling badly. (4) First cuts of real people stood at 1.02 to 1.21 in EX45, close to the line; some may not be divided at all.
**What each outcome means**
| Outcome | Then |
|---|---|
| all four | the ladder is ready to be offered for Abstractor, for time data; the owner decides |
| V1 yes, V2 no | "it knows when there is nothing, the old model names better": the way is S4 of the [idea book](../IDEA-BOOK.md), one says whether, the other says what |
| V1 no | the ladder does not hold outside our own data; back to bursts |

## 6. What we learned and what it changes
| We learned | Change |
|---|---|
| all rivals so far did not know time | the one that does |
| EX45's people are seen | 40 others |

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| EX50 | new people, real rival | not run | |
