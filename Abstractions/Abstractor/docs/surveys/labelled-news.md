# News that people have sorted into events: which datasets can test us?

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

2026-12-25, for the owner: *"do a deep research on labeled data something which has this like amaerican shotting news is okay but more datasets where we try"*. How read is marked. Nothing downloaded.

## What we need
English, real articles, a date, and **people** who said which articles report one event; many small events rather than a few big stories.

## Best first
| # | Dataset | Labels by | Size (English) | Date | Terms | Fit |
|---|---|---|---|---|---|---|
| **1** | **OG2021, Tokyo Olympics news** ([2502.06648](https://arxiv.org/abs/2502.06648), passages) | **people**, after a first automatic sorting; groups split, merged and cleaned by hand | **4,009 articles, 729 events, about 5 each** | **to the second** | titles: CC BY-NC-ND 4.0, 0.8 MB; with body text: academic licence, 17.5 MB (CLARIN.SI 1922 and 1921) | **best:** many events of one kind, one after another, our hardest case; its rule puts "the final, told for gold or for silver" on one card, close to the owner's |
| 2 | **SemEval 2022 task 8** ([Zenodo](https://zenodo.org/records/6507872), page) | **people**, pairs rated on place, time, names, overall story | nearly 10,000 pairs in 18 language combinations; English share not found | first half of 2020 | CC BY 4.0; addresses only, texts from the Internet Archive | tests the likeness of pairs, not groups; tells place, time and names apart |
| 3 | Football Coreference Corpus ([2011.12249](https://arxiv.org/abs/2011.12249), passages) | known match for each article | 451 articles, 183 matches | yes | not checked | many matches of one kind; small |
| 4 | ECB+ (same source) | people | 982 articles, 43 topics with 2 events of one kind each | **mostly missing** | CC BY 3.0 [search result] | made to tell two like events apart; no dates, old |
| 5 | Gun Violence Corpus | records of incidents | 510 articles, 241 incidents | yes | CC BY 4.0 | **used once** (EX28: .499 against .495) |
| 6 | Counting protests, Count Love ([2102.00917](https://arxiv.org/abs/2102.00917), abstract) | people checked each protest | 42,347 protests from 144,568 articles, USA 2017 to 2021 | yes | not checked; addresses only | very large, one kind of event; pages would have to be fetched |
| 7 | HLGD | people | 1,679 headlines, 10 large stories, finer events inside | days | used already (look82, look91) | known to us |

## Large, but not sorted by people, or not checked
| Dataset | Why lower |
|---|---|
| UCI News Aggregator, 422,937 headlines, 2014, CC BY 4.0 | story numbers come from a news website's own machine: we would copy its mistakes. Good for speed and size |
| Newsfeed14 (Miranda), 16,136 articles | on Kaggle already; big stories of weeks, no licence stated |
| WCEP | event text by people, but of the added articles 18% are wrong and 30% only related |
| NewsSumm, IndoSumm: 317,498 and 412,391 articles of 36 **Indian** papers | nearest to our news; no download, licence or rule of the groups found; a reviewer doubted the checking. Worth one look |
| CDEC-WN (Wikinews), WEC, HyperCoref, MAVEN-ERE | label mentions inside a text, not whole articles |

## Limits all of them share
None follows the owner's rule of an event. None is mixed daily news of India. So they answer "does our method travel?", not "how good is our app?". For the app our own new days with the owner's rule stay necessary.
**OG2021 in particular:** one theme only; the groups began as a machine's proposal and people corrected it, so errors nobody noticed remain; schedules and click-bait were removed, real news has them.

## Proposal
1. **OG2021, titles version** first: frozen system (equal mean, cut .22), the recipe and the live way, once, on Kaggle; words, letters and dates only, since body text is missing. With the text version, if its terms allow, all four voices.
2. SemEval pairs to see **which** clue decides for people: place, time, names or words.
3. Football matches as a small third test.
Bars before each run; the owner's yes for each download.

## Best published scores (added at the owner's wish: *"get all the ranking and highest bench on that dataset"*)
### OG2021 (Tokyo Olympics): source Erik Novak, PhD thesis, tables 5.8 to 5.12 [pages read]
All nine languages together, 10,940 articles. **F1 over pairs is our measure.**
| Rank | System | F1 pairs | P | R | B-cubed F1 | Groups (true: 1,350) |
|---|---|---|---|---|---|---|
| 1 | **WAC, several languages at once** (sentence network of 278 million numbers, Wasserstein distance) | **.340** | .626 | .234 | .587 | 1,720 |
| 2 | WAC, one language at a time | .339 [as printed in 5.11] | .608 | .235 | .582 | 1,731 |
| 3 | WAC with names | .322 to .323 | .613 | .219 | .581 | 1,721 |
| 4 | MSC | .156 | .378 | .099 | .511 | 3,901 |
| - | every article alone | 0 | 0 | 0 | .220 | 10,940 |
| - | all in one group | .010 | .005 | 1.00 | .010 | 1 |

- The rows of table 5.9 are shifted in the extracted text; the pairing of names and numbers was checked against table 5.11 where it lists the same settings.
- **Settings were chosen on the same data they were scored on**, so even .340 is flattering.
- No other published score was found, and **none for the English part alone** (4,009 articles). A score of ours on English cannot be ranked against .340 directly: larger groups across languages make their task harder.
### The other sets
| Set | Best found | Measure | Note |
|---|---|---|---|
| News stream (Miranda), English part | **.941** F1 pairs (Miranda, learned weights); **.948** B-cubed (Saravanakumar 2021, network taught) | pairs; B-cubed | big stories |
| the same, several languages | **.972** pairs, .901 B-cubed (MNCPS, taught); WAC .922 without teaching | pairs; B-cubed | from the thesis, table 5.8 |
| Newsfeed14 as released with USTORY | .903 B-cubed, .844 ARI (vmfstream 2026) | not ours | |
| SemEval 2022 task 8 | **.818** correlation, team HFL, 1st; second GateNLP-UShef; .816 (2025, one network) | correlation with people | all languages; English alone not found |
| ECB+ | .884 CoNLL F1 (ACCI 2025) | mentions inside texts | not our task |
| Gun Violence Corpus | .852 CoNLL F1 (ACCI 2025) | mentions inside texts | for whole articles no score found; ours EX28 .499 |
| HLGD | people about .90; networks .75 in the paper, .828 later | F1 of pairs | |
| Football Coreference Corpus | not looked up | | |

**Reading:** the same method (WAC) has .922 on big stories and .340 on the Olympics. **So the kind of data decides far more than the method.** Many small events of one kind are hard for everybody. Our .723 stands between, on another set; it cannot be placed in either ranking.
