# C44. Practice for the judge that resembles real tables (paper check of ClusBench)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 11:16. Component: the judge's practice data. Error E70. **Only pages and lists of names were read; no data was loaded.** **The owner said yes about 11:27, 2026-12-24:** on Kaggle, first as a check, our nine sets and their relatives removed. Plan after EX24 (one experiment at a time).

## 1. What ClusBench is (2606.10673 [passages, web version through a summary]; repository page, list of names, provenance file [read the same way])
| Question | Answer |
|---|---|
| Real tables? | **No: made-up copies of real tables.** Each class of a real table is standardised, projected, shrunk and redrawn from a smoothed density. The session had called them "real tables" to the owner: wrong, corrected 11:16 |
| Size | 278 names (many tables twice, `_original` and `_equal`), ten samples each, 5,000 rows |
| Sources | more than 200 public tables from UCI (CC BY 4.0) and PMLB (MIT) |
| Licence | stated now: CC BY 4.0 for the data, GPL-3 for the code. Our note of 2026-12-23 ("no licence file found") is out of date |
| Groups | the classes of the source; tables where no method reached a mean best AR or AMI above .04 were removed. The authors say classes may not be what we call groups |
| Our nine real sets | **all nine are in it:** iris, wine_recognition, breast_cancer_wisconsin (three versions), optdigits, seeds, Glass Identification, ecoli, yeast, penguins |

## 2. What must stay out, by name, before loading
The nine above in every version; relatives of digits (pendigits, six mfeat sets), other breast cancer sets, `glass2`, `irish` checked by hand; and **every table that shares its source with a benchmark set, held-out ones included**: compared by name only, never by looking at held-out data.

## 3. The ways to get more life-like practice
| Way | For | Against |
|---|---|---|
| ClusBench | shapes, columns and class sizes of real tables; ready | copies: smoother than reality; no table with one group; classes are not always groups |
| The source tables themselves (UCI, PMLB) | truly real | labels are classes: a judge told that a bad grouping is right learns nonsense; licence per table |
| Our own makers, made more life-like | full control, one-group sets | EX21: does not reach real tables |

**Best use, proposal:** ClusBench first as a **check** (does any judge of ours beat k-means with silhouette there?), then half of the source tables for practice and the other half for testing, split by source table; our one-group sets stay in the practice.
**Not known:** whether practice on such copies helps on real tables. No test of that was found.

## 4. EX25, draft for the owner (2026-12-24 11:35; nothing built or sent)
*Question:* how good is our judge on tables that look like real ones, before we practise on any?
*Sets:* one table per source (`_original` only, sample 1), 1,000 rows drawn with a fixed seed (our practice sets have 150 to 3,000), at most 100 columns; names of section 2 out, checked by the program **before** it loads a file, the list of excluded names saved. Sources in fixed halves by a hash of the name: **half A only is opened**; half B stays closed as the later test.
*Compared:* k-means with silhouette; HDBSCAN 1%; judge DW (and with the ladder, if EX24 passes); best listed answer. AR first, plain accuracy and "one group" beside it.
*What it decides:* judge clearly above k-means with silhouette: practice on our tables does reach life-like tables, and the nine real sets are special. Level or below: practice on half A is worth trying (EX26), tested on half B. Best listed answer low: the answers, not the judge, are the limit there.
*Limits:* copies, not real tables; classes are not always groups; no one-group sets.

## 5. EX25 as built (2026-12-24 14:52; the owner: "i said start the loop dude", 14:49, taken as the yes to the plan of section 4)
Read for this: the list of files, README and provenance page of the repository (version `4af2fb2`), and the header line of its statistics file. No table was opened.
- 197 tables have an `_original` version. **27 blocked** by name (`code/ex/ex25names.py`): our nine (11 names), 11 relatives, and five sharing source or name with the benchmark (`sonar`, `ionosphere`, `segmentation`, `satimage`, `ring`; from the public list of the benchmark, no held-out file was looked at).
- Names from one source count once (thyroid, musk, monk, heart and others). Halves by a hash of the source: **half A 54 tables, half B 91, closed.** The cut came out uneven and is not drawn again.
- Programs `ex25m.py` (refuses any name outside half A before a download), `ex25.py` (EX24's judge, unchanged), `recount25.py`.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX25 | our judge, never practised on such tables, on 47 of them | AR .171, k-means + silhouette .155: level; best listed .450; judge hoped for .562 | our practice does not reach life-like tables; practice on half A would be next, not started (loop stopped); half B still closed |
