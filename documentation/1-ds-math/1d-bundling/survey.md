# Survey: bundling articles that say the same thing

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-20. Labels: [read], [abstract], [tested] as before.

## Why
Ten papers printing one agency report is one source, not ten. A 2026 study found copies of another outlet for **18.9%** of 200,000 news articles, a lower bound; with three identical reprints instead of one report, one AI model accepted 0.71 of false claims instead of 0.06. [Copies Are Not Confirmations, read in part](https://arxiv.org/abs/2611.09203)

## What others did
| Work | Method |
|---|---|
| [Clough et al. 2001, METER](https://doi.org/10.3115/1073083.1073110) [abstract] | Classified newspaper articles by how much they depend on agency copy |
| [Seo and Croft 2008](https://doi.org/10.1145/1390334.1390432) [abstract] | Find reused sentences and passages, not only whole documents |
| [Nicholls 2019](https://ijoc.org/index.php/ijoc/article/download/9904/2777) [abstract] | Shared runs of words; separates agency copy, press releases and accidental overlap |
| Copies Are Not Confirmations 2026 [read in part] | 5-word runs, Jaccard at least 0.6. Caught 92% of edited reprints and **0%** of AI rewrites |

## What this means for us
- Those methods need full text. We have a headline and sometimes an excerpt, and 5-word runs are too long for a 10-word headline.
- **Headlines can show shared wording. They can't prove copying.** Two papers may both write "President Murmu arrives in Hyderabad". And a copy with a new headline is missed.
- So a bundle means "same wording", and the app must say that.

## Keep the differences
Bundling must not throw away what each paper changed. A bundle stores:
- **shared core:** words every member uses
- **per article:** words only it adds, and numbers that differ
- links to every original, so a bundle can be taken apart

## Methods to test
Letter-piece cosine (already built for events, with a higher cut-off); Jaccard of 2-word runs; containment of 2-word runs (shared ÷ the shorter headline), which handles a headline with words added at the end.
