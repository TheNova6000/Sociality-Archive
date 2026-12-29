# Hypotheses

> **Guide.** *What:* Every claim and whether it held. *Use it when* you have an idea: was it tried?. *Watch out:* change a state only with a test behind it.

Every claim this project holds, with its status. A status changes only when a result file says so.
Status: 🟢 supported by a locked test · 🟡 development evidence only · 🔴 refuted · ⚪ not tested. "Supported" always means: on the data named.

| # | Claim | Status | Evidence, or what would test it |
|---|---|---|---|
| H1 | Real levels last longer, as we zoom, than levels in data with no structure | 🟢 made-up data, round boxes | A09 test: 94.6% right with levels, 0.7% false levels |
| H2 | A search without a luck check reports levels in empty data | 🟡 | A09 development: the baselines that return several levels do this often |
| H3 | One luck model is not enough; which one is needed depends on the shape of the empty data | 🟡 | A09 development |
| H4 | The tree builder matters: Ward beats single, complete and average linkage at this job | 🟡 | A09 development, round boxes only. Ward favours round boxes, so this may not hold for other shapes |
| H5 | Annealing finds levels at least as well as a simple linkage tree | 🟡 | A09 development: equal at ranking levels (59 against 60 of 60), over 50 times slower |
| H11 | The luck check does better than one fixed cutoff | 🔴 on its own | A09 test: fewer exact answers (−3.3 points), no clear difference in false levels |
| H12 | A level should be both unlikely by luck and big enough: asking for both gives fewer false levels than size alone | 🟢 made-up data, at a price | A09 test: 2.8 points fewer false levels, 3.8 points fewer exact answers |
| H6 | The method works on real nested data with known levels | 🟡 development points **against** it, for flat levels | A10 on frogs: no level found, though the labels are in the data |
| H7 | One data set can have several valid trees (views), and they can be found separately | ⚪ | Stage 2 |
| H8 | A change of levels over time can be found and dated | ⚪ | Stage 3 |
| H9 | We can tell when a level dropped a feature it still needed | ⚪ | Stage 4, survey 6 §11 |
| H10 | The same level strengths come back in unrelated kinds of data (the order/disorder idea) | ⚪ | A08, after H6 |
| H13 | A label can be carried by the data without forming a level | 🟡 | A10 on frogs: nearest sound from another recording shares the species 86% of the time, yet no flat level was found |
| H14 | Real boxes sit at their own depth, so each branch must be judged by itself | 🟡 | A10 on frogs: branches match species (0.60 to 0.68 mean overlap) where no flat level exists |
| H15 | The clearest boxes in real data may come from how it was collected, not from the thing studied | 🟡 | A10 on frogs: 6 of 10 kept boxes follow one recording |
| H16 | Testing each split against a luck model (Kimes-style) keeps false groups low on real data | 🟡 | Loop 5 X70: v1.3, 11/43 classes with 8 false (9-set panel, seed 8101, one seed). Spectral with eigengap, same seed: 12/43 with 35 false (X90) |
| H17 | Levels that hold in other branches are rarely false | 🟡 | Loop 5 X79, X81b, X83: 0 of 64 false groups transferred (95% CI 0 to 6%), over 3 data sets (HAR, DSA, gas) |
| H18 | Removing a factor that crosses the levels reveals them; removing one they sit inside destroys them | 🟡 | Loop 5 X35, X36: penguins 1 → 3 of 3 species after centring by sex; centring by island destroys them |
| H19 | The evidence count (agrees + replicated + island) separates real from false groups | 🟡 panel / 🔴 fresh sets | Panel: evidence ≥ 2 kept 1/18 false (X61 to X63). Fresh 4 sets: removed only 15 of 38 false groups (39%, CI 24 to 57%; X77) |
| H20 | Standardising each feature hides groups that live in one feature | 🟡 | Loop 5 X43 to X49 (made-up: 0 of 72 found); X82 (DSA: 5 of 8 people gave 0 groups) |
| H21 | Our tree stops early because of the luck test's power, not the bar | 🟡 | Loop 5 X93 (inheritance bar: no change), X94 (penguins node p ≈ 0.06 at B = 200, 3 seeds) |
| H22 | A more powerful split statistic needs a more realistic luck model, or real data fails | 🟡 | Loop 5 X95 (gmm + Gaussian luck: 74 false on 6 sets) against X96 (gmm + one-hump margins: 52 false, penguins 3/3) |
| H23 | Mixture-test extra groups with evidence ≥ 2 form a usable "deeper" tier | 🟡 panel / 🔴 fresh sets | Panel X97b: 12/17 real kept, 8/132 false (precision 60%). Fresh sets X98: +4 classes but +19 false, precision 27% (AD3 failed). Development only |
| H24 | Different clustering methods solve different data sets, so choosing between them can beat the best single one | 🟡 | A12: best single method not told k solves 14 of 32; a perfect pick, made with the labels, 19. Development only |
| H25 | A judge without labels can choose between methods well enough to beat always using HDBSCAN | ⚪ not shown | EX1: best of seven judges 16 against 14 (+3, -1, sign test p = .63). Development only |
| H26 | Lumbermark's tree with k chosen without labels beats always using HDBSCAN | ⚪ not shown | EX2: 15 against 14 (+1, -0). Told k 22, so the tree is good and the rule for k is not. Development only |
| H27 | Comparing each split with flat luck data tells whether there are groups at all | 🟡 supported on made-up data | EX3: false groups 5 of 35 against 30 for HDBSCAN; no development set called empty. Fails on single thin rings. Panel not run |
| H28 | The same comparison finds the right number of groups | 🔴 not supported | EX3: 9 to 10 of 32 against 14 |
| H29 | Levels made of rings and bars are nested cuts of Lumbermark's tree | 🟡 supported on made-up data | EX4: 80 of 80 sets (95% CI 95 to 100%), Ward 0 of 80 |
| H30 | "Lasts longer than luck" picks those levels | 🔴 not supported on this tree | EX4: exact on 46%, false levels on 32 of 100 empty sets. On Ward's tree and round groups it still holds (98%) |
| H31 | Comparing each side with ground of its own local dimension solves thin and filled groups alike | 🔴 not supported on real shapes | EX5: 13 of 32, always-H 14; only 2 of the 6 sets lost in EX3 won back |
| H32 | Asking that both sides of a split are real removes false groups and false levels on tailed data | 🟡 supported on made-up data | EX5: false groups 5 of 35 against 30 for H; false levels 2 of 100 against 32 in EX4. Not for one curve or one ring |
| H33 | Merging many answers solves sets that no single answer solves | 🔴 not supported | EX6: eac solves no set that H, G, K and own-ground all miss; merge 8 of 32 |
| H34 | Two trees that check each other place levels on round **and** long shapes | 🟡 supported on known kinds, 🔴 not on new ones (made-up data) | EX7: 90% exact against Ward's 68%; moons and mixed sets 32% |
| H35 | A judge that also asks "is anything left to split?" picks better than dunn | 🔴 not supported | EX8: 14 and 16 of 32 against 17; made-up data 65 and 66 against 64 of 80 |
| H36 | The coarsest level is the better single answer | 🟡 for long, thick groups; 🔴 with one group far away | EX9: 69 against 40 of 80; 0 against 20 of 20 |
| H37 | Drawing the data again tells better than flat-data luck whether there are groups at all | 🟡 supported on made-up data | EX10: false on 1 of 35 and 8 of 72; own-strict 2 of 35 and 18 of 72; HDBSCAN 30 and 72. Costs one or two solved sets |
| H38 | A judge trained on made-up data picks well on kinds of data it never saw | 🟡 on made-up families; 🔴 not better than the pool on the 32 sets | EX11: left-out .819 against .619; 32 sets .747 against .801; real AR .614 against .536 for k-means with silhouette (may be luck) |
| H39 | A published transformer for tables is a better proposer than our answers on real sets | 🔴 not supported | EX12: TabClustPFN .546, TabK + mixture .492, our judge .614, k-means with silhouette .536 (9 sets; differences may be luck) |
| H40 | Cutting fine and joining by overlap beats HDBSCAN, or adds good answers to our list | 🔴 not supported | EX13: alone .109 to .147 lower on 400 fresh sets; adds .003 to the best possible answer. Our own version; the authors' scores were not reproduced |
| H41 | Silhouette on path distance repairs the learned judge on rings and curves | 🔴 mostly not supported | EX14: rings .592, curves .698, both below the prediction. The measure helps a little (.031, .008 to .057, small copies) |
| H42 | Asking "one group or several?" first, with a learned cut-off, improves the learned judge | 🔴 not supported | EX15: -.025 AR (-.035 to -.016) on 1,500 left-out sets, worse in both directions |
| H43 | Practice on varied made-up tables improves the judge on kinds of table it never saw, without harm to shapes | 🔴 not supported as a whole | EX16: first half yes (+.061, +.042 to +.080), second half no (shapes -.012, -.019 to -.005) |
| H44 | A simple picking rule from the literature is as good as our learned judge | 🔴 not supported | look58, 216 made-up sets: best rule .672, small judge .732 (-.060, -.090 to -.032); 18 rules compared, development data |
| H45 | The judge chooses better when it sees whether an answer comes back on new draws | 🟡 small gain, development data | EX17 small test: +.015 against shuffled columns (+.004 to +.027), 900 sets used before; to be shown again on fresh sets (EX18) |
| H46 | A number of groups computed from the data (smallest number that could have made it) helps the judge | 🟡 small gain, development data | EX18: +.010 against another set's number (+.002 to +.019); +.022 on tables; misleads on long tails (E66); a version with own radii does harm (EX19, -.018); to be shown on fresh sets |
| H47 | Category columns make false groups; leaving them out before grouping helps and harms nothing else | 🟡 supported, development data | look79, EX20: +.432 on `steps`, +.265 on new `cat-` tables, shapes +.001; made-up data only; must fail where only categories carry the groups. EX21: +.031 on fresh sets; real sets: ecoli up, digits slightly down |
| H48 | The entropy ladder, as a hint after the judge, lowers "too many groups" and helps overall | ✅ supported, development data | EX23: +.017 (+.009 to +.026) over DW of the same run, +.004 (-.003 to +.012) over EX21's DW; not the deciding arm; needs fresh sets and several draws. **EX24: confirmed on 960 new sets, +.007 (+.001 to +.013); too many groups .057 to .046; not on tables**; **EX25: harms on 47 life-like tables, -.014 (-.029 to -.003)** |
| H49 | A judge that practised on labelled news groups news better than the live app and than plain tuning | half: ✅ live app, 🟡 tuning not shown | EX26, 379 articles: +.163 (+.062 to +.273) over the live app; +.019 (-.030 to +.069) over tuning; +.009 over the simple recipe |
| H50 | Facts (what happened, numbers, day, main points) give better groupings of news than words alone | ❌ not shown | look80, on the 555 older articles, against shuffled facts: +.013 tuned, +.006 with the judge, bar +.02 |
| H51 | Headline and excerpt alone, tuned with precision of .80, beat the live app by .03 or more | ❌ not shown | look81: +.010 (23 of 40 halves); without the precision condition +.048 |
| H52 | One fixed recipe on the whole window beats the live app on fresh news | ✅ supported, clean test, AI labels | EX27: +.199 (+.110 to +.280), 563 articles |
| H53 | Public labelled headlines teach a pair rule that groups our news better | ❌ not shown | look82: -.062 alone, +.007 added to our own labels |
| H54 | Word vectors made by counting find events told in other words | ❌ not shown | look83: -.126 mixed in, +.009 as a clue |
| H55 | A published way to form groups (Louvain and others) beats average link on our news | ❌ not shown | look84: all eight below (-.026 to -.141) |
| H56 | Enriching each article by its closest articles finds events told in other words | ❌ it harms | look85: -.072 (-.137 to -.013) |
| H57 | Article text beside headline and excerpt improves the grouping | 🟡 lead | EX27 +.015, look85 +.023, better on all three sets, no interval above 0; 60 to 84% of the articles have text; EX28, other news: +.155 (+.107 to +.209), described |
| H58 | What limits the score is the unclear meaning of "one event" | ❌ refuted for AI readers | second reader: agreement .964 (.92 to .99) |
| H59 | Headline and excerpt hold enough to group far better than word methods do | ✅ supported, AI readers | a reader reaches .96 on the same input, word methods .67 at most |
| H60 | At the level "same event or same story" the recipe reaches precision .80 | 🟡 to be tested on new days | C45, section 9: .90 on the fresh 563, but read after seeing the groups |
| H61 | The gain over the app comes from reading all articles at once | ✅ supported on three development sets | look86: one by one with fading and its own cut -.114 (-.185 to -.047) |
| H62 | The recipe works unchanged on news from elsewhere | ❌ not shown | EX28, clean: .499 against .495 for the live way (-.053 to +.064); HLGD before it looked good (.528 against .357) but was not clean |
| H63 | A count-based language model of our own news (HBCL's parts) sees one event in other words | ❌ not shown | look87: -.004 (-.062 to +.056); it predicts words 21% better, but not events |
| H64 | How rare the shared **combination** of concepts is tells events apart better than rare words one by one | ❌ not shown | look88: +.006 over concepts alone |
| H65 | Forgetting by a power law, (1 + days)^(-1/2), is as good on our news and better where reports come late | 🟡 lead | look88: -.008 (-.040 to +.024) on ours; .596 against .499 on the Gun Violence Corpus, described |
| H66 | Two blocks, running memory for near reports and session memory for late ones, beat one rule for both | ❌ not shown | look89: -.017 on ours; on the American corpus under slow forgetting alone (-.069, -.067) |
| H67 | Our own groups can teach which words carry the same information, and that improves grouping | 🟡 the first half yes, the second not shown | look90: 370 pairs learned, many right; +.010 on concepts (-.021 to +.043) |
| H68 | Moving articles through the space at rising sharpness shows the levels topic, story, event by itself (the owner's original plan) | ❌ in this form (pull only) | look91: stories .515 against .840 for the tree |
| H69 | Matching word vectors one by one finds events better than equal words or averages | ✅ against averages; 🟡 not shown against equal words | look92: +.378 (+.265 to +.486) over averages; .643 against .613 for equal words |
| H70 | The entropy ladder finds events in a space of likenesses without a chosen cut | ❌ | look92: .073 at time 1; it stops at 26 to 40 large groups, a higher level |
| H71 | Gradient descent with hold, pull and push on the likenesses finds events as well as the tree, and shows levels as resting places | 🟡 pull and push level with the tree; ❌ no resting places on real news | look93: .632 and .299 against .642 |
| H72 | Real news has at least two rungs that live longer than in shuffled news | ❌ not shown; the measure was poor, see the plan | look94, `Abstractor/docs/PLAN-LEVELS-1.md` |
| H73 | A profile of likenesses over many directions finds events better than one number | 🟡 not shown | look95: .647 against .645 and .641 |
| H74 | Groups that hang together through several layers are lost when the layers are added up | ⚪ planned | look96, card C57 |
| H75 | Without time in the likeness, the longest steady stretch of the tree is the story level | 🟡 clue | look91, control: .840 (.75 to .93) on HLGD; not tested on our news |
| H76 | The same matching rule, used again on events, finds stories in our news | ❌ not shown | look97, card C58: +.208 (-.074 to +.395) over events only; +.038 (-.196 to +.208) over the normal tree |
| H77 | The level above events mixes story and kind of news; names of the matter separate them | 🟡 clue | look97, wrong groups read after the verdict; not tested |
| H78 | Inside a wide group, words weighed again by their rarity in the group split it into the true stories | half: splitting ✅, new weights ❌ not shown | look98, card C59: +.227 (+.073 to +.381) over unsplit rooms; +.020 (-.007 to +.037) over old weights |
| H79 | A smaller climb followed by zooming finds stories better than the normal tree | 🟡 clue | look98: .593 against .525, +.069 (-.028 to +.147); seen after the run |
| H80 | Shuffled copies are the wrong test on the way down: rooms of unrelated articles should split | ✅ on made-up rooms | card C60; judged on real news by EX29 **Withdrawn: it separated pairs but invented groups (look106)** |
| H81 | A rare shared phrase says more than its words | 🟡 small | card C62, after review: about 1.5 times the odds beyond the other clues; side by side or not makes no shown difference |
| H82 | Article text and first sentences raise the event score | ✅ on used data | look100: +.064 (+.013 to +.115) in the same run; against the older recipe +.047 (-.006 to +.099) |
| H83 | The entropy ladder tells something about events that likeness alone does not | 🟡 | look100: error -66 beyond a curve in the likeness; gain in F1 not shown by itself |
| H84 | Tools as suggestions after the judge raise the event score | ❌ not shown | look101: -.001 (-.030 to +.026); error 1,159 to 1,110 |
| H85 | A rule that judges whether two groups belong together beats the pair rule | ❌ | look102: -.063, better on 0 of 4; tears large events apart |
| H86 | Adjusting the weights of the space on some branches for the final score holds on another branch | ❌ | look103: .679 against .708 for equal weights; other weights on every branch |
| H87 | Letters, words, first sentences and text in equal parts beat the recipe | not shown on clean news | look103: +.040 on used data; EX30: +.137 (-.028 to +.266), without the largest event +.035 (-.049 to +.118) |
| H88 | Knowledge of language is the missing part | 🟡 a part of it | look104: +.038 (+.012 to +.066) on used data; under the mark of .05 |
| H89 | Signs in the headline (stage, place, number, opinion) can stop wrong joins | ❌ too rare | look105: at most +.003 each |
| H90 | Without a check the way down invents levels where none are | ✅ on made-up news | look106: 100% of empty rooms, 60% of their articles; with the check 9 to 12% |
| H91 | Menu text of websites taken for article text costs score | ✅ used data | debug mode: .708 to .723 (+.005 to +.030) |
| H92 | Attention over the surrounding words gives word vectors that match better | meaning ✅, events ❌ (used data) | look108: right meaning .847 against .500; events .716 against .723 |
| H93 | Weights per voice, learned from how often it is right, beat the equal mean | ❌ used data | look107: .715, evidence .693, overruling .722 against .723 |
| H94 | Hints from lower levels on whole groups beat the equal mean | ❌ used data | look109: .706 against .723 |
| H95 | Attention helps more when many subjects are mixed (the owner) | ❌ | look110 on the edge (.434, .418); EX32, larger and with equal sizes: .420 against .426 |
| H96 | Hints from lower levels help when there are 100 times more examples to learn from | open | card C73, EX31 |
| H97 | Attention's gain grows from 2 to 32 subjects | ❌ not shown | EX32: -.001 (-.007 to +.005) |
| H98 | An AI judge with the owner's rule sides with the owner on 80% of sure pairs and does not contradict itself | not tested | card C75. **Corrected 2026-12-25 15:33: the answers to the 40 pairs came from ChatGPT, not from the owner.** So .84 is agreement between two AIs |
| H99 | The equal mean beats the live app's way on news sorted by other people | ✅ shown once, one theme, titles only | EX33: .448 against .372, +.076 (+.017 to +.162) |
| H100 | The equal mean beats the live app's way on large stories, frozen (A) and with cut and fading learned (B) | A ❌, B ✅ narrowly | EX34: .512 against .534; .505 against .480 |
| H101 | One machine without numbers of its own finds known levels in five kinds of data when only the translator changes (the owner) | ✅ shown once, one seed | EX35: tree F over chance in 5 of 5; flat grouping 1 of 5 |
| H102 | Dealing the raw pieces instead of the translated columns stops invented levels and keeps the real ones | ✅ | EX37: 59 of 60 to 1 of 60; known groups kept in 5 of 5 |
| H103 | The machine recovers hierarchies of two levels, not of three with small groups | ✅ words; numbers only one level | EX36: words 40 and 1 of 40, numbers 14 and 0 of 40 |
| H104 | Looking at the first three cuts and along the strongest directions finds small groups side by side without inventing more | ✅ made-up numbers, ❌ real data | EX38: medium 24 to 39 of 40; real data in more pieces |
| H105 | Inside one event, words weighed again split it into bundles of the same information | 🟡 clue | look111: 4 of 5 events split, 0 of 100 shuffled copies; excerpt mark 2 of 5, not passed |
| H106 | Without a language model, a sentence can be told known or new by how much of it one earlier sentence already said | ❌ as a yes or no; 🟡 as an order (AI judged) | look113, three other events: 66%, always one answer 74%; order 79 to 84% |
| H107 | Different numbers in two sentences about the same show a changed fact | 🟡 clue, AI judged | look113: 12 of 22 found, 12 of 21 right |
| H108 | Ignoring what is known, with attention for the meaning, tells known from new | ✅ above the mark, AI judged; gain by attention not shown | C84, look115: 72.0 and 71.2% (guessing 50%) |
| H109 | Grouping the finished story again gives better bundles than deciding one by one | 🟡 used data, AI judged | C85: .38 to .50, readers .80 |
| H110 | A shared core of words finds the message of a box | ❌ used data | C86: .50 to .41; the core is the subject |
| H111 | The entropy ladder finds a better line for every story | ❌ used data | C87: .444 to .494 against .501; perfect line .573 |
| H112 | Kinds of happening (arrest, win, protest) separate the bundles of a story | ❌ on locked real stories, ✅ on made cases | C88: 0 of 5 second bundles found; made cases .80 to .92 |
| H113 | Weighing anew inside every group finds more real inner groups | numbers with much noise ✅ (made-up), texts ❌ | C90: +.131, -.103 |
| H114 | What can still be predicted farther ahead is a higher level: grouping by the predicted place finds slow and fast states, and invents none without groups | ❌ in this form | EX40, trial only: 4 of 14 against 12 of 14; dropped (card C92) |
| H115 | Copies that keep the memory of a series stop Abstractor from inventing groups in time data, without losing the real ones | 🟡 partly | EX41: far fewer (walks 40 to 20, waves 39 to 2), nothing lost, but not under the mark; not adopted (card C93) |
| H116 | Bits saved over bits paid tells real cuts from luck without any copies | open | theory: one bell curve .64 to .73 at every cut, two groups over 1 from 3.5 spreads on (card C95); one arm of EX42 |
| H117 | Counting the ties a cut tears apart stops invented groups in time data and shows groups closer than 3.5 spreads | open | sums: 3 apart .85 to 1.25 (card C96); EX42, trial only: no invented groups, most real ones missed; dropped. **EX43: the first half holds** (0 of 160 invented against 93) |
| H118 | With stray items pulled back, the height finds the real groups as well as Abstractor and still invents none in time data | 🟡 partly | EX43: invents none (0 of 160), slow groups better (+.028), fast ones worse (-.027, mark missed) |
| H119 | If every part pays for its place by its own size, the small groups are found as well as by Abstractor and still nothing is invented | ✅ on these data | EX44 passed: +.054 against Abstractor, 0 of 200 invented; one family of made-up data; fails on 9 of 40 `bursts` (card C99) |
| H120 | The ladder of EX44 finds the activities of people it has never seen, and invents none in copies without states | 🟡 partly | EX45: 0 of 80 invented, +.170 against Abstractor; stops too early for 5 of 16 people, R4 missed (card C100) |
| H121 | A spread of its own for every part finds groups of unequal width, loses nothing on equal ones and invents none | ✅ on these data, with a cost | EX46 passed: +.058, -.001, 0 of 200; but big groups -.049 on unequal data, `bursts` 25 of 40 (card C101) |
| H122 | Taking the shorter of two ways of pulling back keeps the gain for small groups and gives the big ones back | ✅ on these data | EX48 passed: +.001 big, +.052 small, 0 of 200 invented (card C103) |
| H124 | Counting the first moment after a gap finds states that are visited once, and invents none where a state only drifts | ❌ no gain seen | calculation .89 to 1.30; EX49 planned (card C106) |
| H125 | On people nobody here has seen the ladder names activities as well as the best of four hidden Markov models and invents fewer | open | EX50 planned (card C105) |
| H123 | Big groups break because several true ladders cross in them and we keep only one (the owner) | open | EX47, a look: the day explains 12% of how events of 30 and more articles were cut; fits, but fits a too ready equation as well (survey 15, section 9) |
