# C43. Suggest, not force: how HBCL adds a heuristic, and what that means for our judge

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 09:09, from the owner: *"we need to take one more thing from hbcl the heuristics must never force but just gives high weightage like i called it suggestion ... go to hbcl and study workflow of suggestion and both works together"*. Component: how a new signal (magnets, guide, ladder) is joined with the judge. Related: [C36](C36-choosing-like-hbcl.md) (took the gates, **missed this**), [C39](C39-which-columns-matter.md), [C41](C41-the-guide.md).

## 1. How HBCL does it
Read [code, results, in full unless marked]: `src/hbcl/knowledge/memory.py` (first 75 lines), `experiments/p18`, `p20`, `p22` (README and plans), `docs/Terminology.md`, `Research-Map.md`, `Improvement-Plan.md`, `Memory.md` (parts), Bay's lab `Glossary.md` ("Suggest, not force").

    experts -> mixture P(w) -> suggestion step:  P'(w) = P(w) x boost(w) / Z,   boost = lift ^ strength

`lift` = how many times more often than chance the signal points to the word. The experts are finished first; the suggestion only multiplies afterwards. **A word gains only where the experts already give it a chance.** Both work together: the experts propose, the suggestion tips the balance.

| What HBCL measured | Figure (perplexity, lower is better) |
|---|---|
| The same memory forced in as an expert, or as a suggestion | 0.5% or **2.5%** better |
| Neighbours as an averaged expert, or as a suggestion (p18, the owner's idea) | 111.64 or **111.10** (without: 113.80) |
| Strength 0, .05, **.1**, .2, .3, 1 (validation) | 116.3, 114.6, **113.7**, 115.1, 121.0, 489 |
| Suggesting the **kind** of word, not the word (p22) | 2.07% more on top of the others, the largest step of that note |
| Two suggestions that say the same thing (turn 18, p19 [found by search]) | overlap: only 31% of the gain is kept; the larger boost is better than both multiplied (p20) |
| Dropping a suggestion that others make superfluous (turn 24, p22) | better: 107.71 to 107.35 |
| A gate: suggest only what the experts already like (p20) | no help; stronger gates cost up to 1.3% |

**What it also found, against the hope:** a suggestion **can** cost. It gains .112 where it points right and loses .125 where it does not; "not the safer form, it is the bolder one, and on balance the better one". So the strength must be small and chosen on data. And multiplying is not a general rule: caches multiplied in were far worse.

## 2. What we did instead
We gave every new signal to the forest as **columns** (own radii EX19, guide look77, magnets EX22). The forest then learns its own rules with it and may follow it anywhere: in look77 the judge took over the guide's fault ("too few" .051 to .092). That is the "forced in as an expert" form, the weaker one in HBCL. **We never tried the suggestion form.**

## 3. The same step for us
    score(answer) = judge(answer) + strength x log( lift(answer) )
    lift = the signal's value for this answer / its mean over the listed answers, never below 1

This is HBCL's formula in logarithms, if exp(judge's score) is read as the chance of an answer [our own derivation; the judge's score is a guessed AR, not a chance, so the strength also carries the scale]. The judge is trained **without** the signal. A suggestion can only turn a choice where the judge is nearly undecided.

| From HBCL | For us |
|---|---|
| small strength, chosen on validation, 0 allowed | chosen inside the practice, one kind left out in turn; never on the tested kinds |
| suggest the kind, not the word | let the signal vote for the **number of groups** and raise every answer near it, beside voting for single answers |
| overlapping suggestions: the larger boost | magnets, ladder and guide share much: take the larger, do not multiply |
| "ask of each part what its silence means" (turn 35; there, letting the factor also **lower** a word was one of two changes worth 3%) | **ours only raises: our choice, not something HBCL showed.** What a weak signal means for "one group" is learned on practice sets |
| new information beats new forms | the form alone will not carry us to .85 |

## 4. First test (draft; becomes a plan after EX22's review, LAB-RULES §13G)
Judge DW alone; DW + magnets as columns (EX22 gives this); DW + magnets as a **suggestion** for answers; as a suggestion for the **number of groups**; the same with the ladder's number (card C40). Same 960 sets as EX22, kinds left out, forests voting together, shuffled signal as control. *It goes on if* the suggestion beats DW itself with its interval above 0 and one-group sets, `drops`, shapes and tables are not below -.01.
*Pre-mortem:* picking one answer is not predicting a word: a suggestion that never turns the first place changes nothing; the lift of a measure between 0 and 1 is small; a strength chosen on 14 kinds may not fit the 15th.

## 5. The same step in other fields (2026-12-24 09:13, the owner asked for deep research)
| Field and name | The step | What it teaches | Read |
|---|---|---|---|
| Tuning programs: **πBO** (Hvarfner et al., ICLR 2022, 2204.11051) | score(x) x belief(x) ^ (b / n) | the belief fades as evidence grows; with wrong beliefs it recovers to about the result without them; beliefs as hard limits "can lead to poor performance by missing important regions"; a strong wrong belief can feed itself | [passages, web version through a summary] |
| Speech recognition: **shallow fusion** | log P(model) + b x log P(language model), b tuned by hand | the model is not trained again; deep and cold fusion train the two together and are better in some tests, not in all | [abstracts, passages of a search] |
| Forecasting: **logarithmic pool**, product of experts | product of powers, weights are the exponents | bolder than averaging; a zero from one source forbids an answer (a veto), so a suggestion must never be zero: ours only raises | [abstracts, passages of a search] |
| Language models: **unigram rescaling** (Gildea and Hofmann 1999) | HBCL's own source | | [title, from HBCL's notes, itself from memory] |
| Choosing outlier detectors: ELECT | signals as inputs of a learned model | the "columns" form; what we did | [abstract] |

**Not found:** a comparison of the two forms on kinds of data never practised on, which is our case; how to choose the strength there. So our own test must answer it.
*What the research changes in the draft of section 4:* the suggestion only raises; its largest boost is limited; the strength is chosen out of kind; 0 is allowed; the hint must matter less when the judge is sure, which the sum does by itself, because a small boost cannot turn a clear lead.

## 6. The guided system (`code/ex/ex23m.py`, `ex23.py`, `recount23.py`; written 2026-12-24 09:13, before EX22 was read)
    listed answers -> judge DW (unchanged, never sees the signals) -> + strength x log lift, the largest of the suggestions -> pick
| Suggestion | It raises | Source |
|---|---|---|
| magnets | answers whose groups survive heating | C39 |
| magnets, number | every answer whose number of groups is near that of surviving answers | C39, HBCL's "suggest the kind" |
| ladder | answers like the entropy ladder's own | C40 |
| ladder, number | answers with a number near the ladder's; the only one that may raise "one group" | C40 |
| columns | answers whose columns other methods name as well | C39 (the owner's SVD idea) |
Limits: log lift at most 2; strengths 0 to .32, chosen on practice kinds scored by forests that never saw them; on practice sets with one group a strength may not cost more than .01.

## 7. Rebuilt after the outside review (2026-12-24 09:33; [review](../review-2026-12-24-ex23.md)); replaces the formula of section 3 and the system of section 6
**The mistake:** the lift was the signal divided by its mean over the answers of the same set. HBCL divides by **chance**. With the set's own mean, noise looks as strong as a signal.

| 853 practice sets, saved magnet values | Largest push for a split, truth one group | truth several | Points to the right side (AUC) |
|---|---|---|---|
| as first written | 1.22 | .58 | **.177** |
| against chance | **.00** | .76 | **.744** |

**Now (`code/ex/suggest.py`):**

    score(answer) = judge(answer) + min( strength x log lift(answer), .10 )
    lift = how good answers with this value of the signal are on practice kinds / how good answers are on average there; never below 1

"One group" has its own lift, learned from how strong the signal is on the whole set (magnets: the best split holds together badly; ladder: it says "one"). Signals: magnets and ladder, each for an answer and for a number of groups. Which one, how strong, or none, is chosen on practice kinds, judge and lifts always learned outside the fold.
*Why .10:* a push must only decide close calls; the real leads of the judge are saved in EX23, so this limit can be judged afterwards. It is not tuned.

## 8. Is there a better way for each part? (2026-12-24 09:40; the owner: "do a deep research for each component"). Proposals, nothing changed yet
| Part of EX23 | Ours now | Better way found | Read | Verdict |
|---|---|---|---|---|
| **How hard may a hint push?** | fixed limit .10 | let the push depend on **how unsure the judge is**, measured by how much its trees or forests disagree. Under a shift of the data, disagreement was a better sign than counting evidence (1 against 3 violations; one data set); new limits set afterwards did not help (2603.09947). πBO fades its hint as evidence grows | [passages, web version through a summary] | **Change proposed** |
| **Hint for the number of groups** | ladder, magnets | Leiber et al. (2612.30845, 21 December 2026): 50 methods for the number of groups. Best mean rank over all settings: eigengap 6.1, HDBSCAN 7.3; **on 11 real sets HDBSCAN 5.8, eigengap 20.4**; stretched groups: eigengap, Torque, spectral kinds good; "no single method consistently outperforms" | [results table, discussion and conclusion read as PDF text; column order of the table taken from the text extraction] | **Add as further hints:** eigengap and HDBSCAN's number, each with its own learned lift |
| | | **Against it:** our own X90: eigengap found 9 to 12 groups where there are 3 (iris, penguins, glass) and 8 to 12 in one 2-D cloud. The benchmark reports it as good without structure; the graphs differ | [own log] | a learned lift must show it, not the ranking |
| **Ladder** (map equation) | plain, rising time | regularised map equation: a prior on links, returns one group without structure (2510.15013) | [passages; formula not given there] | **Not now:** our ladder already says "one" too often (67 of 219); this pushes the same way |
| **Magnets** | as published | persistence of density peaks with a bootstrap (AuToMATo) | [abstract]; own EX10 | already tested (C26); no better candidate found for thin shapes |
| **Lift against chance** | isotonic curve | on small data beta or Venn-Abers calibration beat isotonic, which can overfit (benchmarks with up to 1,000 rows) | [abstracts, passages of a search] | keep for answers (many rows); for "one group" (about 850 sets) a two-number curve is safer: **small change proposed** |
| **Several hints together** | the largest push | adding log-lifts counts the same evidence twice when hints depend on each other (weight of evidence = naive Bayes) | [passages of a search]; HBCL p20 | **keep** the largest |
| **Judge** | guesses AR, highest wins | regression on the **rank**, or pairs, does well in choosing algorithms (Kotthoff 2013, 2014) | [passages]; own look51 | **keep:** pairs gave +.010 with an interval touching 0, ranks no clear gain with us |
| **Choosing the strength** | mean over left-out kinds | leaving out one domain at a time is the usual way; the worst domain is another choice; nothing on how many domains are needed | [passages of a search] | **keep**; report the worst kind as well |

**The largest finding is outside EX23:** in that benchmark, as in ours, no method wins everywhere, and the order on real sets is not the order on made-up ones. That repeats EX21's lesson (E70).

## 9. What EX23 now does (2026-12-24 09:46, agreed with the owner)
    score(answer) = judge(answer) + min( strength x log lift(answer), share x doubt(answer) )
**Doubt** = spread over the judge's trees of (this answer minus the first choice). Self-check of `suggest.py`: with agreeing trees (.015) the best hint does not turn a lead of .05, with disagreeing trees (.212) it does; a lead of .5 it never turns.
**Votes** (`code/ex/ex23v.py`): eigengap of the 10-neighbour graph, HDBSCAN 1% with one group allowed, BIC of round groups by k-means, and the ladder's number. An answer's signal is how near its number is to the voted one; "one group" is raised by the share of votes that say one. Every vote has its own learned lift, so a bad voter is silent.
Not taken from section 8: regularised map equation, pairs or ranks for the judge, adding up hints.

## 10. EX24: the entropy ladder as the only hint (2026-12-24 11:29, agreed with the owner about 11:27)
*From EX23:* choosing among 16 hints lost .011 to the ladder alone; magnets and votes add little; so there is **one** hint, the ladder's own answer, and one thing to choose, its strength (0 allowed). The push may go as far as the judge's doubt (share 1), the setting EX23's practice chose most often; the limit is kept but not relied on, since it hardly limited.
*From the three values of the same judge (.802, .796, .788):* every arm is run on four draws of the practice rows, forests and folds, and the full practice (150 sets of a kind) is used.
*Open from EX23:* the ladder as **columns** was never tried alone. It is the second arm, so "suggest or force" is asked with one signal, same rows, same forests. Programs `ex24m.py`, `ex24.py`, `recount24.py`.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX22 | magnets in the "columns" form (the comparison for EX23) | -.002 (-.011 to +.006); +.024 on rings and curves, -.030 on `drops` | the signal helps where it knows something and disturbs elsewhere: what the suggestion form should avoid |
| EX23 | hints after the judge: best among all; ladder, votes, magnets alone; same signals as columns | all together +.006 (-.002 to +.014), against columns +.004 (-.006 to +.014); **ladder alone +.017 (+.009 to +.026)**; magnets +.001; votes +.006 | the form is not decided; the ladder is the hint worth keeping, one hint is better than a choice among 16; the doubt limit hardly limits |
| EX24 | the ladder as the only hint, against no hint and against columns; 960 new sets, four draws | **+.007 (+.001 to +.013), passed**; over columns +.011 (+.003 to +.020); 301 of 3,840 picks changed, 187 better, 90 worse | the suggestion form is right for this signal and stays; its harm is "one" said on sets with several groups (E73) |
| EX25 | the same suggestion on 47 life-like tables | **-.014 (-.029 to -.003)** against no hint | the gain of EX24 holds for made-up kinds only; not for tables |
