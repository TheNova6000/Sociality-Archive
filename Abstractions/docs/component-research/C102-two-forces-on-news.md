# C102. The two forces on news: Sociality's grouping step with its decision replaced

> **Guide.** *What:* Card of one component: how the equation works on words, plan, result. *Use it when* you want the ladder in Sociality. *Watch out:* the live app is not touched; a copy of its file is used.

Opened 2026-12-27 15:17. The owner: *"we have a working build on sociality so in a way take that and change the main part of system with ours"*.

## 1. What is swapped
Sociality groups in two halves (`pipeline/process/events.py`, in use since 2026-12-25):
| Half | Live | Here |
|---|---|---|
| the tree: which articles are most alike | letters, words, first sentences; fades with 48 hours; mean link | **the same, unchanged file** |
| **the decision: one event or two?** | join while the mean likeness is at least **.22**, a number chosen with labels | **join only if one box is described in fewer bits than its two parts** |

## 2. The equation for words
The bell curve of the time data does not fit: with 4,000 words as columns, telling where a group lies costs more than it can save (formula: groups of 6 or more never pass 1). Words are yes or no: *is this word in the article?*
| Part | In bits |
|---|---|
| differentiation less integration, words | a box may have its own habit for every word (beta-binomial). Two articles that share a **rare** word are cheaper together: that is integration. Two that share none are cheaper apart |
| the same, times | the first article of a box anywhere in the period, the next after a gap of F hours on average |
| boundary cost | opening a new box (Chinese restaurant process) |

**Every box is judged by its best division**, from single articles upwards, as in the ladder both ways. **No threshold and no labels:** the three settings are those that make the whole archive shortest.

## 3. Sources
| Source | What it gives | Read |
|---|---|---|
| Vaithyanathan and Dom 2013, 1301.3899 | documents joined into a tree by marginal likelihood; number of groups comes out by itself. **Nearest relative** | [abstract] |
| Bayesian hierarchical clustering, as told by Tonkin-Hill and others 2018, PMC6582336 | such a tree cut at its best place; worked on text | [passages of one paragraph] |
| Rigouste and others 2006, cs/0606069 | word models of text are hard because there are so many words | [abstract] |
| our C76, EX33 | the data and the live way's score there: F1 .448, precision .817 | own |

**Not ours:** the method as such. Ours: the use as decision inside Sociality's tree.

## 4. EX47: plan. It runs only after EX46 is read and recorded
**Data:** Tokyo Olympics news, English titles, 4,009 articles, 729 events, **sorted by people** (CC BY-NC-ND 4.0, used for this test only; downloaded by Kaggle itself, as in EX33). None of the owner's news leaves the laptop. LIVE has been scored here before; the equation has never seen it and has nothing to tune.
| Arm | What |
|---|---|
| LIVE | the app's file, cut .22 |
| **BITS** | the same tree, decided in bits |
| BITS-W | without the times in the bits; described |

Empty test: all words mixed and dealt out again, three times.
**Marks, set by the owner's yes 2026-12-27 15:33, before any run; they do not move**
| Mark | |
|---|---|
| **N1** | F1 over pairs: BITS above LIVE, whole 95% interval above 0 (events redrawn) |
| **N2** | the same without the largest event |
| **N3** | precision at least **.80** (a wrong join is what a reader sees) |
| **N4** | words dealt out: one whole, or at most 5% of the articles in invented events |

**Predictions:** N1 25%, N2 25%, N3 30%, N4 75%; all four 8%.
**Pre-mortem:** (1) **words come in company** ("gold medal", first and last name): the model counts each as news of its own and believes too many bits, the same fault as columns taken as independent (C101). It will then join too much or too little. (2) All articles are about one theme; one sport on one day shares many words. (3) Titles alone are short. (4) Large events change their words from day to day and may be cut.
**If it passes:** a second test on the owner's own labelled days, then the owner decides about the app. **If it misses:** the live way stays, and we know which part is wrong.

## 5. What we learned on the way
| We learned | Change |
|---|---|
| a model where words repeat inside a headline joined everything (self-check) | yes or no for every word |
| with nothing in common the right answer is one whole, not many boxes | N4 is worded so |

## 6. "It is always the bigger groups": the owner's question, 15:40
*"is it a phenomenon? or is it something issue with our implementation"*
**Not always.** In EX43 and EX44 the big groups fitted better than Abstractor's (+.028, +.035), and EX43 lost the small ones. They suffer in the news (EX47) and with own spreads (EX46), and those are two different things.
**On news, three reasons:**
| Reason | How we know |
|---|---|
| **More items, more evidence.** A real but small inner difference counts once for every item; the cost of a place grows only with the logarithm. Same difference of 1.2 bits an item: 100 items .82, 300 items .99, 1,000 items 1.11 | formula. Known from papers: a picture that is slightly wrong makes ever more groups with more data (Miller and Dunson 2015, 1506.06101; Malsiner-Walli 2014, PMC4750551; Wade 2023, PMC10041359) [abstracts, passages] |
| **Big events have parts.** Events of 30 and more articles are cut into 14 pieces (middle), and these are 96% pure: they are cut, not mixed | EX47, counted afterwards |
| **The score counts pairs.** The 14 largest of 729 events hold 80% of all true pairs, the events of 2 or 3 articles 1% | EX47 |
**What it means for the ladder:** a big event is a whole with wholes inside. We ask for one flat answer at one resolution. The zoom z (equation E6), never tested, is made for this: a dearer border keeps the big whole, a cheaper one shows its parts. Known cure of the same kind: count the evidence with a power below 1 ("coarsening", Miller and Dunson).

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| self-check, made-up titles | does it run | 150 events found, F1 1.00, settings chosen by itself; no events: one whole, where the live cut puts 14% of the articles into invented events | the plan |
| **EX47**, 4,009 headlines sorted by people | real news | precision .904 (LIVE .814), recall .204 (.308), **F1 .333 against .447**; no events: one whole, 3 of 3, where LIVE puts 22% into invented ones | **not passed**, 2 of 4; Sociality keeps its cut. Kept: it can say "nothing here", and needs no labels. Too careful with large events |
