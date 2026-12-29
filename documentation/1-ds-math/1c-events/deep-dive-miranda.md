# Deep dive: the Miranda method for grouping news into events

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-21. The plan was written before any of these versions was run. Both papers were read in full or nearly so.

- **Main paper:** [Miranda et al. 2018, Multilingual Clustering of Streaming News](https://aclanthology.org/D18-1483/)
- **Follow-up:** [Saravanakumar et al. 2021, Event-Driven News Stream Clustering](https://aclanthology.org/2021.eacl-main.198/)

## Why this method
It solves our problem with our tools: articles arrive one by one, TF-IDF, cosine, group averages. It reached F1 94.1 on 8,726 English articles.

## What made it work, in their own tests
| Part | Without | With | Measure |
|---|---|---|---|
| **Learning when to start a new event** | 82.8 | **94.1** | F1 |
| **Time** | 86.5 | **96.9** | Picking the right event, accuracy |
| Names | 85.9 | 86.5 | Same |
| Lemmas (word roots) | 85.5 | 85.9 | Same |
| SVD instead of TF-IDF | | "significantly worse" | |
| Neural embeddings alone, instead of TF-IDF (follow-up) | 86.8 | 69 | B-Cubed F1 |

Time alone is useless (F1 61.1). It only helps next to the words.

## How it sees the news
1. An article is **several** vectors, not one: title, body and names, each kept apart.
2. An event is the **average** of its articles, plus three clock times: oldest, middle, newest.
3. Comparing an article with an event gives a short list of numbers: one cosine per vector, and three "how close in time" values, e^(−gap² ÷ 2σ²), with σ = 72 hours.
4. **Question 1, which event is closest?** A learned weight for each number.
5. **Question 2, is even the closest one good enough, or is this new?** A second learned model. A single cut-off fails here, because a good match can be high words with a small gap, or very high words with a big gap.

## How we differ from them
| | They | We |
|---|---|---|
| Articles per event | about 39 | about 1.3 |
| Training articles | 12,233 | 555 |
| Text | Always | Missing for two papers |

Their F1 can't be expected here. Big events make many easy pairs; ours are mostly single articles, where starting a new event is nearly always right.

## What we take apart
| Branch | Versions |
|---|---|
| A. Words | headline; title words; text; names; all |
| B. Time | none; Gaussian; exponential; σ of 12 to 96 hours; oldest, middle, newest |
| C. Weights | equal; learned |
| D. New event? | one cut-off on the learned score; a second model, as in the paper |
| E. What an event is | average; its closest article; its newest article |
| F. Our additions | conflicting numbers; conflicting places; same paper; SVD |

Learning uses **logistic regression** in place of their SVM. Both draw a straight boundary. Logistic regression is easier to explain, and it gives a probability.

## Keeping it honest
- A model never judges an article whose story it learned from. Stories are split into 5 parts; each part is judged by a model trained on the other 4.
- Every version is scored the same way: all 555 articles in one stream, best F1 with precision of at least 0.80.
- These labels have been seen many times. Results here **choose** a method. The proof is a new test on new articles.

## Predictions
1. Learned weights with time beat the fading method (F1 0.614).
2. Time helps more than names do.
3. SVD doesn't help.
4. The second model helps less than in the paper, because we have 22 times fewer training articles.

---

# What we found (2026-12-21)

All on the 555 seen articles: best F1 with precision of at least 0.80. Learned versions are the average of 5 random splits.

| Branch | Best | F1 | Verdict |
|---|---|---|---|
| Start: headline only | | 0.494 | |
| A. Words | all four clues, no time | 0.593 | Helps. Title words and names matter; text adds little |
| B. Time | headline + text, exponential 24 h | 0.626 | Helps almost every recipe. Four clues, Gaussian 36 h: 0.616 |
| C. Learned weights | added time, Gaussian 72 h | 0.599 | **No better than equal weights** |
| D. Second model for "new event?" | | 0.597 | No gain here. It was the biggest gain in the paper |
| E. Event = closest or newest article | closest | 0.572 | Worse than the average |
| F. Number, place, same-paper conflicts; SVD | number | 0.590 | No gain from any of them |
| **G. Whole window at once** | **average link** | **0.672** | **The biggest step after time** |
| H. Story first, then events inside it | no extra rule inside stories | 0.672 | No gain. Stricter rules inside a story, or removing what its articles share, made it worse |

## Why the papers' best part didn't work for us
Learning needs examples. We have 128 cases of an article joining an existing event; they had about 11,600. With more checked labels this is worth trying again.

## What the errors showed
Every version of "one by one" stopped at 0.63 or below, so we looked at the missed pairs. The pieces were right, but split: two pairs of reports about one Maoist weapons find, two pairs about one traffic notice. A decision made one article at a time is never looked at again.

[Staykovski et al. 2019](https://ceur-ws.org/Vol-2342/paper6.pdf) (B-Cubed F1 94.4) and [Linger & Hajaiej 2020](https://arxiv.org/abs/2004.08123) (93.9) beat Miranda (92.4) on the same data. Both link all similar pairs in a window first, then find tight groups. Staykovski also found learned weights no better than plain ones.

Two tests agree with this reading. Average linking gave 0.668, and one by one followed by a "second look" that joins whole groups also gave 0.668. Resampling whole stories, both beat one by one (the 0.616 version) at least 99% of the time.

**Checked again later:** the whole window wins in 27 of 27 settings. See [does-the-score-mean-anything.md](does-the-score-mean-anything.md), and [papers-dissected.md](papers-dissected.md) for why papers score higher.

## Our predictions
1. Learned weights with time beat 0.614: **no**, 0.599 at best.
2. Time helps more than names: **unclear.** With equal weights time added 0.02. With learned weights, time added 0.08 and names 0.05, with overlapping ranges.
3. SVD doesn't help: yes.
4. The second model helps less than in the paper: yes, almost nothing.

## Limits
- About 50 versions on one set of labels. Some of the gain is luck.
- A few events of 3 to 7 articles hold most of the true pairs, so a few headlines move the score.
- Louvain, which Staykovski used, wasn't tested. It needs the `networkx` package.
- Word rarity comes from the whole archive, so scores move a few points as it grows. The old method went from 0.66 / 0.52 to 0.69 / 0.50 (precision / recall) within two hours.
