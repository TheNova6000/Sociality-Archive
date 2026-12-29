# Methods from papers, for one aim: a higher score for Sociality's news grouping

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Started 2026-12-24 19:38. The owner: *"trying different methods from deep research ... real methods solved methods if they work better then us we just learn break down and adopt its workings"*, *"all i want u to try to increase score on sociality system"*.

## One fair test for all
Three labelled sets (555 by the written rule, 379, first fresh 563; 645 true pairs). Every method has **one setting**, chosen on two sets and used on the third. Opponent: the recipe of EX27 (F1 .642 here). Reader: `code/news_local/recount_bench.py`: events drawn again 10,000 times, interval 1 - .05 / number of methods in the batch; passed = interval above 0 and better on two of three sets. **Passed means candidate:** it then meets the recipe once on new labelled days. After each batch: what worked, why, and what the next batch takes from it.

## The list
| Batch | Method, source | Step it changes | State |
|---|---|---|---|
| 1 | Louvain communities (Blondel 2008; Staykovski 2019 and Linger 2020 for news) | forming groups | **look84: none better than average link** |
| 1 | Label propagation (Raghavan 2007), Markov clustering (van Dongen 2000), Center and Merge-center (Haveliwala 2000; Hassanzadeh and Miller 2009), constant Potts model (Traag 2011), complete link, chains (all compared by Lauren et al. 2026) | forming groups | **look84: none better than average link** |
| 2 | GloVe word vectors, rare words weighing more (De Boom 2016) | comparing articles | **look83: no gain** |
| 2 | **Relevance model** (Lavrenko 2002; Kurland and Lee 2004): an article enriched by its closest articles | comparing articles | **look85: none passes** (text +.023, enrichment -.072) |
| 2 | BM25 (Robertson), whole words, title and excerpt apart (Miranda 2018), names must meet (Kumaran and Allan 2005), article text, text and enrichment | comparing articles | **look85: none passes** (text +.023, enrichment -.072) |
| 3 | Two layers: loose story first, then events with a trained pair rule (Story Forest, Liu 2018) | both | the main project tried "story first" with one rule: no gain; the trained second layer is new |
| 3 | Learned weights for the separate parts (Miranda 2018, Saravanakumar 2021) | comparing articles | tried by the main project on 128 examples: no gain; we have 645 now |
| 4 | Word rarity from the last ten days only (Event Registry 2016) | comparing articles | to do |
| 4 | Replaying old groups into the next window (Linger 2020) | late reports | needs longer labelled days |
| - | Sentence models (Couto 2026, USTORY 2023) | comparing articles | against Rules.md (no neural networks in version 1) |

## Tried, not better
Facts as clues (look80), tuned mixes of word clues (look81), pair rules from public headlines or our labels (look82), our learned judge (EX26), SVD (main project, twice), closest or newest article instead of the group (main project).

## What each batch taught
| Batch | Result | Taken into the next |
|---|---|---|
| 1 (look84) | average link .642, the others .501 to .616 | forming groups is not the limit; Louvain cannot see tiny groups. Next: comparing articles, above all when words differ |
| 2 (look85) | text .665, letters .642, BM25 .634, words .630, names .610, fields .607, enrichment .570 | wording is used up at .63 to .67; article text is the one steady lead; third miss in a row: review and new direction |
| second reader | two readers agree at .964 | the ceiling is far above .67; what is missing is meaning |
| look83 | GloVe: mixed in .516, in a trained rule .662 | word vectors show the topic, not the event; every allowed way ends at .67 or less |
| look86 | whole window +.114 over one by one; fading +.042, not shown | the way of grouping matters more than any clue tried |
| EX28 | recipe on other news .499, app .495, whole article text .654 | settings learned on one kind of news do not travel; text does |
| look87 | a count-based language model (HBCL parts) .638, letters .642 | better at guessing words, not at telling events apart |
| look88 | news memory from Bay's lab .649, letters .642; power-law forgetting: level here, .596 against .499 on other news | how fast news is forgotten decides whether the recipe travels |
| look89 | three memory blocks .642, session block .626, letters .642 | two hard decisions in a row lose more than one soft one |
| look90 | paraphrases learned from our own groups: .644 against .642 | right pairs, too few; more text needed |
| look92 | matching word by word .643, averaging .243, letters .642; entropy ladder .435 | never average word vectors; the ladder stops above events |
