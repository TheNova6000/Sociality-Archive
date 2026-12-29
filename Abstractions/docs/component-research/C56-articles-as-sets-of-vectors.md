# C56. An article is a set of word vectors: match word with word

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 22:50. The owner, 2026-12-24: "take vectors of words and a document having all vectors can be somehow be compared to others on similarity". Research only, no run.

## The idea in formal terms
| The owner's words | Formal |
|---|---|
| "vectors of words" | each word *i* is a direction x_i of length 1 in the space |
| "a document having all vectors" | A = the set of (x_i, a_i); a_i = importance (rare words more), all a_i add up to 1. **No average** |
| "position in time" (12-14) | each article has its time t; the score fades with the gap (or: the vectors turn with time, C55) |
| "compared to others on similarity" | likeness of two words c_ij = x_i . x_j; then a **matching** P: how much of word i goes to word j |
| "gradient descent" (12-21) | the best matching is found by going downhill |
| "from lower to higher" (12-21) | words make articles, articles make events, events make stories: the same matching at every level |

**The score.** Choose P with P_ij at least 0, no word giving more than its importance (row sums at most a_i, column sums at most b_j), to make

    S(A, B) = sum over i, j of P_ij (c_ij - limit)        as large as possible

Words less alike than the limit are left without a partner. What is left over, 1 - sum of P, is **information only one article has**. In the literature: partial optimal transport.

## Everything we used is a corner of this
| Matching rule | Gives | Our result |
|---|---|---|
| every word with **every** word: sum of a_i b_j c_ij | the product of the two **averages** (before scaling) | topic, not event: look83 .516 mixed in, look91 .360 |
| only **the same** word, limit just under 1 | shared words | WORDS .630, letters (pieces of words) .642 |
| **best partner**, above a limit | the owner's idea | **never tested** |

So averaging is not a small shortcut: it is the matching rule that lets "Hyderabad" pair with "court".

## What is known
| Finding | Source, how read |
|---|---|
| Word Mover's Distance: how far the words of A must travel to become B | Kusner et al. 2015, as described in the papers below |
| **Warning:** with fair scaling, plain word counting is as good or nearly (WMD ahead by two to eight percent). In 300 directions a word is either the same or almost equally far from all others: "Obama" to "President" 1.17, to "band" 1.34. The same with GloVe | 2105.14403 [passages] |
| Length of a vector = importance, direction = meaning; keep the two apart. Then matching beats averages on several sets of sentence pairs | 2004.15003, Word Rotator's Distance [abstract] |
| Words **without** a partner matter: up to 64% of the words in one kind of sentence pairs; partial matching is best where they are many | 2306.04116 [passages] |
| ColBERT: each word takes its best partner; strong in search. But 69% of its score comes from the same word in both texts, and rare words count most | 2004.12832 [abstract], 2403.13291 [passages] |
| **Attention can do this matching by gradient descent:** proven that softmax attention layers can carry out gradient descent on the matching problem (with a specially built input); in translation models attention comes closer to the matching, layer by layer | 2410.19931 [passages] |
| Matching at two levels: documents as sets of topics, topics as sets of words | 1906.10827 [abstract] |
| No paper found that uses this matching to group news into events; the search was short | |

## What it means for us
1. The idea is sound and has a name. It joins three things the owner said on different days: word vectors, attention, gradient descent.
2. **The vectors decide.** If "HC" is not near "High Court", matching cannot see it. GloVe is weak on Indian names; the 370 learned pairs (C54) can be put in as c_ij near 1.
3. Names must match strictly: Hyderabad and Warangal are near in the space, and are different events. So a higher limit for names and numbers.
4. The left-over is new: nothing we have built measures what only one article says.

## Draft of the test (waits for the owner)
Headline and excerpt; GloVe directions, importance from our archive; names and numbers only with themselves or a learned pair; 48 hours; the recipe's tree around it.
*Methods:* MATCH (one limit for words), MATCH+PAIRS (with the learned pairs), MIX (mean with letters); control EXACT (limit 1) and AVERAGE.
*Expected:* MATCH minus LETTERS -.06 to +.03; MIX -.02 to +.04; MATCH above AVERAGE by .10 or more. *Bar:* as always, 98.75% interval above 0 against LETTERS, better on two of three sets.
*Then, only if it helps:* one level up, events as sets of articles; and adjusting the space (OWNERS-VISION, step 4).

## On what is the gradient descent done? (2026-12-24 22:54)
The owner: *"i say its done in similarity space ... similarity is check each document and lets arriagine it all in a space and gradient decent on this will over time make us find abstractions"*.
**Session's reading:** likeness makes the landscape; what moves are the **places of the articles**. With places u_i, start x_i and likeness w_ij (from the matching above):

    E(u) = sum |u_i - x_i|^2 / 2   +   pull * sum over pairs w_ij |u_i - u_j|

Go downhill on E and raise the pull slowly: near articles meet first (events), then groups of groups (stories), then topics. That is the owner's "from lower to higher".
| Known form | What it adds | Source |
|---|---|---|
| Convex clustering (cluster path) | one best answer for every pull, no getting stuck; a path from "all alone" to "all one" | 1810.02677, 1409.2065 [abstracts]; for a table of likenesses: 1911.03417 [abstract] |
| t-SNE and UMAP | pull **and push**, places found by gradient descent; strong push shows separate groups, strong pull joins them | 2007.08902, 2105.07536 [abstracts] |
**What look91 lacked:** a push, and a hold on the starting place. There every article pulled every other (suspected cause of the collapse).
**Limits:** moving points adds no information: it can only show what the likenesses already hold, so the likeness comes first (matching). A tree from descent was about as good as Ward's (survey 4). Convex clustering has known failures on groups lying close together (`method-map.md`). New information enters only when the **space itself** is adjusted: a second gradient descent, on the importance of words or directions, checked on other branches (OWNERS-VISION, steps 4 and 5).
**Order of work:** 1 matching; 2 places by descent with pull, push and hold; 3 adjust the space.

## look92 (plan fixed 2026-12-24 23:01, before any score; the owner: "yes start with word by word matching and test it"; and: "here is where the entropy or abstraction ladder comes ... after building similarity space can we use our already existing system to work on it")
*Matching:* `match_prepare.py`: words of Bay's tagger, importance = rarity; best partner both ways (the relaxed form of the matching, no limit on how often a word is used); limit .55, chosen by looking at word pairs without labels (arrested/detained .89, dead/killed .83, halt/stop .73, police/cops .56, demolition/razing .52; 99% of random pairs under .46). HC/court is -.04 in GloVe, so the learned pairs are needed: 705 now, 520 between single words (the archive on the laptop has grown to 20,169 articles). Names and numbers only with themselves or a learned pair.
*The existing system:* the **entropy ladder** (C40) needs only links, so it can run on likenesses as they are: ten nearest, 48 hours. Its time is the zoom; at time 1 it stops by itself, with **nothing chosen**. The judge is not used: it was made for points and at most about 55 groups (C50).
*Methods:* EXACT, MATCH, MATCHP, AVERAGE, MIX, LADDER-L, LADDER-M, FREE-L, FREE-M against LETTERS; `recount_bench.py`, 99.4% intervals; pass = above 0 and better on two of three sets.
*Predictions:* **X1** MATCH minus LETTERS -.06 to +.03. **X2** MATCHP minus MATCH 0 to +.03. **X3** AVERAGE at least .10 below MATCH. **X4** MIX minus LETTERS -.02 to +.04. **X5** LADDER-L minus LETTERS -.10 to +.02; FREE-L much lower, because time 1 makes groups too large.
*Pre-mortem:* best partners reward long texts; common words with near meanings ("minister", "president") lift strangers; short excerpts; three sets used often.

**Result (2026-12-24 23:03, valid; `results/look92/`): matching word by word is far better than averaging and level with the recipe; the ladder does not stop at events.**
| Three sets | Precision | Recall | F1 | against LETTERS (99.4%) | 555 / 379 / fresh |
|---|---|---|---|---|---|
| **MATCHP** (matching, learned pairs) | .641 | .645 | **.643** | +.001 (-.065 to +.068) | .646 / .664 / .628 |
| LETTERS | .661 | .625 | .642 | | .683 / .627 / .616 |
| MIX | .629 | .654 | .641 | -.001 (-.046 to +.046) | .653 / .648 / .627 |
| MATCH | .587 | .660 | .621 | -.021 (-.105 to +.054) | .640 / .647 / .584 |
| EXACT | .577 | .654 | .613 | -.029 (-.112 to +.048) | .625 / .640 / .582 |
| LADDER-M; LADDER-L | .325; .292 | .657; .620 | .435; .397 | -.207; -.246, both shown | |
| AVERAGE | .250 | .237 | .243 | -.399 (-.502 to -.291) | .289 / .225 / .195 |
| FREE-L; FREE-M | .04 | .90; .95 | .074; .073 | | |

MATCH minus AVERAGE **+.378 (+.265 to +.486)**; MATCHP minus MATCH +.022 (-.037 to +.102), better on all three sets, not shown.
*Predictions:* X1, X2, X3, X4 held. X5 failed: LADDER-L is lower than expected (-.246).
*Review.*
- **The owner was right about averaging.** Same vectors, same words: matched .621, averaged .243. All our earlier verdicts on word vectors (look83, look91) were verdicts on averaging.
- The parts add up in the expected order: equal words .613, meaning .621, learned pairs .643. The abstractor's pairs bring more than GloVe does. None of these steps is shown alone.
- MATCHP uses whole words and meaning, LETTERS uses pieces of words; both end at .64, and their mean too. So they see mostly the same pairs.
- **Entropy ladder:** at time 1, with nothing chosen, it finds 35, 26 and 40 groups where there are 427, 290 and 420 events, and keeps 90 to 95% of the true pairs together: it lands on a **higher level** (perhaps stories or topics; not measured, no such labels on our sets). Lower down its groups halve from rung to rung, without a resting place at the events, and it leaves nobody alone, though most events have one article.
*What it means:* the space is now a fair one. The ladder is a candidate for the upper levels, not for events. Next in the owner's order: arrange by descent with pull, push and hold; then adjust the space.

## look93: gradient descent on this space (plan fixed 2026-12-24 23:09, before any score; the owner: "yes build the gradient descent on this new space")
`code/match/descent.py`. Every article starts at a place made from the likenesses (time included) and moves downhill.
| | What acts | Zoom |
|---|---|---|
| **PATH** | a hold on the starting place; a pull along links to the 12 most alike | the pull, raised slowly: a climb from all alone to all together |
| **PUSH** | pull if two articles are more alike than a limit, push if less | the limit |

On made-up news PATH climbs 60 articles, 12 events, 4 stories, and rests at both; PUSH finds both at two limits. (Its first version was unstable: the step ignored the push. Repaired before any real data.)
*What we learned and what it changes:* look91 had pull only, among all articles: here links are few, there is a hold or a push, and the space is matched, not averaged. PUSH is the smooth form of POTTS from look84 (.616).
*Spaces:* L = letters, M = matched words with learned pairs. *Methods:* PATH-L, PATH-M, PUSH-L, PUSH-M, MATCHP, against LETTERS; `recount_bench.py`, 99% intervals; pass = above 0 and better on two of three sets.
*Predictions:* **X1** PATH minus LETTERS -.10 to +.02. **X2** PUSH minus LETTERS -.05 to +.03. **X3** both far better than look91 (.249). **X4** no clear resting place at the number of events: real news has no gaps.
*Pre-mortem:* few links cut events of more than 12 articles; one chain of links joins two events; moving adds no information, so a gain over the tree would be a surprise. The point of the climb is the levels, and for those our three sets have no labels.

**Why it works (2026-12-24 23:25):** [WHY-IT-WORKS](../../Abstractor/docs/WHY-IT-WORKS.md). Averaging compares every word with every word, so shared words shrink with the square of the length; matching keeps them. Equal words alone do as well as meanings at finding true pairs (75%).

**Result of look93 (2026-12-24 23:36, valid; `results/look93/`): pull and push comes near the recipe; hold and pull fails at events, and the climb does not rest.**
| Three sets | Precision | Recall | F1 | against LETTERS (99%) | 555 / 379 / fresh |
|---|---|---|---|---|---|
| MATCHP (tree) | .641 | .645 | .643 | +.001 (-.060 to +.064) | .646 / .664 / .628 |
| LETTERS (recipe) | .661 | .625 | .642 | | .683 / .627 / .616 |
| **PUSH-M** (pull and push, matched words) | .666 | .602 | **.632** | -.010 (-.077 to +.052) | .671 / .650 / .589 |
| PUSH-L | .628 | .602 | .614 | -.028 (-.063 to +.001) | .668 / .593 / .578 |
| PATH-M (hold and pull) | .294 | .305 | .299 | -.343 (-.475 to -.198) | .287 / .216 / .368 |
| PATH-L | .308 | .270 | .288 | -.355 (-.493 to -.229) | .358 / .150 / .315 |

*Predictions:* X1 failed (PATH far lower than -.10). X2 held. X3 half: PUSH far above look91's .249, PATH hardly. **X4 held: no resting place at the events.**
*The climb (fresh, matched words):* 563 articles, 538, 514, 473, 321, 85, 19, 6, 5, 3, 2, 1. It stands still while all are alone, then falls from 473 groups to 19 within three steps. 420 events are passed without a stop.
*Review.*
- **Descent works when there is a push.** PUSH with matched words is level with the tree; it adds nothing to it, as expected: moving cannot add information.
- **One pull for everybody is the wrong knob.** Dense stories fuse whole before small events of two articles have met. On made-up news all events were equally tight; real ones are not.
- So a level is not one zoom at which everything rests. **Each group has its own birth and death.** That is how `Abstractor/docs/PLAN-LEVELS-1.md` (look94) is built.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| look92 | word-by-word matching; entropy ladder on likenesses | matching with learned pairs .643, letters .642, averaging .243; ladder .435 at events, 26 to 40 large groups by itself | never average; the ladder belongs to the levels above events |
| look93 | gradient descent: hold and pull; pull and push | .299; .632, recipe .642; the climb falls from 473 groups to 19 in three steps | push is needed; levels must be sought group by group, not at one zoom |
