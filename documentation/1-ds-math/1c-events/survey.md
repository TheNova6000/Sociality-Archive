# Survey: detecting events

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-20. Labels: [read] = I read that part of the paper. [abstract] = abstract only. [tested] = our own data.

## The problem
Articles arrive one at a time. For each, decide: **does it join an event we have, or start a new one?** This has been studied since 1998 as "new event detection".

## What others did
| Work | Method | Useful to us |
|---|---|---|
| [Yang, Pierce, Carbonell 1998](https://doi.org/10.1145/290941.290953) [abstract] | Clustering 15,836 stories by content **and time** | Time helps separate similar events |
| [Allan, Papka, Lavrenko 1998, reprinted 2017](https://doi.org/10.1145/3130348.3130366) [abstract] | Single-pass clustering with a threshold | The simple idea behind our method |
| [Brants, Chen, Farahat 2003](https://doi.org/10.1145/860435.860495) [abstract] | TF-IDF updated as stories arrive | Rare words matter more |
| [Miranda et al. 2018](https://aclanthology.org/D18-1483/) [read in part] | Cosine to each event's centroid; threshold; timestamps | Same structure as ours, with trained weights |
| [Saravanakumar et al. 2021](https://aclanthology.org/2021.eacl-main.198/) [read in part] | TF-IDF plus neural models | **TF-IDF alone scored 93.9 B-Cubed F1**, "a tough baseline", on full articles |

**Gap:** those results use full article text. We mostly have headlines of about 10 words, so their scores don't carry over. We have to test it.

## Methods worth testing
| Method | Idea | Syllabus |
|---|---|---|
| Baseline | Every article is its own event | none |
| Jaccard | Shared words ÷ all words | Sets |
| TF-IDF words + cosine, online | Angle between an article and the event's average vector | Vectors, dot product, norm |
| TF-IDF letter pieces + cosine, online | Same, using 3 to 5 letter pieces, so "Ekadasi" and "Ekadashi" still match | Same |
| Average-link hierarchical | Sees all articles at once, then merges | Clustering |

K-means isn't used: it needs the number of events in advance, and we don't know it.

## Measuring it
- **Pairwise precision:** of pairs we joined, how many belong together? **Pairwise recall:** of pairs that belong together, how many did we join?
- **B-Cubed** scores each article and averages. [Amigó et al. 2008](https://doi.org/10.1007/s10791-008-9066-8) compared such metrics; their abstract wasn't available to me. [van Heusden et al. 2022](https://doi.org/10.1145/3539813.3545121) [abstract] argue it is **too generous**, because an article gets credit for matching itself. Most of our events have one article, so this affects us. Pairwise is our main measure.
