# Pre-registration 009: finding copies using the article text

> **Guide.** *What:* A plan written before its test, with the result added. *Use it when* you check what was promised and what came out. *Watch out:* locked: this line was added on 2026-12-25, nothing below was changed.

Status: **LOCKED on 2026-12-20**, before any pair was labelled or scored. Follows the failures of [004](prereg-004-wording.md) and [005](prereg-005-wording-again.md). Background: [problem-space.md](../problem-space.md).

## Question
With facts about the article's text, can we tell shared copy from separate reporting?

## Data
- Articles from the four papers that let us read pages: The Hindu, Telangana Today, Siasat, New Indian Express.
- Pairs from **different papers**, published within 72 hours of each other.
- Up to 40 pairs from each band of text cosine: 0.30 to 0.50, 0.50 to 0.70, 0.70 to 0.85, 0.85 and over. Shuffled.

## Answer key
- **Same copy** = the two openings share sentences or long phrases, so one text lies behind both. Light edits still count.
- **Separate** = same event or topic, but written separately.
- Labelled by AI (Claude) from the headline and first 300 characters only, with no score shown. One labeller, not checked by a person.

## Split
Pairs that share an article stay together. Whole groups go at random to **dev** (choose) or **test** (run once).

## Methods
1. Headline letter-piece cosine, as in 005 (old)
2. Text cosine
3. Jaccard of 5-word runs
4. Containment of 5-word runs: shared runs ÷ runs in the shorter article
5. Containment of names and numbers

Cut-offs 0.02 to 0.98 in steps of 0.02. On dev, take the best F1 among settings with precision of at least 0.90. That one method goes to test.

## Pass marks on test (the same as in 004 and 005)
Precision at least **0.90** and recall at least **0.80**.

## Predictions
1. Containment of runs wins, because a paper that shortens an agency report still keeps its sentences.
2. Text cosine does worse: two separate reports of one event use the same words.
3. The headline method misses copies with rewritten headlines.

## Known limits, stated in advance
- The methods see the whole text, while the labels come from the opening. A copy with a rewritten opening would be labelled wrongly.
- Choosing pairs by text cosine means the scores describe this mix of pairs, not all news.
- AI-rewritten copies would escape.

## Change log
- 2026-12-20, after labelling and before any score: 139 pairs, because the two highest bands had only 36 and 23. 34 are same copy.
- Borderline pairs, decided before scoring. Counted as same copy: one long sentence nearly identical, the rest different (Safoora Zargar, ED searches, Young India schools, Nagercoil, Chevella collision). Counted as separate: same press release, but reworded throughout (HYDRAA farmhouses, job mela, TG SAFE).

## Result
**FAILED on precision.** Run once on 2026-12-20. Chosen on dev: Jaccard of 5-word runs, cut-off 0.32.

| Method | Cut | Dev P / R / F1 (70 pairs, 18 same copy) | Test P / R / F1 (69 pairs, 16 same copy) |
|---|---|---|---|
| Headline (old) | 0.72 | 0.92 / 0.61 / 0.73 | 0.47 / 0.44 / 0.45 |
| Text cosine | 0.78 | 0.92 / 0.61 / 0.73 | 0.78 / 0.88 / 0.82 |
| **Jaccard of runs** | **0.32** | **0.93 / 0.78 / 0.85** | **0.74 / 0.88 / 0.80** |
| Containment of runs | 0.82 | 1.00 / 0.44 / 0.62 | 1.00 / 0.44 / 0.61 |
| Names and numbers | 0.94 | 1.00 / 0.44 / 0.62 | 0.55 / 0.38 / 0.44 |

Marks: precision 0.90 (got 0.74), recall 0.80 (got 0.88). 14 right, 5 wrong, 2 missed.

**Why it failed.** The 5 "wrong" pairs share 90 to 403 five-word runs each. The middle separate pair shares 18. That is too much for chance. They probably contain the same agency text further down, which the labeller couldn't see, because the labels came from the first 300 characters. This was listed as a limit in advance. It is a likely explanation, not a proven one. **The labels were not changed, and the result stays a fail.**

**Predictions**
1. Containment wins: **no.** Jaccard won on dev.
2. Text cosine does worse: no clear difference on test (0.82 against 0.80).
3. The headline method misses rewritten headlines: yes, recall 0.44.

**What we learned.** Article text is far better than headlines (test F1 0.80 against 0.45). But "copy: yes or no" is the wrong question, because many articles are part agency text, part own reporting.

**Next:** show the measured share, such as "43% of phrases in common", instead of a yes or no. Test it on new articles, with labels made from the whole text.
