# Pre-registration 003: can headlines alone be grouped into events?

> **Guide.** *What:* A plan written before its test, with the result added. *Use it when* you check what was promised and what came out. *Watch out:* locked: this line was added on 2026-12-25, nothing below was changed.

Status: **LOCKED on 2026-12-20**, before any method was run. The headlines had been read, to label them.

## Answer key
- 555 cleaned Telangana articles, published from 2026-12-18 12:00 to 2026-12-20 13:45 UTC, from 6 papers.
- Labelled by AI (Claude) from headlines in time order, without similarity scores. **One labeller, not checked by a person.**
- An event is one specific happening. A long story is split: the egg-donation case has separate events for bail, protests and the accusation.
- Saved in `pipeline/labels/events-2026-12-20.json`.

## Split by time
- **Dev:** the first 278 articles, for choosing settings.
- **Test:** the last 277, run once with the chosen settings.

## Methods
Baseline (all separate); Jaccard; TF-IDF words; TF-IDF letter pieces; words and letter pieces averaged; average-link hierarchical. The first five read articles in time order and never change an earlier decision.

Each is tried with title only, and title plus excerpt. Thresholds 0.10 to 0.70 in steps of 0.02. Word rarity (IDF) is learned from all collected headlines, without labels.

An event closes 72 hours after its last article. Our data covers about 50 hours, so **this window isn't tested**.

## Choosing
On dev, take the highest pairwise F1 among settings with precision of at least 0.80. A wrong merge is worse than a missed one, because it would make unrelated reports look like agreement.

## Pass marks on test
1. Pairwise precision at least 0.80
2. Pairwise recall at least 0.50
3. B-Cubed F1 above the baseline

The chosen method must be online. Hierarchical is there to show what reading everything at once would gain.

## Predictions
1. TF-IDF beats Jaccard.
2. Letter pieces beat whole words, because names are spelled differently.
3. Precision passes; recall is close to the line, because headlines about one event can share few words.

## Change log
(empty)

## Result
Run on 2026-12-20. Chosen on dev: **letter pieces, title plus excerpt, cut-off 0.38**.

| Method | Text | Cut | Dev P / R / F1 | Test P / R / F1 | Test B-Cubed F1 |
|---|---|---|---|---|---|
| Baseline | | | | | 0.869 |
| Jaccard | title | 0.26 | 0.90 / 0.47 / 0.62 | 0.71 / 0.41 / 0.52 | 0.909 |
| Jaccard | title+excerpt | 0.22 | 0.80 / 0.42 / 0.55 | 0.84 / 0.32 / 0.46 | 0.908 |
| Words | title | 0.32 | 0.81 / 0.55 / 0.66 | 0.68 / 0.51 / 0.59 | 0.919 |
| Words | title+excerpt | 0.42 | 0.82 / 0.47 / 0.60 | 0.90 / 0.36 / 0.51 | 0.912 |
| Letters | title | 0.42 | 0.93 / 0.51 / 0.66 | 0.85 / 0.44 / 0.58 | 0.920 |
| **Letters** | **title+excerpt** | **0.38** | **0.82 / 0.62 / 0.71** | **0.82 / 0.50 / 0.63** | **0.922** |
| Both | title | 0.34 | 0.84 / 0.54 / 0.66 | 0.71 / 0.49 / 0.58 | 0.920 |
| Both | title+excerpt | 0.38 | 0.80 / 0.58 / 0.67 | 0.82 / 0.50 / 0.63 | 0.923 |
| Hierarchical | title | 0.28 | 0.82 / 0.72 / 0.77 | 0.65 / 0.54 / 0.59 | 0.908 |
| Hierarchical | title+excerpt | 0.32 | 0.80 / 0.68 / 0.74 | 0.83 / 0.56 / 0.67 | 0.929 |

**All three marks passed, but only just.** Precision 0.823 (51 of 62 joined pairs). Recall 0.505 (51 of 101). B-Cubed 0.922 against 0.869.

**How sure are we?** Resampling whole events 3,000 times gives 95% ranges of 0.61 to 0.97 for precision and 0.33 to 0.68 for recall. Recall fell below 0.50 in 47% of resamples. Treat this as "good enough to continue", not proven.

**Correction, 2026-12-20: this pass doesn't hold when all the articles are grouped together.** The test above grouped 277 articles on their own. Grouping all 555 at once, as the real program does, gives:

| Articles | Cut | Precision | Recall |
|---|---|---|---|
| Dev half alone | 0.38 | 0.80 | 0.62 |
| Test half alone | 0.38 | 0.83 | 0.51 |
| **All 555 together** | **0.38** | **0.66** | **0.52** |
| All 555 together | 0.48 | 0.83 | 0.35 |

Of the 57 joins across the two halves, 35 were wrong. Most are the same *story* but a different *event*, such as two gold medals at one games. **So event detection doesn't meet its marks in real use.** The halves alone differ slightly from the table above, because word rarity now comes from a larger archive.

**Predictions**
1. TF-IDF beats Jaccard: yes, for every version tested on the same text.
2. Letter pieces beat words: yes with the excerpt (0.63 against 0.51); on titles alone they were level (0.58 against 0.59).
3. Precision passes, recall close to the line: yes.

**What goes wrong**
- *Missed:* the same event in different words. "ED raids 12 locations over food adulteration" and "searches on ghee, spices companies" share almost nothing.
- *Wrongly joined:* similar wording, different happening. Drunk-driving counts for Hyderabad and for Cyberabad; two Singareni stories.

**What might help, not tested:** fuller text, or place and person names as separate features. Both need a new pre-registration.
