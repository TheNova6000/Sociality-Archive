# Are we moving in the right direction? Review of 2026-12-25 10:39

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

The owner: *"r we moving in right direction i want to understand what we r doing and if it can actually work well"*. Two fresh reviewers (AI, none of the building), one on the evidence, one on the plan; main numbers checked by the session.

## Verdict
**The direction "meaning matters" is right as an addition, wrong as a replacement. Building new mixtures on the five used sets should stop. What is missing is proof, not another idea.**

## Evidence
| Belief | Verdict |
|---|---|
| .723 on used sets | reproduced; range .66 to .77; about .01 to .03 of it may be luck (over 100 rows scored); expect .67 to .72 on fresh news [estimate] |
| better than the live app on all news | **not shown** (EX30). The one test with labels by people (EX28): .499 against .495 |
| "a better answer (.862) is inside" | counted right, says little: weak voices reach .85 the same way |
| five sets | not independent: learn1 and clean3 are one day, back to back, and hold 76% of the true pairs |
| labels | two AIs agree at .927; **no person has checked them**. Of 80 errors read about 24 are arguable (one AI reader, not blind) |
| F1 over pairs | valid, but 10 of 532 events hold 36% of the true pairs. Show beside it: clean cards. clean3: live app 78%, ours 51% |
| attention | no help for events; with plurals and *fire* repaired still none (.657 alone, .712 beside EQUAL); EX32 not passed |

## Plan "concepts judge, facts suggest"
| Part | Verdict |
|---|---|
| concepts as the only judge | wrong with tables (.657 against .723), weak with a small model (.665 against .700); together .738. Same in papers (B-cubed 91.7 counted, 82.7 network, 94.8 both) |
| facts as hints | form sound, gain small: best sign +.003; "no" hints right 38 of 50 |
| 2,000 word groups | weak: Hyderabad and Chennai .79, Monday and Tuesday .99 |
| most to win | finding every missed pair: .818; stopping every wrong pair: .886. Concepts work on the smaller half |
| Newsfeed14 | big stories of weeks; success there would not carry over to events of a day |

## Chance of .80 on fresh news of our kind [reviewer's guesses]
tables only 2%; trained model as judge 5%; trained model beside counted words 10%; the same plus a model taught "same event?" 15 to 20%.

## Keep, stop, next
- **Keep:** equal mean with menus out; controls and fixed bars; F1 always with clean cards, whole events and F1 without the largest event.
- **Stop:** tuning on the five sets; differences under .03 as findings; attention for events; EX31's real run; 2,000 concepts.
- **Next:** 1. the owner checks about 40 pairs, blind. 2. After the exams one clean test on many days, about 800 articles, labelled first: ours against the live app, F1 and clean cards. 3. A trained model beside the counted words only if the owner lifts the rule, as version 2.

## Arguable pairs (positions from 0 in `results/base2/<set>-urls.json`)
Wrong joins: fresh 50-63; learn1 1079-1461, 947-1985, 121-1641, 942-1056, 1147-1734, 611-1812, 1515-1981, 225-1243, 942-1063; clean3 268-583, 62-194.
Missed: old 266-428, 58-154; mid 225-327, 269-312, 84-226, 230-300; fresh 280-546, 87-225; learn1 468-1895, 519-906; clean3 313-744, 365-744.
For a fair check mix them with ordinary pairs and hide label and answer.

## The owner's blind check, prepared 2026-12-25 10:47
`results/owner-check/check-40-pairs.html` (made by `code/news_local/owner_check.py`): 20 arguable errors, 10 of each kind, and 20 ordinary pairs drawn at random; 20 are labelled one event, 20 two. Four answers: same event; same story, different event; different; not sure. Labels and system answers lie only in `key-do-not-open.json`.
**Fixed before any answer:** read are (1) agreement of the owner with the labels on the 20 ordinary pairs, (2) on the 20 arguable pairs, how often the owner sides with the label and how often with the system. Not sure is counted apart; "same story, different event" counts as two events. Labels are not changed by it; the rule of an event is then written anew with the owner. Forty pairs show large differences only.

### The owner's answers (2026-12-25 11:04; `results/owner-check/my-40-answers.json`; the first labels by a person)
26 same event, 6 same story but another event, 6 different, 2 not sure.
| Pairs | sides with the label | sides with the system |
|---|---|---|
| 20 ordinary (2 not sure) | 13 of 18 (range 0.47 to 0.9) | 13 of 18 |
| 20 arguable errors | **5 of 20** | **15 of 20** (range 0.51 to 0.91) |

- **All 10 arguable "wrong joins" are one event for the owner:** two reviews of one film, a law and its explanation, a remark and the answers to it.
- Of 10 arguable misses the owner takes 5 as two events (truce and its breaches; siege, survey and claim about one farmhouse).
- The owner's event is wider than the labels for reactions and reports on one subject of one day, narrower for later steps.
- **Limits:** 40 pairs, one person, half of them picked because they looked arguable; the ordinary "different" pairs were picked among pairs that look alike. This is no new score. No label and no system is changed by it.
**What follows:** two AI readers agreed at .927 because they followed one written rule, not because the rule is the owner's. The rule of an event is written anew with the owner before the next set is labelled.
