# Problem space: why two parts failed, and what could solve them

> **Guide.** *What:* Why events and bundling failed at first. *Use it when* you wonder why the method was changed. *Watch out:* describes 20 and 21 December; since replaced.

Date: 2026-12-20. Covers event detection (1c, weak) and copy detection (1d, failed twice).
Labels: [read] = read in the paper. [abstract]. [tested] = our own data.

## The shared cause
Both parts saw a headline of about 10 words. A headline is written to be different from other papers' headlines, so it hides exactly what we look for.

| Failure [tested] | Example | What was missing |
|---|---|---|
| Same event, different words | "ED raids 12 locations over food adulteration" / "searches on ghee, spices companies" | The article's text, which names the same agency, places and products |
| Different event, same words | Drunk-driving counts for Hyderabad / for Cyberabad | Names and numbers |
| Copy with a new headline | Not visible at all | The article's text |
| Same headline, written separately | "President Murmu arrives in Hyderabad" | The article's text |

## More information: the article itself
Four of six papers let us read article pages, with the text in machine-readable form [tested]. Times of India refused (403). The Hans India refused 8 of 14 pages, so we stopped asking. Both keep headline and excerpt only.

We read a page once, in memory, and keep facts about it: word counts, names, fingerprints of 5-word runs, the agency credit, and a 300-character lead. **The text is not saved.**

## Solutions others found
| Idea | Evidence | Fixes |
|---|---|---|
| **5-word runs, compare sets** | Caught 92% of edited reprints [Copies Are Not Confirmations, read in part](https://arxiv.org/abs/2611.09203); [Nicholls 2019, read in part](https://ijoc.org/index.php/ijoc/article/download/9904/2777) | Copy detection |
| **Drop runs seen in many articles** (copyright notes, "also read") | Raised precision to 0.97 in the first paper [read] | False copies |
| **Names carry the signal** | "The entities carry the signal and the quotations add nothing" [read]. [Montalvo et al. 2014](https://doi.org/10.1002/asi.23175) and [Zhang et al. 2007](https://doi.org/10.1145/1277741.1277780) [abstract] | Events |
| **Title, text and names as separate vectors, added with weights** | [Miranda et al. 2018](https://aclanthology.org/D18-1483/) [read in part] | Events |
| Cosine for reuse needs a high cut-off, 0.65 in one study | Nicholls, citing Boumans et al. [read] | Copy detection |

**Known blind spot:** AI-rewritten copies escaped run matching completely in that paper. We can't catch those either.

## What we will compare
**Copies:** headline only (old); text cosine; Jaccard of runs; containment of runs (shared ÷ shorter article); share of names and numbers in common.

**Events:** headline + excerpt (old); text; names; headline + text; headline + text + names.

**Not tried:** neural embeddings and language models. They may score higher, but they are outside the syllabus, heavy for a laptop, and hard to defend.

## What the comparison showed (2026-12-20)
- **Copies:** text helps a lot, but the test still failed. See [009](1d-bundling/prereg-009-copies-from-text.md).
- **Events:** text hardly helps. On all 555 articles, with precision of at least 0.80, the best F1 was 0.515 for headline + text, against 0.494 for the old method. Names alone were useless (0.017).
- **The real event problem is time.** Follow-ups in one story look alike, so they get joined days later. Letting similarity fade with time raised F1 from 0.494 to 0.614 on seen articles. Looking at the whole window at once raised it to 0.668. See the [deep dive](1c-events/deep-dive-miranda.md). The real test is [012](1c-events/prereg-012-whole-window.md).

## How we avoid fooling ourselves
- All labels used so far have been seen. They are for **choosing** only.
- The final test uses articles published **after** this comparison, labelled before any method runs on them.
- Pass marks stay the same as before: they are not lowered because a part failed.
