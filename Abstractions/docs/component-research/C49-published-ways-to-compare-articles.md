# C49. Published ways to compare two news articles

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 19:44. Component: comparing articles (E80 one event in other words, E81 near things joined). Follows look84: forming groups is not the limit. List: [methods-from-papers.md](../methods-from-papers.md).

## Sources
| Source | What it says | For us |
|---|---|---|
| Lavrenko, Allan et al. 2002, Relevance models for topic detection and tracking [search summary; the PDF was not opened] | made for story link detection, "do two stories describe the same event?"; "substantial" gain, against a language-model baseline, not against TF-IDF; words associated with a story are boosted even if they do not appear in it | aims at E80; averages of vectors |
| Kurland and Lee 2004, cs/0405044 [abstract] | documents enriched by their cluster of similar documents: better precision and recall on three collections | same idea, second source |
| Weller et al. 2023, 2309.08541 [abstract] | expansion helps weak rankers and **harms strong ones**, by false friends | the main risk |
| Miranda et al. 2018 [main project's notes] | title, body, names as separate vectors | FIELDS |
| Kumaran and Allan 2005 [main project's notes] | same topic but other names: another event | NAMES, against E81 |
| Robertson's BM25 [known] | saturates repeated words, corrects for length | BM25 |
| Sitikhu et al. 2019, 1910.09129 [abstract] | short news: TF-IDF cosine **better** than word vectors and soft cosine | lowers the hope for GloVe (C47) |

## Plan of look85 (settings fixed in `compare_prepare.py` before any score)
Around every way the same recipe: 48 hours, average link, one cut. LETTERS (opponent), EXPANDED (half the article, half the mean of its 10 closest articles of the whole archive), BM25, WORDS, FIELDS, NAMES, TEXT, TEXT+ (text and expansion). Checked: the shorter numbers give the recipe's groups exactly.
*Predictions:* EXPANDED minus LETTERS -.04 to +.05, with higher recall and lower precision; TEXT +.00 to +.04; NAMES -.02 to +.03 with higher precision; BM25, WORDS and FIELDS below LETTERS.
*Bar:* `recount_bench.py`, seven methods, 99.3% interval above 0, better on two of three sets.
*Pre-mortem:* neighbours are often the same story but another event, so expansion may glue follow-ups together; the fresh set lacks text for 40%; names in headlines with capitals everywhere are noisy.

**Result (2026-12-24 19:45, valid; `results/look85/`): none passes.**
| Way to compare | Precision | Recall | F1 | against LETTERS (99.3%) | better on |
|---|---|---|---|---|---|
| **TEXT** (letters and article text) | .681 | .650 | **.665** | +.023 (-.035 to +.080) | **3 of 3** |
| LETTERS (recipe) | .661 | .625 | .642 | | |
| BM25 | .640 | .628 | .634 | -.008 (-.070 to +.052) | 1 |
| WORDS | .629 | .631 | .630 | -.012 (-.069 to +.044) | 1 |
| TEXT+ | .604 | .642 | .623 | -.020 (-.095 to +.047) | 0 |
| NAMES | .628 | .594 | .610 | -.032 (-.085 to +.013) | 0 |
| FIELDS | .664 | .560 | .607 | -.035 (-.097 to +.030) | 0 |
| EXPANDED | .536 | .609 | .570 | -.072 (-.137 to -.013) | 0 |

*Predictions:* EXPANDED below its range (-.072; expected -.04 to +.05): failed. TEXT held. NAMES failed (-.032, precision not higher). BM25, WORDS, FIELDS below LETTERS: held.
*Review.* **Enrichment harms:** the neighbours of an article are often the same story but another event, as feared, and as Weller et al. warn for strong scorers. **Four quite different ways end within .035 of each other** (.630 to .665): the scorer is not what separates them. **Article text is the only addition that helped on every set**, here and in EX27 (+.015), always small and not shown.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| look85 | seven published ways against letters, three sets | text +.023 (not shown, better on all three); the others below; enrichment -.072 | wording is used up; article text is the one steady lead |
