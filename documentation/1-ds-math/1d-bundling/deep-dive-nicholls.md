# Deep dive: the Nicholls method for shared text

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-21. Paper: [Nicholls 2019, Detecting Textual Reuse in News Stories, At Scale](https://ijoc.org/index.php/ijoc/article/download/9904/2777) (main parts read). **Some branches tried on articles already seen. No final test yet.**

## Why this method
It asks our question about news: how much of this article is shared, and why? It uses runs of words, which we already store.

## How it sees the news
1. Cut every article into runs of 5 or 7 words.
2. A run found in two articles is shared text.
3. **Ask why it is shared:** agency copy, press release, quotation, stock phrase, or unexplained.
4. Report a **share**, not "copied: yes or no".

## What made it work
| Part | What the paper found |
|---|---|
| Share of runs | Pairs with at least 20% in common were all real reuse. Below 5%, all were chance or one or two shared quotes |
| Drop very common runs | Runs used more than 20 times were checked by hand for stock phrases |
| Keep quotes apart | Two reporters at one speech share its quotes without copying |
| Agency credit | Most reused text was agency copy: 27.3% of everything, against 1.1% unexplained |

It also warns that shared text isn't proof of plagiarism.

## What this says about our failed test 009
Our 5 "wrong" pairs share 33% to 44% of their runs (Jaccard), or 53% to 62% of the shorter article's runs. The paper's 20% uses 7-word runs, so the two aren't exactly comparable. It still supports our suspicion that the labels, made from the opening lines only, missed copying further down. **009 stays a fail.**

## Done now
The page reader marks runs that lie inside quotation marks, from 2026-12-21. The 734 pages read earlier don't have this, because their text wasn't kept.

## Branches to test on the 21 to 22 December articles
| Branch | Versions |
|---|---|
| A. Run length | 5 words (stored now). 7 needs another change to the reader |
| B. Share of what | both articles together (Jaccard); the shorter article |
| C. Quotes | counted; left out |
| D. Common runs | all; drop those in 5 or more articles |
| E. Agency | does a PTI, ANI or IANS credit predict a high share? |

## First results (2026-12-21)
On the 139 pairs already seen, so this only helps us choose. `pipeline/validate/compare_copies_nicholls.py`

| Share of the shorter article | Pairs | Labelled same copy |
|---|---|---|
| 0 to 5% | 45 | 0 |
| 5 to 20% | 35 | 3 |
| 20 to 50% | 22 | 3 |
| 50 to 80% | 21 | 13 |
| 80 to 100% | 16 | 15 |

- **Below 5%, nothing was labelled a copy.** This fits the paper. Above 80%, almost everything was.
- **The middle is mixed**, so a yes or no loses information. Show the share.
- **B.** Both ways of measuring score the same (F1 0.79 and 0.78). "Of the shorter article" is easier to explain.
- **D.** Dropping common runs doesn't help. Page furniture is already removed.
- **E.** Both articles credit the same agency in only 9 pairs, and 22 of the 34 copies credit none. Credit can support a claim, but can't find copies alone.
- **C** (quotes) needs newly read pages.

## What we need
Labels from **people who open both links and read both articles in full**. About 40 pairs would be a start. Each pair: shared agency copy, shared quotes only, or separate.

## Not read
METER (Clough et al. 2002) grades articles as wholly, partly or not derived from an agency. Its PDF text is unreadable here, so we don't rely on it.
