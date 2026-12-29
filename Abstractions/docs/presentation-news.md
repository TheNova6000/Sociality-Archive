# Grouping news into events: a summary for the presentation and the viva

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Written 2026-12-24 from the result files. Every number has its source in the last table. Labels were made by AI and are not yet checked by a person: say so when asked.

## The story in five sentences
1. Sociality shows news by **event**, so it must decide which articles report the same thing, without being told how many events there are.
2. The app reads articles **one by one** and joins an article to an event if the wording is close enough.
3. We froze one simple recipe that looks at **all articles at once**, and tested it a single time on 563 new articles.
4. It scored **F1 .616 against .417** for the app: it finds 58% of the true pairs instead of 30%.
5. About twenty published or own alternatives did not beat it for sure; all methods that count words end at about **.67**, while a careful reader reaches **.96** on the same headlines. What is missing is understanding.

## The recipe
| Step | What | Course idea |
|---|---|---|
| 1 | Cut headline and excerpt into pieces of 3 to 5 letters; rare pieces count more (TF-IDF) | vectors, logarithm |
| 2 | Compare two articles by the angle between their vectors (cosine) | dot product, norm |
| 3 | Multiply by e^(-hours apart / 48): old news fades | exponential |
| 4 | Join the two closest groups again and again, by the average of all their pairs; stop below .24 | hierarchical clustering, trees |

**Why .24?** Chosen on older articles. On three labelled sets the other two always choose .24. It is the best value on two of them; on the new articles .20 would have been a little better (.626 against .616), but choosing it afterwards would be cheating. **Is it fast?** The whole archive of 15,688 articles takes about 12 seconds, because groups can only form inside chains of pairs above .24.

## The clean test
| 563 new articles, 420 events, 276 true pairs | Precision | Recall | F1 (95% range) |
|---|---|---|---|
| App today | .680 | .301 | .417 (.31 to .53) |
| **Simple recipe** | .652 | .583 | **.616 (.48 to .75)** |
| Recipe with article text | .712 | .565 | .630 (.51 to .75) |
| Our earlier method 012 | .825 | .428 | .563 (.42 to .71) |

Gain over the app **+.199 (+.110 to +.280)**. It stays without the five largest events, and with the labels of a second, blind reader (.604 against .417).

## What we tried and dropped
| Idea | Result |
|---|---|
| Our general grouping system, unchanged | F1 .004: it puts all news into one group |
| Learned judge | level with the simple recipe |
| Facts: what happened, numbers, day, place | no better than shuffled facts for the judge |
| Louvain, label propagation, Markov and five more ways to group | all below average link |
| BM25, whole words, names, separate fields, enrichment by neighbours | none better for sure; enrichment harms |
| A rule learned on 20,056 public headline pairs | does not beat the recipe |
| Word vectors, averaged for each article | .243: shows the topic, not the event |
| **The same vectors matched word by word (own idea)** | **.643**, level with the recipe (.642) |
| Gradient descent on that space (own idea) | with pull and push .632, level; a slow climb rests at levels on made-up news, not on real news |
| Does real news have levels? (own idea, tested against shuffled news) | not shown: groups are real, clear steps between levels are not seen |
| The same on 1,647 public headlines, time left out | the grouping that stays longest while zooming agrees with ten stories marked by people at .84 (ARI), without labels. A first clue, not proof |
| One rule used again: words, articles, events, stories (look97) | **not passed** on our news: .563 against .525 for the normal tree, difference not shown; it also joins news of one kind, e.g. all court rulings. Public headlines: .825, stops by itself |
| Going inside a wrong group again (look98) | **passed on known data:** stories .335 to .562; the group of all court rulings fell into cash-for-vote, HYDRAA and RTI portal. Not shown better than the normal tree (.525) |
| **Everything together (look100)** | **passed on used data:** letters + article text + first sentences .689, recipe .625 in the same run (.642 before the archive grew; not shown against that). A small explainable rule .699; with the entropy ladder .720, the best of 13 tries. Final proof on new articles is still to come |
| All tools as suggestions (look101) | not passed: .698 against .699. The hints improve the guess for pairs, not the groups |
| My own language model, HBCL (counts only), as a clue | guesses words 21% better (perplexity), but only level at grouping: .638 against .642 |
| My own memory system, Bay's lab: concepts, support, slow forgetting | together .649 against .642 (could be luck); on American news slow forgetting lifts the recipe from .499 to .596 at the same cut (data seen before) |
| The same as three separate memory blocks | no gain: .642 against .642; on American news .499 with all three blocks, .596 with slow forgetting alone |
| Learning by itself which words mean the same, from groups it is sure of | found hc = high court, ceasefire = truce, 370 pairs in all; score +.004 to +.010 (could be luck) |
| Article text | the one steady lead: better on all three sets, gain not proven |

## Does it work on other news? (clean test, 2026-12-24)
510 American articles about 241 shootings, labelled by people, never used before, nothing changed: **recipe .499, the app's way .495. No gain.** Two reasons: reports there often come days later, and our recipe finds none that are two or more days apart; and all articles share the same words, so the cut .24 is too strict. With the whole article text the recipe reaches .654 with no wrong join. Honest sentence: *"Our settings fit our news; the method needs new settings for other news."*

## Questions that may come
- **Why F1 and not accuracy?** Almost all pairs are strangers. Joining nothing would be over 99% accurate and useless.
- **What do precision and recall mean here?** Precision: of the pairs we joined, how many belong together. Recall: of the pairs that belong together, how many we joined.
- **Is .616 good?** It is a clear step up from .417, and still not good enough for readers: about one joined pair in three is wrong. We would want .80 precision.
- **Why do papers report .94?** Miranda et al. 2018 report F1 .94 and B-Cubed .92 on their own collection. That is other data, with other labels, so the numbers cannot be set side by side; we have not run our recipe on theirs. Our news is hard in one clear way: 563 articles form 420 events, 1.3 articles each, so most articles have no partner; their training news has about 39 articles a story. Published numbers also fall when others test them: Miranda scored .71 in the tests of the USTORY paper, without training labels. And B-Cubed flatters on such news: on our earlier data, joining nothing already scored .87.
- **How do you know it is not luck?** One recipe fixed before the test, labels made before any method ran, one test, events drawn again 5,000 times for the range.
- **Who made the labels?** AI, by a written rule. A second AI reader agreed at F1 .964. That shows the rule is steady, not that it is right.
- **Why no neural network?** It was ruled out for version 1: every step must be explainable. The measured gap (.67 to .96) is the case for version 2.
- **Is it in the app?** No. It is ready and waits for a decision.

## Honest limits
Two days of news, one state, English only; on American news the recipe did not beat the app (EX28). AI labels. The recipe's settings came from older articles of the same week. Missing text for 40% of the new articles, because some papers do not allow their pages to be read, and we respect that.

## Sources of the numbers
| Number | File |
|---|---|
| Clean test | `results/ex27/recount27.txt`; plan and review: `docs/experiment-log-ex.md`, EX27 |
| Second reader | `results/second-reader/agreement.txt` |
| Unchanged system, learned judge | `results/ex26/recount26.txt` |
| Facts | `results/look80/recount80.txt` |
| Nine ways to group, eight ways to compare | `results/look84/recount.txt`, `results/look85/recount.txt` |
| Public headlines, word vectors | `results/look82/recount82.txt`, `results/look83/recount.txt` |
| Other news | `results/ex28/recount28.txt`, `after28.txt` |
| Bay's lab memory | `results/look88/recount.txt`, `recount88.txt`, `results/look89/`, card C53; `results/look90/`, card C54 |
| Word-by-word matching | `results/look92/recount.txt`, card C56 |
| Story level | `results/look91/story-level.txt`, card C55 |
| Gradient descent | `results/look93/recount.txt`, card C56 |
| HBCL clue | `results/look87/recount.txt`, card C52 |
| Whole archive in seconds | card C45, section 5 |
| .87 for joining nothing; Miranda .94, .92 and .71; 39 articles a story | main project, `documentation/1-ds-math/1c-events/papers-dissected.md` |
| 1.3 articles an event | 563 articles, 420 events (EX27) |

**Say it carefully (outside audit, 2026-12-25 02:12):** ".96" is one AI agreeing with another AI, not people. "Counting words ends at .67" holds for headline and excerpt only. "What is missing is understanding" is our opinion. All numbers over .65 come from three sets used many times; only .417 against .616 (EX27) is from clean news.

**Clean test on news of all subjects (EX30, 2026-12-25 03:27):** 1,323 articles, once. Best system .704, recipe .567, live app .515; without one cricket match .674, .639, .623. The leads are **not shown**. Say: "On one state's news my recipe clearly beat the app. On all kinds of news I could not prove it."

**What a small language model would add (look104, comparison only):** .700 to .738 on five used sets (+.012 to +.066). Say: "One small ready-made model would have added three to four points on used data. I left it out on purpose: every step of my system can be explained." (Fair gain with the frozen cut: +.031, +.007 to +.061.)

**How good can it get? (2026-12-25 08:08)** Two blind AI readers of the same 1,324 articles agree at .927. Both are AI, not people. Our best system has .70 on that set.
