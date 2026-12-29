# Why does it work?

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Written 2026-12-24. Two sources: our own saved likenesses (`code/why/why_matching.py`, read-out `results/why_matching.txt`; 645 true pairs, about 383,000 pairs of strangers, three labelled sets, AI labels) and papers, read as abstracts unless said. Looked at after the scores were known: this explains, it proves nothing new.

## 1. The short answer
**An event is recognised by a few exact things two articles share. Matching keeps those few things visible. Averaging drowns them in all the other words.**

## 2. The arithmetic
Two articles of *n* words share *k* of them.
| Way | What it adds up | What the shared words are worth |
|---|---|---|
| Averaging | every word with **every** word: n x n pairs | about k out of n x n: they shrink with the **square** of the length |
| Matching | every word with its **best** partner: n pairs | about k out of n |

On top of that, real word vectors all lean a little the same way (random pairs of GloVe words: likeness .09 on average, not 0). Averaging adds that leaning up n x n times, so **all articles look alike**. Matching ignores everything under its limit.

Made-up articles, 4 shared words, words as random directions with a common part:
| Words in an article | Averaging: same event, stranger | Matching: same event, stranger |
|---|---|---|
| 5 | .86, .31 | .80, .00 |
| 10 | .68, .47 | .40, .00 |
| 20 | .71, .64 | .20, .00 |
| 40 | .80, .78 | .10, .00 |
| 80 | **.88, .88** | .05, .00 |

At 80 words averaging cannot tell the same event from a stranger. Matching still can: its score is small, but strangers have none.

## 3. The same on our news
| Way | An article's nearest neighbour is from its own event | True pairs found, if as many strangers are let in as there are true pairs |
|---|---|---|
| Averaging | 50% | 30% |
| Equal words only | 82% | 75% |
| Matching by meaning, learned pairs | 83% | 75% |
| Letters (the recipe) | 83% | 74% |

Of 645 true pairs matching sees 293 that averaging misses; averaging sees 7 that matching misses.

## 4. What surprised us: the meaning adds little
Equal words alone reach 75%, as much as matching by meaning (19 pairs won, 22 lost). So on our news:
- **The gain comes from matching instead of averaging, not from knowing meanings.**
- Different papers mostly use the same key words for one event: names, places, numbers.
- In grouping, meaning and learned pairs did go up in small steps (.613, .621, .643), none of them shown.
- The re-test of Word Mover's Distance found the same (2105.14403): in many directions a word is either the same or almost equally far from all others.

**118 true pairs (18%) are seen by neither matching nor letters.** They share too few words. That is where better vectors or whole articles would have to help. Matching and letters each see about 48 pairs that the other misses, so they are not quite the same.

## 5. What research says
| Finding | For or against | Source |
|---|---|---|
| Averaging many different things into one vector **must** dilute and crowd the space: proven | for | 2603.21437 |
| Matching sets of vectors keeps nearest neighbours stable; averaging may destroy that: proven | for | 2512.12458 |
| One vector of fixed size is too small to keep long texts apart precisely | for | 2005.00181 |
| One vector cannot give back every combination of documents | for | 2508.21038 |
| ... but others hold that size is not the real reason | against | 2603.29519, 2601.20844 |
| **Modern trained text models survive averaging**, because they first pull the words of a text together | against | 2604.27398 |
| People also compare by lining up parts and noticing what does not fit (structure mapping) | for, as a picture | Markman and Gentner 2000 |

The sixth line matters: attention first lets the words of a text talk to each other, and only then averages. We averaged raw words. So "never average" holds **for raw word vectors**, not for every model.

## 6. Why the rest of the system may work, and what is only hoped
| Part | Why it should work | Proven here? |
|---|---|---|
| All articles at once | a wrong early join cannot pull in others; it can be avoided when everything is seen | yes, on three sets: one by one is .114 worse (look86) |
| Rare words count more | rare words are shared by few articles, so sharing them says much | by use, not tested alone |
| Time fades the likeness | most reports of an event come within a day | helps on all three sets, not shown (look86) |
| Climb by descent | near things meet first, so events come before stories | on made-up news; **not on real news** (look93): one pull for all fuses tight stories before loose events meet |
| Levels as resting places | if gaps exist between events and stories, the groups stay the same for a while in between | **only on made-up news.** On real news not shown, twice (look93, look94): groups are real, gaps are not seen |
| Entropy ladder | joining stops when the description no longer gets shorter | it stops above events; which level that is, is unknown |
| Adjusting the space | weights can learn which words tell events apart | not built |

## 7. When it should fail
1. Two events that share all their key words: the same leader, city and day.
2. One event told with no common words and unknown abbreviations.
3. News on one single topic, where rare words are no longer rare (EX28).
4. Reports days apart with fast fading (EX28).
5. Very short items: a headline alone gives few words to match.

## 8. In one sentence for the viva
> "Averaging asks: are these articles about similar things? Matching asks: do they contain the same things? An event needs the second question."
