# The papers, taken apart

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-21. For each: what it claims, how it works, and why its number isn't ours. I read the parts on method, data and results, not every page.

## Systems that group news
| Paper | Claim | How it works | What carries it | Why we can't expect its number |
|---|---|---|---|---|
| [newsLens 2017](https://aclanthology.org/W17-2701/) | 89.8 B³ (as tested by Staykovski) | Keywords; link articles sharing several; find communities | Sliding window | Big stories over months |
| [Miranda 2018](https://aclanthology.org/D18-1483/) | 92.4 B³, 94.0 F1 | Nine TF-IDF vectors, time, learned weights, learned "is it new?" | The "is it new?" model: 82.8 → 94.1 | 12,233 training articles; about 39 per story |
| [Staykovski 2019](https://ceur-ws.org/Vol-2342/paper6.pdf) | 94.4 B³ | TF-IDF cosine in a window, then communities | Seeing the window together; plain TF-IDF beat doc2vec | Same data |
| [Linger 2020](https://arxiv.org/abs/2004.08123) | 93.9 B³ | Batches, communities, then replays old groups | Replaying lets groups merge or split later | Same data |
| [Saravanakumar 2021](https://aclanthology.org/2021.eacl-main.198/) | 94.8 B³ | TF-IDF + BERT trained on event pairs + time | TF-IDF does most of it: BERT alone got 69 | Same data |
| [USTORY 2023](https://arxiv.org/abs/2304.04099) | 79 to 83 B³ | Sentence embeddings, weighted towards each story's current keywords | Knowing the story's theme | Two of its datasets only keep stories with 50 or more articles |

**The same systems fall when someone else tests them.** In USTORY's tests, without training labels, Miranda gets 0.71 and Staykovski 0.67 on one dataset. Their own papers say 0.92 and 0.94. The setup differs, so this doesn't show the originals are wrong. It shows the number belongs to the **method and the test together**.

## Papers on the harder question: same event, or only the same topic?
| Paper | What it found |
|---|---|
| [Kumaran & Allan 2005](https://aclanthology.org/H05-1016/) | Compares names, topic words and full text separately: same topic with different names suggests a new event. A significant gain on all their collections |
| [Headline Grouping 2021](https://aclanthology.org/2021.naacl-main.255/) | **Closest to our problem:** pairs inside one long story. People reach F1 0.90, the best trained model 0.83, time alone 0.59. It needed a language model trained on labelled pairs |
| [SemEval 2022 Task 8](https://aclanthology.org/2022.semeval-1.155/) | Articles rated on place, people, time and narrative. Narrative follows overall similarity most closely (0.88), then named entities (0.79) |

## Papers warning about scores
| Paper | Warning | Does it apply to us? |
|---|---|---|
| [Upadhyay 2016](https://aclanthology.org/C16-1183/) | Ignoring single-article events and splitting by topic first gives a simple baseline "unrealistically high scores" | Yes. We keep both difficulties in |
| [Cattan 2021](https://arxiv.org/abs/2106.04192) | A model fell by 33 points under realistic testing. Doing nothing scores 62 on B³ | Yes. **Doing nothing scores 0.87 B³ on our data**, so B³ is nearly useless for us |
| [Bugert 2021](https://arxiv.org/abs/2011.12249) | Systems built on one dataset don't carry over to others | Yes. Ours is built on two days of Telangana news |
| [CheckList 2020](https://aclanthology.org/2020.acl-main.442/) | Accuracy overestimates ability, so test behaviours | We did: edited headlines fool it |

## Why theirs worked and ours didn't
**Mostly, we asked a harder question.** Their data has few single articles, and a "story" is a whole topic. Ours is 64% single articles, with several events inside one story.

We tested this by making our data like theirs. Same method, best cut-off each time:
| Our data | F1 |
|---|---|
| As it is | 0.69 |
| No single articles | 0.85 |
| One event per story | 0.86 |
| Both | **0.95** |

So our method isn't worse than theirs as far as we can tell. (Our "stories" were partly built with headline similarity, so treat 0.95 as approximate.) The sure test is to run it on their dataset.

## What this means for us
1. Word counting answers "same topic, same time?" well. It is close to its limit on "same event?".
2. The next real step must compare **who, where and what happened**, not more words or another clustering method.
3. Long events need a second step that links today's event to yesterday's. Miranda, Linger and USTORY all carry stories forward.
