# Every part, and what it reached

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Figures come from different data and measures; **do not compare across tables**. "Not shown" = the range includes zero.

## 1. Making the likenesses (news, three labelled sets, F1 at events)
| Part | F1 | Remark |
|---|---|---|
| Pieces of words, 3 to 5 letters, rare ones count more | .642 | the normal recipe |
| **Words matched one by one, by meaning, with learned pairs** | **.643** | the owner's idea; level with the recipe |
| **Profile**: 22 directions kept apart, brought together by a rule | .647 | highest so far, not shown; names and numbers within hours weigh most |
| The same without learned pairs | .621 | |
| Only equal words | .613 | |
| Averaged word vectors | .243 | never do this |
| Concepts of Bay's tagger | .585 | with rarity of the whole combination .591 |
| Surprise clue from HBCL | .638 | level |
| Whole article text beside the letters | .665 | better on all three sets, not shown; clearly better on American news |
| **Letters + text + first sentences** (look100; recipe there .625) | **.689** | passed |
| **One small rule on 13 columns; with the entropy ladder** (look100) | .699; **.720** | highest so far, described |

## 2. Forming groups
| Part | From | Good at | Bad at |
|---|---|---|---|
| **Recipe**: average link, one cut | EX27 | events | one flat level; the cut is chosen |
| **Climb**: hold and pull | C56 | made-up news: 12 events, 4 stories, rests at both | **real news: .299 at events; falls from 473 groups to 19 in three steps, no rest** (look93) |
| **Pull and push** | C56 | events on real news: **.632**, level with the recipe (look93) | adds nothing to the tree; slower |
| **Entropy ladder** (the owner's idea; map equation) | C40 | stops by itself; points: .648 against HDBSCAN .533 without training | news: stops at 26 to 40 large groups, .435 at events at best |
| **Entropy ladder as a clue** (how early are two articles together) | look100 | **events: lowers the error on all three sets, none of 40 shuffled copies as good** | mostly a curve in the likeness; about half of its gain is its own |
| **Magnets**: heat, who stays together (Potts model) | C39, look72 | points: sees rings and curves that heat cannot | nothing new on tables; made-up news: stories yes, events .40 |
| Torque, trees, k-means, mixtures | C34, C27 | points and tables | news |

## 3. Is this grouping a real level?
| Part | From | What we know |
|---|---|---|
| **Closure**: do all members leave in the same way? | survey 11, C39 look73, look74 | wins when a group is compared with its own halves (.81); fails as a judge among 200 answers. So: ask it **locally**, at a split |
| **Stay**: does a walker stay in the group? | C39 look73 | catches needless splits |
| **Lasting**: how long do the groups stay while zooming | survey 4 | **whole grouping, no time:** found the ten stories of HLGD without labels, .840 (look91, a clue). **Single groups, with time:** chance groups last as long as true events (look94), no use |
| **Recursion** (`code/recursive/recursive.py`): groups matched part by part, corrected by shuffled news, height by the gap | the owner; survey | look97: not passed on our news (.563 against .525); correction helps (+.055, described); stops by itself |
| **Zooming in** (`code/recursive/zoom.py`): split a room by the bits it saves, tested against copies | the owner; card C59 | look98: helps, +.227 over unsplit rooms (passed); test too strict for rooms under 6; new weights not needed |
| **Height**: how alike are the members when the group forms, against shuffled news | look94, exploratory | separates true events (.36 to .41) from chance (.11); to be tested properly |
| **The guide**: learned quality of every group in a tree | C41 look76 | alone .678, judge .754, best of both +.040 (points) |
| **Suggest, not force** | C43, EX24 | the ladder as a small push for the judge: +.007 on made-up data, -.014 on life-like tables |
| **Suggestion system for news**, twelve hints after the judge | C63, look101 | events -.001, not passed; pair error 1,159 to 1,110, no shuffled copy as good |
| **Judge of groups** (`code/groups/judge.py`): join while a learned rule says one event | C65, look102 | made-up news .97; real news .613, tears large events apart. Does not depend on strangers in the window |

## 4. Time and memory
| Part | From | What we know |
|---|---|---|
| Fading e^(-hours/48) | EX27 | good for our news, where reports come within a day |
| **Slow forgetting (1 + days)^(-1/2)** | Bay's lab, C53 | level on our news; on American news .596 against .499 at the same cut (described) |
| Time as rotation | C55 | the same as fading, on average |
| Three memory blocks | C53, look89 | no gain for grouping; kept for remembering stories |

## 5. Not built
Entropy test of a level on K; adjusting the space; checking a level on another branch of K; labels for stories.
