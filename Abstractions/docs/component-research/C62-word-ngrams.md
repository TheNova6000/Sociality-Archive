# C62. Word n-grams: do words that stand together say more than single words?

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"we never thought about ngrams what if we build ngrams of articles and then compare so in a way if these come together it maybe more information"*.

## What existed before
| N-gram | Where | Result |
|---|---|---|
| **letters**, 3 to 5 in a row, inside words | the recipe | our base, .642 |
| neighbouring words inside a noun phrase, seen in 3 or more articles, mixed with single words | Bay's concepts, look88 | .585 alone; never tested apart |
| rarity of the whole shared combination, not in a row | look88, SUPPORT | .591 |
| copied runs of 5 words of the full text | main project, `textdata.py` | made to find copied reports |
| **words in a row as their own clue, by rarity** | nowhere | **new here** |

## A look at the used sets (`code/news_local/ngram_look.py`, `results/ngrams/look.txt`; no method, exploratory)
Headline and excerpt, common words left out. A phrase = 2 words in a row in both articles; rare = in about 1 of 3,000 articles or fewer (limit set once, before looking).
**Pairs within 48 hours with the same amount of shared single words: how many are one event?**
| Shared words (sum of rarity) | no common phrase | a common phrase | **a rare common phrase** |
|---|---|---|---|
| 10 to 15 | 1.2% | 1.2% | 3.2% |
| 15 to 20 | 4.4% | 6.0% | **19.7%** |
| 20 to 30 | 14.4% | 15.9% | **37.3%** |
| 30 to 50 | 25.0% (36 pairs) | 42.3% | **60.1%** |

- At equal shared words, pairs with a *rare* common phrase are one event two to four times as often. **Most of that is not the phrase itself, see the review below.** *cash for vote* says more than *cash* and *vote*.
- **Any** phrase says little: *Telangana High Court*, *Revanth Reddy* are phrases too.
- Three in a row is **no** better at 15 to 30 (5.3%, 10.4%): often standing forms of headlines.
- Of the true pairs 69% share two words in a row, 32% three. The 14 true pairs that no saved method at all finds share **none**. So phrases can remove wrong joins; they will not find the pairs told in other words.
*Caution:* seen on used data; rare phrases also hold rarer words, only the sum is held equal; pairs are not independent.

## Sources [abstracts]
| Source | For us |
|---|---|
| Silcock and others, 2210.04261 | n-grams are the usual way to find copied news; trained neural models beat them clearly |
| Suffix trees of phrases, 1112.6222 | documents grouped by shared word sequences: an old, explainable way |
| El-Kishky and others, 1406.6312 | first find the real phrases (words together more often than by chance), then use them |

## Outside review (2026-12-25 01:29): right direction, said too strongly
| Held equal | odds of one event with a rare phrase against without |
|---|---|
| sum of rarity (table above) | 4.7 (3.4 to 6.6) |
| + the two rarest words | 3.4 (2.6 to 5.0) |
| + letters, hours, set, paper, length | 1.7 (1.1 to 2.8) |
| + article text, copied runs | **1.55 (1.1 to 2.1)** |
| + rarity of the word combination, side by side or not | 1.37 (.96 to 2.1) |

- **Standing together is not shown to matter;** two shared words that rarely meet in one article do as well (20, 39, 61% against 20, 37, 60%).
- On unseen sets the order of pairs goes from .661 to .670 with phrases, to **.725 with article text**, to .730 with both.
- The column "a common phrase" holds the rare ones too. "14 pairs" counts weak methods as well; of those over .60, 82 pairs are missed.
- Full text has no word order saved, only copied runs of five words: phrases stay with headline and excerpt.
- *Not the cause:* copied reports, same paper, hours, the largest events, one set.

## Plan
Not a method of its own: **a clue in C61**: sum of rarity of shared pairs of words **beyond** that of their single words, over headline and excerpt. Arm "without phrases" shows its worth. *Prediction:* F1 -.005 to +.01.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look at pairs, no method | more information than single words? | a little: about 1.5 times the odds beyond the other clues | clue for C61 |
| look100 | each as one added clue | phrases -2, +7, -3: not kept. Window of 3 as one vector -6, +10, -4 and whole sentence -5, +11, -5: not kept, they help two sets and harm one. **Rare combination, side by side or not: kept** (-10, -10, -7) | words that are rarely together at all, not words in a row |
