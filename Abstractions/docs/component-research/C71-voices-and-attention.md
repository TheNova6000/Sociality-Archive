# C71. Weights for the voices, and words that find their meaning by attention

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"lets give weights for each voice and lets learn it in a way how much of them gives correct answers ... i think we dont need letters"* and *"words or vectors in hyperspace r not real vectors having correct meaning this is something which can be navigated by attention; self attention and multi head attention is built to find correct vectors by attention with other surrounding words and point towards correct vector"*. Two helper agents develop.

## Sources [abstracts]
| Source | Finding | For us |
|---|---|---|
| **Arora and others, 1601.03764** | the vector of a word with several meanings is the **sum of its meanings**; simple algebra can take them apart, about 2,000 "discourse atoms" | the owner is right: *court* is one point for law and tennis. And it can be undone without a language model |
| Li, Altafini 2612.13356; earlier 2512.01868 | attention = points that move towards the points they resemble | the owner's navigation, now **inside one article**, word by word |
| Alswaidan, Varner 2603.06875 | one step of attention = one step of gradient descent on an energy; needs no learning | attention without a network that must be trained |
| **Dong and others, 2103.03404** | attention repeated without keeping the old vector makes all words the same, very fast | one or two steps only, and keep most of the own vector |
| Voita and others, 1905.09418 | few heads do the work, each with a clear role | few heads with a meaning we choose: names, actions, things, near neighbours |
| Wieting, Kiela 1901.10444 | much of what sentence encoders reach comes from good word vectors with **random**, untrained layers; training adds little there | fixed attention is a fair try; a shuffled control is a must |
| Nandakumar 2008 (10.1109/TPAMI.2007.70796) | best mix of scores: how likely is this score among right against wrong pairs | the way to learn the voices |
| Bruch 2210.11934 | a learned weighted mean needs few examples | the same |

Not found in this short search: fixed attention over count-based vectors for grouping news. That is not a claim that nobody did it.

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| **Menu text of websites was taken for article text** (thehindu, france24; 28 articles) | debug mode, front | taken out: .708 to .723 (+.005 to +.030) |
| The pair list with its cut at .10 and rounding costs .005 | debug mode | exact numbers from now on |
| The mean of the voices orders pairs better (.714) than any voice alone (.594 to .652) | debug mode | mixing is right; the question is how |
| 343 true pairs are known to a voice and lost in the mean, but "any voice" brings 1,685 more wrong pairs | debug mode | a voice may overrule only where it is **reliable** |
| Seven weights learned for F1 did not travel | look103 | learn on the **order of pairs** (smooth, thousands of pairs) and on evidence, not on F1 |
| A common scale made from strangers harmed (.688) | debug mode, R2 | the scale must come from right against wrong pairs |
| Averaging word vectors over an article fails (.24); GloVe matched word by word .62 to .64 | look92 | attention moves words, **no averaging over the article** |

## Two developments
**A. look107, the voices.** Arms: EQUAL repaired; without letters; learned weights (order of pairs); evidence (each voice's score turned into "how many times more often right than wrong", added up); evidence with the state of the pair (text missing, no excerpt). Learned on four sets, read on the fifth.
**B. look108, attention.** Each word's vector takes a step towards the surrounding words it fits; heads; one or two steps; then matching word by word as in look92. Controls: no attention, context from another article. First a test with words of two meanings.

*Predictions:* repaired EQUAL .72; without letters -.01 to +.005; learned weights +-.01; evidence -.01 to +.02; attention: finds the right meaning in the test of two meanings (80%), but +.00 to +.01 for events (60%).
*Pre-mortem:* a fifth use of the same labels; GloVe knows no HYDRAA; headlines have few words to attend to; attention pulls all words of one article together, which makes articles of one kind more alike.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| **look107, voices** (2026-12-25 09:01) | can weights learned from right and wrong answers beat the equal mean? | **no** (table below) | equal mean, menus out: **.723** |
| **look108, attention** (2026-12-25 09:11) | do words find their meaning through their neighbours, and does that find events? | **meaning yes (.847 against .500), events no** (.716 against .723) | nothing for events; the test of meaning is kept |

### look107 in detail (five used sets; recounted by the session with its own code: the same)
| Arm | F1 | against equal (95%) |
|---|---|---|
| **equal mean of four** | **.723** | |
| without letters | .714 | -.008 (-.030 to +.012) |
| without words | .719 | -.003 (-.033 to +.024) |
| without first sentences | .688 | **-.035 (-.077 to -.004)** |
| without article text | .709 | -.013 (-.044 to +.019) |
| *without letters and words (added afterwards by the session)* | .691 | about -.03, no interval |
| learned weights | .715 | -.008 (-.037 to +.018) |
| evidence per voice | .693 | -.030 (-.060 to .000) |
| evidence with state of the pair | .694 | -.028 (-.057 to -.002) |
| a sure voice overrules | .722 | .000 |
| control: evidence learned from shuffled answers, 3 draws | .712 to .716 | |

**What we learned**
1. **Letters are hardly needed, as the owner thought; neither are words alone.** They say nearly the same. One of the two must stay: without both .691.
2. **The learned weights agree between the sets** (letters .15 to .20, words .18 to .22, first sentences .29 to .33, text .30 to .34): the first sentences and the text deserve more. But it brings no score.
3. **Why not:** at a score of .30 every voice gives about the same evidence. They are already on nearly one scale, so weights have little to repair.
4. **Overruling saves nothing:** only 16 pairs had a voice at its 90% level while the mean stayed under the cut, and none was true. The 343 true pairs a voice had and the mean lost lie where that voice is unreliable.
5. So the limit is **what the voices see, not how they are mixed**. That points to the owner's second idea, attention.

*Weak points:* the evidence arm lost to its own shuffled control, partly because of how it was built (big events counted less in one and not the other); the fair version gives .705, still no gain. The five sets have been used many times.
*Predictions:* equal .72 right; without letters right; learned weights within .01 right; **evidence -.01 to +.02 wrong (-.030)**.

### look108 in detail (F1 recounted by the session from the saved groups)
**1. Meaning.** Two unlike words glued into one point; do the neighbours pull it to the right one? Settings chosen on 150 pairs of words, read on 150 others.
| | nearer to the true word |
|---|---|
| no attention (a coin by construction) | .500 |
| **attention** | **.847** (.832 to .863) |
| all neighbours looked at alike | .831 |
| neighbours of another article (control) | .512 |
| GloVe words only (check against a leak) | .832 |
| real words of several meanings, same subject or not (AUC) | .583, control .508 |

**2. Events.**
| Arm | F1 |
|---|---|
| equal mean, menus out | **.723** |
| matching word by word, no attention / attention / two steps | .657 / .651 / .633 |
| learned matrix (one linear map) | .660 |
| equal mean + matching without attention / with attention | .718 / .716 (-.007, -.031 to +.023) |
| equal mean + CONTROL, neighbours of another article | .729: the highest number is the control, so differences this small are chance |

**3. Heads.** One head that sees all words is best (.847); names, actions and things as own heads .507 to .809; joined .801 to .820. Repeating washes the words together (after five steps the true word is nearest in .319, one step .791).

**What we learned**
1. The owner's claim holds: the surroundings carry the meaning, and a rule without training finds it.
2. Choosing whom to listen to adds little (+.016) to listening to all neighbours alike.
3. **Mixed-up meanings are not our problem.** Of 1,082 wrong pairs, 494 are on the same subject, 58 on another (530 unknown). *Court* means court in both articles; it is another case.
4. After attention the same word is still .987 alike in two articles, so the matching hardly changes. Making it count more by its surroundings (ATT-S) harmed (.640).
5. Voices, weights and meaning are all tried: what is missing is what tells **two events of one kind** apart.

*Predictions:* finds the meaning: right; +.00 to +.01 for events: wrong (-.007, inside chance).
*Not checked:* a longer context than the saved words; vectors for more names; whether the learned matrix counts as a neural network (owner decides; it did not help).

### Looked at after the owner's question (2026-12-25 10:24): what does our word space know?
The owner: *"if we were using a already trained hyperspace something from llm training we would already have a concept for warangal or other places like we seen in word to vec so we r not using hyperspace"*.
- Our space is a **small cut** of trained word vectors (GloVe, 60,000 words, 100 numbers). **Not in it:** warangal, karimnagar, nizamabad, secunderabad, revanth, ktr, brs, hydraa, **godown**. Of 2,721 words in 20 or more of our articles 174 are missing. They had own vectors from our few articles in look108 and look110, none in EX32 and EX31.
- It is a real meaning space: fire and blaze .69, killed and dead .83, paris - france + india = delhi .87.
- **It cannot tell facts apart:** hyderabad and chennai .79, monday and tuesday .99. Places, people and days must be compared exactly.
- **Two faults of ours:** the plural rule cuts *parties, companies, families* to *partie, companie, familie*, which GloVe does not know; and *fire* stands on the list of ignored words, so it is in none of our articles in the attention tests. Both are to be repaired before the next build. EX32 (running) has both, in every arm alike.
