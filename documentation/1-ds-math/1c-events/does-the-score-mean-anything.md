# Does our score mean anything?

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-21. The questions and predictions below were written before any of these checks was run.

We have F1 0.67 on seen articles. A score can look good for the wrong reasons. So we ask what the system **does**, not how to raise the number.

## Questions and predictions
| # | Question | Check | Prediction |
|---|---|---|---|
| 1 | Is it luck? | Shuffle the groups; group by time alone; group at random | Near 0. Not luck |
| 2 | Is it the best of many tries? | Choose the method on half the stories, score it on the other half, 500 times | Drops by about 0.05 |
| 3 | Does it find **events**, or only **topics**? | Can a clue rank a true partner above the most similar article from another event? | Good against unrelated news, weak against the same story |
| 4 | Which step fails: picking the partner, or knowing there is none? | Measure each alone | "Is this new?" is the weaker one |
| 5 | Does it read meaning? | Change the place, number or outcome in a headline. A reader sees another event | It doesn't notice |
| 6 | Why do papers get 94? | Make our data like theirs: no single articles, one event per story | Our score jumps without any change to the method |
| 7 | Do other methods see something different? | DBSCAN, HDBSCAN, affinity propagation, k-means told the right number, BM25, topic models | None clearly better; all use the same word overlap |

## Limits known in advance
- Our "stories" were partly made with headline similarity, so check 3 also uses a version that doesn't need them.
- One AI labeller. If the labels are wrong, every check inherits it.

---

# Results (2026-12-21)
All on the 555 seen articles. Scripts: `study_score.py`, `study_cutoff.py`, `study_window.py` in `pipeline/validate/`.

## Predictions against results
| # | Predicted | Found | Right? |
|---|---|---|---|
| 1 | Not luck | Ours 0.668. Shuffled 500 times: average 0.001, highest 0.016. Time alone: 0.016 at best | Yes |
| 2 | Drops by about 0.05 | The winner of 493 versions looked like 0.69, but scored **0.61** on unseen stories, with precision 0.74 | Worse than predicted |
| 3 | Topics, not events | A true pair beats unrelated news 99% of the time, and news from the same story 90% | Partly. It sees more than topics |
| 4 | "Is this new?" is weaker | With a partner present, it ranks one first 92% of the time. At our cut-off, 25% of articles with a partner are left alone, and 8% of single articles pass wrongly | Yes |
| 5 | Doesn't read meaning | Right. See below | Yes |
| 6 | Our score jumps on easy data | 0.69 → **0.95**, once the cut-off is chosen again for that data | Yes |
| 7 | No other method clearly better | Right | Yes |

## What the system really does
It measures **shared wording between articles published close together**. That usually means the same event, which is why the score is real. It has no idea what happened.

Headlines edited into a different event, scored on title similarity:
| Edit | Similarity |
|---|---|
| Two real headlines about one event (middle pair) | 0.33 |
| Another place | 0.88 |
| Another number | 0.93 |
| Opposite outcome ("dies" → "survives") | 0.90 |

Every edited headline scored above the middle real pair. Any method that only counts words has this blind spot.

## Where it fails
1. **Later reports.** All 15 true pairs more than 24 hours apart were missed. Within 12 hours, 35% were missed. Turning fading off finds only 2 of the 15, because later reports also use different words ("All set for Teppotsavam" → "Godavari turns into a sea of devotion"). **Our goal is timelines, so this matters more than the F1.**
2. **One cut-off for every story.** With a perfect cut-off per story, F1 would be 0.89. That is cheating, and random scores given the same help reach 0.75, so only part of the gap is real. Two published ways to adapt the cut-off (CSLS, local scaling) gave no clear gain.

## Other methods
| Method | Best F1 with precision of at least 0.80 |
|---|---|
| **Average link, four clues** | **0.67** |
| Complete link | 0.64 |
| Single link, DBSCAN, mutual nearest neighbours | 0.61 (they act alike here: a chain of good links joins a group) |
| K-means, **told** the right number of events | 0.52, precision only 0.55 |
| Affinity propagation | 0.50 |
| BM25 | 0.27 |
| HDBSCAN, NMF topics, LDA topics | never reach precision 0.80 |

Topic models fail for a clear reason: 50 topics can't hold 427 events. They find subjects.

## A flaw in how we chose
"Best F1 with precision of at least 0.80" is unstable. A tiny change near the line makes scores jump. Under that rule, the whole window beat one by one in 15 of 27 settings. Without it, **27 of 27**, also on unseen stories. So the whole-window finding is solid, and our way of picking settings was noisy.

Without the rule, the simpler **headline + text** does best: F1 0.72 (precision 0.74, recall 0.70, cut-off 0.24). It beats the locked version in 94% of resamples, but misses our precision mark. It is added to the final test as a side experiment. **012 is still the method we judge.**

## Still unknown
- All labels come from one AI labeller. Without labels from people, we can't say how well people would agree.
- Two days of news. We can't measure long-running events at all yet.
