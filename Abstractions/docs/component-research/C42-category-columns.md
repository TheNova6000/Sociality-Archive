# C42. Tables with category columns

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 02:00. Component: how the columns are scaled before anything else (`answers.scaled`), and the judge's practice. Error E68. Owner's go-ahead for this line: 2026-12-24 about 01:56.

## 1. The cause, `code/ex/look78.py` (01:59; EX18's saved picks on the 60 `steps` sets)
| | Sets | Loss of judge D | D | Best in the list |
|---|---|---|---|---|
| rounded columns only | 13 | **.08** | .809 | .89 |
| with category columns (one column per category, 0 or 1) | 47 | **.57** | .297 | .865 |

**My guess of 01:55 (rounding) was wrong.** Rows are hardly ever identical (.7%). In sets with categories the pick resembles "every combination of categories is one group" (AR .72), the true groups do not (.13). 41 sets lose more than .2; in 36 of them the pick has AR above .5 with the combinations.
*Why, from the code:* `scaled` brings every column to equal spread, also 0/1 columns. A variable with b categories becomes b columns, so it counts b times, and its jumps look like perfect gaps. A good answer is in the list, so this is mostly choosing, but choosing by measures that are computed in the same distorted space.

## 2. Ways to treat them
| Way | Source, read | For and against |
|---|---|---|
| Weight the columns of one variable so that it counts **half** a number column | Hennig and Liao 2013, formula through the benchmark 2203.16287 [passages, web version through a summary] | one formula, fixed beforehand. With medoids it was weak there (ARI .193) |
| Balance learned from the data (KAMILA) | Foss 2016; 2203.16287 [passages] | best there (.366), if categories are not dominant; a method of its own, would not repair our measures |
| Mixed factor analysis first (FAMD), then k-means | 2203.16287 [passages] | .340; best when 80% are categories; turns columns into directions |
| Matches instead of distances (k-prototypes) | same | .336; a method of its own |
| Leave category columns out, use them only to describe the groups | common practice [known] | simplest; loses what they know |
| Practise on such tables | our C37, EX16 | teaches the judge that these gaps are false, but the answers stay distorted |

In that benchmark the number of groups was always given, so none of this is shown for our problem. **Is it the right component?** Yes: all methods and all 93 measures read the scaled columns, so one repair there reaches everything.

## 3. First test: `code/ex/look79.py` (plan written 2026-12-24 02:00, before the run)
20 of the 47 sets (up to 1,500 rows, first by number). Everything measured again under: **W0** as now; **W1** half weight (weight squared = .5 / sum of p(1 - p) over the columns of the variable); **W2** category columns left out. Columns of one variable are found from the data: 0/1 columns that never meet and add up to 1. One small judge (look77's S0 columns, about 168 sets, never `steps`) picks in all three.
- **B1.** W1 is at least .20 above W0. **B2.** W2 is at least .20 above W0. **B3.** W1 and W2 differ by less than .10. **B4.** The best possible answer does not fall by more than .02 with W1.
*Goes on if* B1 or B2 holds with its interval above 0; the better one (at a tie W1, which keeps the information) becomes the scaling in EX20. *Pre-mortem:* our own maker leans categories to groups only weakly, which favours leaving them out; real tables may hold strong categories; the judge is small; sets without 0/1 columns must stay exactly as they are.

## 4. The same test, larger and on Kaggle: `code/ex/look79k.py` (plan written 2026-12-24 02:06, before the run)
The laptop run of section 3 was stopped at the owner's word (*"dont run the code on my laptop use kaggle"*); nothing of it was read except one set, which showed that W0 repeats the saved table. It is replaced by:
*Sets:* all 60 `steps` of EX18; 15 new ones each of `cat-bent`, `cat-overlap`, `cat-long`, `cat-skewed` (seed 8904): the table kind plus 1 to 3 category variables; per set the lean to the groups is weak or strong, half each. *Judge:* D with EX18's full practice, without `steps` and without the kind tested, three forest seeds, mean per set. *Predictions B1 to B4 stay*, read on `steps`; new: **B5** on the four `cat-` kinds together W1 is at least .05 above W0; **B6** where the lean is strong, W1 is not below W2.
*Choice, fixed now:* the way with the higher mean over the five kinds (each kind counts the same); it must beat W0 with its interval above 0; if W1 and W2 are within .01, W1. A small trial at scale .05 goes first. *Expected:* about 300 measurings of 14 s laptop time, 45 to 70 min with the judging.

## 5. EX20, draft (written 2026-12-24 02:34, before look79 was read; becomes a plan only after look79's full review)
*Question:* with the chosen scaling fixed, does **practice on tables with category columns** help further, and does it harm anything else?
*Why scaling first:* it leaves every table without 0/1 columns exactly as it was, so it cannot harm the other 14 kinds; practice can.
| Judge | Scaling | Practice |
|---|---|---|
| D | as now | EX18's |
| DW | chosen way | EX18's |
| DWP | chosen way | EX18's + new sets of `cat-` kinds (fresh seed, 30 each, look-alikes of the tested kind left out: `cat-bent` when `bent` is tested, all `cat-` and `steps` when `steps` is tested) |

*Sets tested:* EX18's 960 + look79's 60 `cat-` sets. *Three forest seeds each, mean per set* (review F6). *Rule (review F7):* a judge goes to the long run if it beats **D itself** on all sets with its interval above 0, and shapes, `drops` and one-group sets are not below -.01. DWP only if it also beats DW with its interval above 0; otherwise DW, the simpler one.
*If look79 chooses nothing:* no EX20 in this form; back to the cause.
*After that:* EX21, fresh sets, with the 32 development and nine real sets read once: the only place where the goal of .85 is measured.

## 6. Result of look79 (Kaggle, 64 min, read 03:22, 2026-12-24; `results/look79/recount.txt`)
120 sets, judge D without `steps`, three forests, no errors:
| Mean AR | W0, as now | W1, half weight | **W2, left out** | Best possible W0, W1, W2 |
|---|---|---|---|---|
| `steps`, 60 | .400 | .758 | **.832** | .870, .921, .920 |
| `cat-bent`, 15 | .294 | .801 | .887 | .898, .931, .951 |
| `cat-overlap`, 15 | .288 | .585 | .697 | .811, .820, .824 |
| `cat-long`, 15 | .377 | .624 | .644 | .853, .952, .925 |
| `cat-skewed`, 15 | .366 | .676 | .582 | .824, .917, .860 |
| five kinds alike, minus W0 | | +.344 (+.263 to +.426) | **+.384 (+.296 to +.473)** | |

W1 minus W2: -.039 (-.100 to +.019). Loss by "too many": .473, .159, **.071**. One-group sets right: 14%, 73%, **90%** (35 sets).
**B1 to B5 held. B6 held** narrowly: strong lean W1 .731, W2 .717 (25 sets); weak lean .629, .693 (35 sets; lean read from the maker again). Sets without 0/1 columns moved by at most .011 (forests).
**By the rule written before: W2, category columns are left out** and used only to describe the groups.
*Reading:* the largest repair so far, and it is in the preparation of the columns, not in the judge. *Limits:* our own maker; W1 and W2 are not told apart by the interval; on `cat-skewed` W1 is higher; where only the categories carry the groups W2 must fail. A table whose columns are **all** 0/1 stays as before. *Not known:* what it does on real tables; that is read once, in the long run.

## 7. EX20 after the review of look79 (2026-12-24 03:23): the draft of section 5 is cut
Practice on `cat-` tables (DWP) is dropped: without their category columns these are ordinary tables of kinds the judge practises on already. EX20 is D against DW only. Plan and predictions: [log](../experiment-log-ex.md), `## EX20`.

**Noted 2026-12-24 04:04, before any score of a real set was read:** in the trial of EX21 (tiny forests, only the mechanics were checked) at least three of the nine real sets have two-valued columns: ecoli, yeast, digits. In digits they are not categories but rarely used pixels; the rule treats them alike, and it is not changed because of that. So the real sets will say something about W2, once, in EX21.

## 8. Limits found by the outside review (2026-12-24 09:33; [review](../review-2026-12-24-ex23.md))
- **No safety limit:** every column with two values goes, however few number columns remain. Twelve good 0/1 columns and one noise number column: AR .001, with the 0/1 columns .991 (the reviewer's made-up case). A guard is idea I80.
- **On real sets the gain is not shown:** ecoli's .774 is also reached by judge A with the columns in; the mean moves by .004, sets without such columns moved as well.
- Without `steps`, DW minus D on EX21's fresh sets is +.003 (-.002 to +.007): the whole gain sits in tables with such columns.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| look78 | rounded or category columns? | categories: loss .57 against .08 | cause of E68 |
| look79 | half weight, or left out, judged by D (120 sets) | left out +.384 (+.296 to +.473) over now; `steps` .400 to .832 | W2 becomes the scaling, tested in EX20 |
| EX20 | D against D with W2, 1,020 sets, three forests | +.039 (+.028 to +.052); shapes +.001, other tables -.010 | W2 adopted for the long run |
| EX21 | long run on fresh, development and real sets | fresh tables .627 to .721, all +.031 (+.022 to +.042); real sets .729 to .733 plain accuracy (ecoli .688 to .774, digits .778 to .772) | adopted; matters on real tables only where such columns exist |
