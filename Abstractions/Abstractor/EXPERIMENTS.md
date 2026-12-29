# Experiments

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

## Done, on which this folder rests
| Test | Question | Answer |
|---|---|---|
| EX27 | does the simple recipe beat the live app on fresh news? | yes, .616 against .417 |
| EX28 | does it work unchanged on other news? | no, .499 against .495 |
| look86 | what made the gain? | reading all articles at once |
| look88 | parts of Bay's lab as a news memory | .649, not shown; slow forgetting is a lead |
| look89 | three memory blocks | no gain |
| look90 | can sure groups teach which words mean the same? | yes, true pairs; small effect, not shown |
| look91 | navigation with pull only; levels in public headlines with ten marked stories | navigation fails (.249 events, .515 stories). **The normal tree without time finds the ten stories by its longest steady stretch, no labels: .840 (.75 to .93)**, a clue ([C55](docs/cards/C55-navigating-the-space.md)) |
| look97 | **the recursion:** the same rule again on events, 563 of our articles with story labels | **not passed:** stories .563, normal tree .525, events only .355, intervals over 0; carried by one large story; joins kinds of news (all court rulings). Events in two rounds .601, one round .638. On public headlines it climbs to .825 and stops by itself ([C58](docs/cards/C58-the-recursion.md)) |
| look98 | **zooming in, twelve questions** | **zooming passed:** +.227 (+.073 to +.381) over unsplit rooms; court rulings fell into their real stories. New weights not shown (+.020). Bits beat joins (+.258). Narrow rooms zoomed .593, normal tree .525, not shown ([C59](docs/cards/C59-zoom-in.md)) |
| **look100** | **text and first sentences; every old tool alone** | **passed: .689 against .625**, +.064 (+.013 to +.115); not shown against the .642 the recipe had before the archive grew. Small rule .699, **with the entropy ladder .720** (best of 13 arms, step over the small rule not shown, and **the ladder clue changes with the number of articles in the window**: .676 in one window of 1,497). Kept by pair error, not by F1: ladder, rare combination. Not: magnets, phrases, vector phrases, learned pairs, closure ([C61](docs/cards/C61-everything-together.md)) |
| look101 | the suggestion system after HBCL, twelve tools as hints | **not passed:** .698 against .699; pair error falls, groups do not improve; small rule stays, with the ladder as a candidate only ([C63](docs/cards/C63-suggestions.md)) |
| look102 | a learned judge of groups, a body map, 1,425 new true pairs; four sets, each left out once | **failed:** groups .613, pairs .676, plain mean of letters, text and first sentences .690; recipe .678 on news of all subjects ([C65](../docs/component-research/C65-judge-groups.md)) |
| look103 | adjust the space on three branches, check on the fourth (steps 4 and 5 of the vision) | **adjusting does not hold** (.679); equal weights of letters, words, first sentences, text **.708**, recipe .668; goes to EX30 ([C66](../docs/component-research/C66-adjust-the-space.md)) |
| **EX30** | **clean test, 1,323 articles of all subjects, once** | **not passed:** equal weights .704, recipe .567, live app .515; without one cricket match .674, .639, .623. The live app is the most precise (.82) |
| look104 | a small sentence model as one more likeness (comparison, not version 1) | .700 to **.738**, +.038 (+.012 to +.066), used data; alone .665 ([C67](../docs/component-research/C67-language-knowledge.md)) |
| look105 | count: do signs of a story step (arrest, stage, place, number, opinion) stand in wrong joins? | yes, but rarely; at most +.003 each; not built ([C68](../docs/component-research/C68-event-or-story-step.md)) |
| look106 | are levels found or invented? made-up news with a known inside | **without the shuffled check: invented in every empty room;** with it 9 to 12%; single events never split; of two levels 1.3 found ([C70](../docs/component-research/C70-found-or-invented.md)) |
| look107 | weights for each voice learned from right and wrong answers; without letters (the owner) | **no gain**: learned .715, evidence .693, overruling .722, equal mean with menus out **.723**; without letters .714 (chance), without letters and words .691 |
| look108 | attention: words find their meaning through their neighbours, no language model (the owner) | **meaning yes** (.847 against .500), **events no** (.716 against .723; the control had .729) |
| look109, look110 | one-way suggestions; attention on real words and many subjects (the owner) | suggestions **.706 against .723, not passed**; attention tells senses apart (.690) and helps subjects a little (**.434 against .418**), all neighbours alike .446 |
| EX32 | attention where 32 subjects mix, 209,527 public headlines (the owner) | **not passed:** .420 against .426 without attention, .451 with rare words only |
| EX33 | our frozen system on news sorted by people (Tokyo Olympics), once | **passed: .448 against .372** for the live way; all languages .204, published .340 and .156 |
| EX34 | the last test: large stories of the Miranda stream, second half, once | as it is no gain (.512, live .534); both adjusted .505 against .480, narrowly passed |
| EX35 | one machine, only the translator changes: news, code, pictures, movement, animals (the owner) | **carries over 5 of 5, says none 5 of 5**; flat grouping as good as standard only 1 of 5 |
| EX36, EX37 | how hard can it get; repair of the luck for counted data | **medium**; invented levels 59 of 60 to 1 of 60, known groups kept in 5 of 5 |
| EX38 | less strict luck test | better on made-up numbers, cuts real data into pieces: not taken over |
| look111 | bundles inside an event by zooming in ([C82](../docs/component-research/C82-bundles-by-zooming.md)) | good to the eye, nothing invented; excerpt mark not passed |
| look112 | known, changed or new by sentence ([C83](../docs/component-research/C83-known-or-new.md)) | **void:** answers came from ChatGPT; a person must judge |
| look113 | known or new, three other events | **not passed** (66%, guessing 74%); careful but misses other wordings |
| look114, look115 | ignore what is known, attention, bundles with names ([C84](../docs/component-research/C84-ignore-what-is-known.md)) | **test passed** (72.0, 71.2%; mark 70; AI readers); attention not shown |
| look116, look117 | bundles when the whole story is known ([C85](../docs/component-research/C85-bundles-of-the-finished-story.md)) | .38 to .50 on used events |
| look118 | message and extras ([C86](../docs/component-research/C86-message-and-extras.md)) | worse on judged stories; not adopted |
| look119 | ladder and boxes together ([C87](../docs/component-research/C87-ladder-and-boxes.md)) | no gain; ceiling .57 |
| look120 | many cases, kinds of happening ([C88](../docs/component-research/C88-many-cases.md)) | **not passed**; better than before |
| EX39, EX39b | recursive ladder ([C90](../docs/component-research/C90-recursive-ladder.md)) | noisy numbers better, texts worse; not the standard |
| look92 | matching word by word; entropy ladder on likenesses | .643; ladder stops above events |
| look93 | gradient descent with hold, pull, push | pull and push .632, level; hold and pull .299, and no resting place on real news |
| **look94** | **does real news have levels?** ([plan and result](docs/PLAN-LEVELS-1.md)) | **not passed**: life of a group was the wrong measure; groups form far higher than by chance, but do not rest; no gaps between levels shown |
| look95 | likeness as a profile over many directions ([C57](docs/cards/C57-likeness-as-a-profile.md)) | .647, highest so far, not shown; pressed into one number too early |

## Next, in order. One at a time; plan, prediction and bar in writing first
| # | Experiment | Why | Needs |
|---|---|---|---|
| 1 | **Second plan needed: likeness without time for stories, with time for events; steady stretches against shuffled news; events kept whole when stories are tested ([why](docs/PLAN-LEVELS-1.md)).** Do the climbs rest anywhere on real news? Lasting stretches of climb, ladder and magnets against the same news with shuffled likenesses | the first test of the abstraction ladder itself | nothing new |
| 1b | **Entropy ladder on layers** (look96): names, numbers, actions, things kept apart while grouping | the owner's idea in full; C57 | the owner's yes; best together with 1 |
| 1c | **The recursion, second try: tell story from kind** (names of the matter count, words of a kind do not), [C58](docs/cards/C58-the-recursion.md) | look97 | plan, new labelled news, the owner's yes |
| **1a** | **Clean test of the small rule with ladder and combination**, rarities frozen ([C61](docs/cards/C61-everything-together.md)) | look100 | about 1,200 new labelled articles with saved text; the owner's yes |
| 1d | **Clean test EX29** ([C60](docs/cards/C60-clean-test-stories.md)): system frozen; 166 articles labelled of about 1,900 needed | look98 | more days of news, labelled before any run |
| 2 | **Labels for stories** on one set (an event belongs to a story) | without them no level above events can be measured | a written rule; the owner's look at doubtful cases |
| 3 | **Do the tools agree on a level?** climb, ladder and magnets are built on different ideas; a level that two of them show is more believable | cross-check | 1, 2 |
| 4 | **Closure at every joining** of the climb: does it say where to stop? | closure is good at local questions | 1 |
| 5 | **Adjust the space:** learn the importance of words by descent on one part, check on another | the learning step of the idea | 2 |
| 6 | Whole article text, slow forgetting | the two steady leads | regular page reading, needs the owner's yes |
| 7 | Another kind of data: frogs, tables | the idea is not about news | |
| 8 | Groups as support for facts in Bay's lab | the owner's first direction | 2 |

**From [WHY-IT-WORKS](docs/WHY-IT-WORKS.md):** 118 of 645 true pairs are seen by neither matching nor letters. **Read on 2026-12-24: [MISSED-PAIRS](docs/MISSED-PAIRS.md).** 68 are parts of one happening, not the same words; 67 hang together through other articles. So: compare groups, not only articles.

## More that can be done with the same table K (list of 2026-12-24, from memory; to be researched before any plan)
| Group | Idea | What it could repair | Known warning |
|---|---|---|---|
| **Change the table** | Hub correction: lower articles that are alike to everybody | wrong joins | |
| | Shared neighbours: two articles are nearer if their nearest lists overlap | the 118 unseen pairs | one step to neighbours harmed (look85, -.072) |
| | Either way of looking is enough: highest of matching and letters, not the mean | each sees about 48 pairs alone | the mean gave .641 |
| | Leftover: a rare name that only one article has counts against | same story, other event | demanding a shared name harmed (.610) |
| | Match small facts (who did what), not single words | same story, other event | facts as clues: +.013, not shown |
| **See the levels** | Waves on the graph (its eigenvectors, wavelets): slow waves = topics, fast = events | levels | averaged spaces failed at events |
| | Curvature: links between groups bend the other way; cut them step by step | levels, wrong joins | |
| | Birth and death of groups while zooming (persistence) | which level is real | compare with shuffled data |
| | Closure at every joining | where to stop | fails as a judge of whole answers |
| **Learn** | Weights of words by descent on one set, checked on another | everything | a trained rule gave .653, not shown |
