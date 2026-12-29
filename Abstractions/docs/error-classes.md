# Which component loses which test case

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

From `code/ex/errormap.py` (EX2, EX5, EX6 and EX10 results), 2026-12-23. Uses the labels, for finding errors only. System looked at: EX5's pool (HDBSCAN 1%, mixture, k-means, own-ground; dunn; own-ground as gate), 17 of 32.

| Component | Failures | Test cases | How we know |
|---|---|---|---|
| **1. Number of groups** | **6** | chameleon_t4, isolation (own-strict has them exactly); chameleon_t8, labirynth, mk2, x2 (only a cut of a tree, chosen with the labels) | A tree holds the right groups; the pool's answers have too many or too few |
| 2. Finding the groups (proposer) | 5 | s2 (.94), s3, s4, graph, mk3 | No answer and no cut of any tree is right |
| 3. Judge | 3 | chameleon_t5, engytime, a1 | A right answer is there, dunn picks another |
| 4. "No groups" gate | 1 | x3 | k-means is right, the gate says none |
| Solved | 17 | a2, a3, s1, stripes, windows, ring_noisy, ring_outliers, chainlink, parabolic, ring, mk4, square, atom, twodiamonds, target, x1, mk1 | |

**The 9 real sets** fail almost everywhere (only the mixture on penguins reaches .95). Not sorted yet: their groups touch, and it is not known how much of that any method could find. To be done with component 2.

**Not yet known:** whether s3 and s4 *can* reach .95. Their groups overlap; if a classifier that is told the labels cannot reach it either, they are lost for every method.

## The 9 real sets: a ceiling below the goal (2026-12-23 08:35)
`code/ex/ceiling_real.py`. Plain accuracy if the best answer in the list were always picked **with the labels** (a ceiling, never a result). Classes with fewer than 10 members are missing for glass, ecoli and yeast.

| Set | EX11's judge | Best answer in the list | Classifier told the labels |
|---|---|---|---|
| iris | 0.873 | 0.967 (full 3) | 0.960 |
| wine | 0.966 | 0.966 (kmeans 3) | 0.989 |
| cancer | 0.794 | 0.931 (spectral 2) | 0.979 |
| digits | 0.802 | 0.838 (spectral 10) | 0.977 |
| seeds | 0.914 | 0.943 (full 3) | 0.938 |
| glass | 0.507 | 0.566 (kmeans 5) | 0.805 |
| ecoli | 0.774 | 0.847 (spectral 5) | 0.887 |
| yeast | 0.317 | 0.502 (ward 7) | 0.605 |
| penguins | 0.976 | 0.985 (full 3) | 0.988 |
| **Mean** | **.769** | **.838** | **.903** |

- **A perfect judge would still miss .85 here.** The new answers of number 14 (single link, trees of pieces) do not raise the ceiling: .838 as well.
- Missing .081 to the goal: at most .069 can come from the judge. The rest must come from **better answers (component 2, the proposer)**, on glass, yeast, digits and ecoli.
- Even told the labels, a classifier reaches only .605 on yeast and .805 on glass, so .85 as a mean leaves little room: the other seven sets would have to be near their own ceilings.
- These sets have now been looked at closely; nothing may be tuned on them.

## History
| Date | Component | Round | Result |
|---|---|---|---|
| 2026-12-23 06:30 | 1. Number of groups + judge + gate | 1 (EX11) | Not passed: left-out .819, rings .579 (floor .60). 32 sets .747. Main error: thin shapes cut too fine |
| 2026-12-23 09:30 | 2. Proposer, one try (cut fine, then join) | EX13 | Not adopted: raises the best possible answer by .003. On made-up data the list of answers is good enough; the choice is not |
| 2026-12-23 12:21 | 1. Number of groups + judge + gate | 2 (EX14) | Not passed: left-out .837, rings .592 (floor .60). 32 sets .745; real sets plain accuracy .742, AR .599. Main error: "one group" instead of several |
| 2026-12-23 16:27 | 1. Number of groups + judge + gate | 3 (EX15) | Two steps not adopted: .826 against .852 for EX14's judge on the same sets. **Component parked** after three rounds; EX14's judge is the base (.837 and .852 on two draws). Main error: a separate cut-off does not fit unseen families. On the 32 sets five ring sets cut into pieces cost 2.1 of 7.2 AR lost (card C36, 6b) |
| 2026-12-23 19:52 | 1. Practice data of the judge | 1 (EX16) | Not adopted: unseen tables +.061, but shapes -.012 (allowed .01). Main error: single groups with long tails are split |

## Where the AR is lost, 2026-12-23 20:56 (made-up data; explains, claims nothing)
**1. By size, from EX16's saved choices (`code/ex/look60.py`; shapes-only judge, kinds it never practised on)**
| Lost AR | 1,500 shapes | 750 tables |
|---|---|---|
| score now | .853 | .554 |
| no good answer in our list | .049 | .128 |
| **the judge picks another one** | **.099** | **.318** |
| of this: says "one group" wrongly / too few / too many / right number | .032 / .019 / .044 / .003 | .131 / .029 / .151 / .007 |

- `steps` and `long`: too many groups (.421 and .246). `overlap`, `skewed`, `bent`: "one group" too often (.261, .233, .112).

**2. Is it really the number? (`code/ex/look61.py`: a small judge, told the true number with the labels; a ceiling, not a result)**
| | Picks freely | Told the number | Within one of it | Best of all |
|---|---|---|---|---|
| 750 tables | .542 | .749 | .637 | .872 |
| 450 rings, curves, warp (left out together) | .505 | .722 | .655 | .882 |

- **Knowing the number would win back about 60% of what the judge loses.** Table 1 alone looks like "nearly all"; that is misleading, because sets where the number is right are also the easy ones.
- An answer with the true number was in the list for every one of these sets.
- Side finding: with rings, curves and warp all left out, rings fall to .334 (.620 when only rings are left out; that judge is also larger). So kinds of practice data that look alike help each other.

## Where judge D still loses (2026-12-24 01:55, `code/ex/trace18.py`, EX18's saved picks, 960 sets)
| Kind | Loss per set | Share of all loss | Part by "too many" |
|---|---|---|---|
| **`steps`** (rounded and category columns) | .462 | **20%** | .443 |
| `curves` | .312 | 13% | .195 |
| `rings` | .259 | 11% | .151 |
| `long` | .207 | 9% | .176 |
| `tails` + `drops` (single long-tailed groups) | .086, .061 | 7% | .077, .058 |

- Four kinds hold about 54% of the loss, mostly "too many". When D gives too many, half the time it gives twice the true number or more; off by one in only 25%.
- `steps`: 41 of 60 sets lose more than .2 this way, e.g. 42 groups for 3, 39 for 2. *Guess, not checked:* rounded columns make many points identical, and every combination of values looks like a tight group.
- `curves`, `rings`: single link and the entropy-like trees in many pieces. `long`: axis-parallel mixtures and k-means cut long groups in slices.
- The new practice kinds (E) repair `drops` (+.051) but cost elsewhere: -.013 (-.022 to -.004) without `drops`.
- **So repairing long tails, the proposal of 01:51, aims at 7% of the loss.** Stepped columns and thin shapes come first.

**Corrected 2026-12-24 02:15:** in `steps` the cause is category columns, not rounding (card [C42](component-research/C42-category-columns.md)).

**`rings` and `curves`, seen in EX18's saved picks (02:01):** large losses on 30 and 27 of 60 sets, "too many" on 18 each, "too few" on 12 and 9. The best answer comes from the thin-shape tree or single link; only 2 to 3 of about 200 answers come within .05 of it (median). One-group sets are 19% and 11% of the loss there.

**`long`, seen in EX18's saved picks (2026-12-24 03:55):** 24 of 60 sets lose over .2. Good answers (within .05 of the best) are held by spectral and full mixtures on 18 sets each, Ward 15, `diag` 14, k-means only 6. Being without full mixtures (over 15 columns) does not explain it: loss .173 there, .237 with them.

## After the long run EX21 (2026-12-24 07:15, judge DW)
| Collection | Score | Largest losses |
|---|---|---|
| Fresh made-up | .802 | `curves` 13%, `long` 13%, `rings` 11%, `overlap` 9%, `warp` 9% |
| 32 sets | .776 | `engytime` 1.00 (one group instead of 2), `mk4` .56, `mk2` .53, `atom` .47, `ring` .46, `ring_noisy` .45: 58% of all; mostly thin shapes in 10 to 50 pieces |
| Nine real | .733 plain accuracy, AR .592 | iris .29, cancer .21, yeast .18 below the best listed answer; ceiling .839 |

The common fault of the first two is one: **thin and ring shapes cut in pieces.** On the real sets it is another: practice that does not look like them, and answers that are not good enough.

**Why rings and curves are cut in pieces (2026-12-24 07:35, EX21's saved measures and picks, fresh sets).** 99 wrong picks with too many groups, from 38 sets. Against the right answer the picked one has: a much smaller valley between its groups (`dip_min` -5.0 spreads), far fewer methods giving exactly the same answer (`same` -6.1), but better compactness (`r2` +3.2, `ch` +2.5) and better loose agreement with other answers (`agree_near` +2.8).

Share of the other answers that the right one beats (sets with several groups):
| Kinds | `dip_min` (valley) | `agree_near` (loose agreement) | `r2` (compact) |
|---|---|---|---|
| `curves`, `rings` | **.88, .85** | **.09, .21** | .03, .09 |
| the 11 kinds beside them, without `steps`, `overlap`, `skewed` | .46 to .95 | .77 to .97 | .11 to .63 |
| `overlap`, `skewed` | .31, .40 | .83, .92 | .33, .34 |

*Reading:* loose agreement is the best guide on most kinds and points the wrong way on thin shapes; the valley is right there. No single measure is right everywhere, so the judge must first know **what kind of data** it has. On the 32 sets it fails although rings were in its practice, so more of the same practice is not enough.

**E73 (EX24, 2026-12-24 14:43):** the ladder says "one group" on sets with several groups: 180 of 960 new sets, suggested judge -.025 there. Component: entropy ladder. Open, idea I83.

**E74 (EX25, 2026-12-24 15:29):** on 47 life-like tables the judge hopes for .562 and gets .171. Component: practice data (with E70). Open; loop stopped.

**E75, E76 (EX26, 2026-12-24 17:33):** on news the unchanged system puts everything in one group (E75, repaired for news); with news groupings the best listed answer is .743, so the clues are the limit, not the choice (E76, open).

**E77 (2026-12-24 17:48):** the news scores of 012, the simple recipe and EX26 rest on saved article text (84% of the 379); new articles have it in 4%. Component: data. Open.

**E78 (look81, 2026-12-24 18:30):** with about 100 true pairs in a practice half, choosing among many recipes is mostly luck: precision .80 in practice, .72 outside. Component: choice of settings, labels. Open.

**E79 (outside review, 2026-12-24 18:44):** the 555 joins whole stories, the later sets split developments; three plain errors in the 555 (244; 336, 338, 374; 400, 406). Component: labels. The fresh set is repaired; the 555 open.

**E80, E81 (EX27, 2026-12-24 19:18):** missed: one event in other words and numbers (120 pairs). Wrongly joined: near things, half of the wrong pairs in five groups (63 pairs). Components: clues; the cut and large groups. Open.
