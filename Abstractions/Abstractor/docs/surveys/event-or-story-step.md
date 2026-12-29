# One event, or two steps of one story? (2026-12-25)

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

**Question.** How do others separate the events inside one story, and what can this system use, without a network and with a small one?
**Answered means:** a ranked list the session can act on, and a frank word on .80.
**Not repeated here:** [above-80.md](above-80.md) (general ways above .80).

**How each source was read:** [full] = method and result parts of the paper itself. [passage] = the quoted part or table only. [page] = the maker's web page, read through a summary. [snippet] = a search result. [ours] = our own files. [sum] = my arithmetic. [guess] = my estimate.
Some tables lose their row order when a PDF becomes text. Where I could not match rows safely, I give no number.

## Short answer
1. **Everybody finds the same thing we found.** Names, places and kind of news belong to the *story*. They do not separate its events. Time does, and what happened does.
2. **Lists of verbs (WordNet) and strict slots gave no gain where they were measured.** A *perfect* list of equal actions gave +5.5 points on easy data and +1.6 on data like ours.
3. **A rule that forbids a join must be right about 2 times in 3**, and it must fire over 4 times more often on wrong joins than on right ones (section 3). Our place, type and name conflicts do not reach that. This explains why every veto failed here.
4. **Without a network I expect +.01 to +.03 more, not .80.**
5. **With a small network the big step is teaching it "same event", not the network itself.** Untaught models score like our word rule. Taught ones close about half to two thirds of the gap to a person, on headline pairs.
6. look104 used an **untaught** model (+.038). So its lesson "`.80` does not come from this model" is right for that model, but says nothing yet about a taught one.

## 1. How others separate events inside one story

### 1a. Threads and incidents (no network): the nearest to our problem
| Work | Data | Score | Result | What made the difference | Read |
|---|---|---|---|---|---|
| **Nallapati 2004**, event threading | 53 topics of CNN news, 27 for the test; about 27 articles and 4 events each | pairwise F1, mean over topics | plain TF-IDF with average link **.50**; with **fading over time .54** (significant); with places .45; with person names .45; told the true number of events .51 to .54 | **only time.** The authors: articles of one topic share places and persons "irrespective of the event" | [full] |
| **Feng, Allan 2007**, incident threading | 6 science topics, 280 articles, 30 incidents; tuned and scored on the same data | pairwise F1, all pairs | baseline .410; small weights for who and where **.455** (not significant); joining and linking at once .321 | **key verbs and time words "did not show any help"**; their fields were nearly empty | [full] |
| **Yang 2002** | 36 events in 4 kinds (air crashes, bombings, hijackings, tornadoes) | cost of finding the first report (lower is better) | .550 to .455 (**-17%**); with perfect kinds .355 (-35%); knowing the kind alone only -3% | inside each kind: **leave out the words typical of the kind, weigh names anew** | [passage] |
| **Kumaran, Allan 2004** | TDT3 | the same cost | .572, with dull words per kind .558, with names too **.523**. On TDT4 no clear gain | names help for crime and court news, **other words help for elections** | [passage] |
| Piskorski 2018 | crisis news, about 17,000 checked pairs | F1 of pairs, "related" (aftermath counts as related) | clues on text 94.7; with place and type 98.6 | names and rare words best, **numbers weakest** | [full] |

**Reading.** Piskorski asks for the *story* and gets .95 without a network. Nallapati asks for the *events inside* it and gets .54. That is our gap, seen by others 22 years ago. Our fading already holds the one clue that worked for Nallapati.

### 1b. The same event across documents (event coreference)
Here the words that name the event are marked by people. Scores are CoNLL F1, a mean of three group scores. **Never compare them with our pairwise F1.**

| Data | Same main word = same event ("lemma baseline") | Better system | Read |
|---|---|---|---|
| ECB+ (two similar events per topic) | 61.9 alone; **74.4** if articles are grouped by TF-IDF first; 76.4 and 76.5 in other set-ups | 81 to 87 (networks) | [full], [passage] |
| Gun Violence Corpus (hundreds of shootings) | **33.8**; with TF-IDF 50.3; with day instead of text 51.5 | clues with boosted trees 59.4; networks 74 to 87 | [full], [passage] |
| Football corpus | 42.9 | clues 54.3; network 78.7 | [full], [passage] |
| WEC (from Wikipedia links) | 53.1 | 62.3 | [passage] |
| RECB (four large stories) | 30.0 to 48.2 | 64 to 75 | [passage] |

**Why the simple baseline is misleading.** ECB+ has few events per kind: "murder" nearly always means the same murder. As soon as a kind repeats, the baseline falls apart. In RECB the word "attack" belongs to 24 events of one story. Counted in **pairs** the lemma baseline has F1 **.095** on ECB+, .364 on the Gun Violence Corpus and about .05 to .06 on RECB [passage]. So: the action word alone is a weak judge.

| What was tested | Result | Read |
|---|---|---|
| Hiding parts from a clue-based system (Bugert 2021) | gun news: **action and time matter most, place and people "barely contribute"**. The day of publication is worth more there than the text. | [full] |
| Learned list of equal actions (Ahmed 2023) | the list from training data: 76.4 and 51.8. **A perfect list, made with the answers: 81.9 and 53.4** | [full] |
| WordNet likeness of actions (Vossen, Cybulska 2017) | lemmas only 73; with synsets 73; with WordNet likeness 73: **no gain** | [full] |
| Matching the exact day instead of the year (same paper) | 1 point **lower** | [passage] |
| Predicate pairs from news tweets, Chirps (Meged 2020) | 79.5 to 80.0 on top of a network; the list covers about 30% of the pairs told in other words | [full] |
| GPT-4 asked to group everything at once (Min 2024) | about 10 points **below** the small taught models on ECB+; 10.2 and 6.1 on the other two | [passage] |

### 1c. Headlines and news pairs
| Work | Result | Read |
|---|---|---|
| **HLGD** (10 long stories, 20,056 pairs) | F1: day alone .585; **ready paraphrase model .626, with day .688**; taught on these pairs .796, with day **.828**; taught on the *article text* only .723; a person .900. Our word rule .671 [ours] | [full] |
| the same, why pairs differ | same-day pairs that are **not** the same: 44% independent events with the same actors, **36% follow-ups or sub-events**, 16% headline too broad. Same-event pairs: 37% another level of detail, 30% true paraphrase, 26% another focus | [full] |
| Eventist (storm headlines) | "same storm?" 77 to 89 with taught small networks; the easy question, storms differ in names. The **order of stages** only 55 to 57 (three classes) | [full] |
| FRECO 2025 (same event, other framing) | F1: untaught Llama 3B to 8B **15 to 62**, GPT-4 52 to 64, taught RoBERTa-base **78 to 81**, taught Llama 81 to 85. New topics in every test | [full] |
| SemEval 2022 task 8 (whole articles, 10 languages) | Pearson: ready models .51 and .60, the same models taught .79 and .82; best in the contest .818 | [passage], [snippet] |

**HLGD's list is nearly our audit.** 26% "another focus" is our "one happening told in parts". 36% "follow-ups" is our largest wrong join.

### 1d. Relations: same, sub-event, later step
| Work | What people were asked | Agreement | Read |
|---|---|---|---|
| RED 2016 | same event | CoNLL F1 65.5 between two people | [passage] |
| the same | set and member | F1 **25.1** | [passage] |
| HiEve 2014 | which event contains which | F1 .69; a trained rule reached .58 | [passage] |
| Zhao 2023 | nine kinds of relation | Fleiss' kappa .49; trained people are right in 70%, GPT-4 in 64% | [passage] |

**Reading.** People agree on "same or not". They do not agree on the finer relation. So do not label "sub-event" or "consequence" in detail. Penn Discourse, NewsEdits and update summaries work inside one text; I found no score there that helps us and did not read them deeply.

### 1e. Numbers and contradictions
- The Russian news rule: not one event if time or place conflict or the number of victims is "significantly distinguished" [full].
- HLGD: a rounded or missing number is still the same event [full].
- De Marneffe 2008: numbers conflict only if the **words around them** match, and "over 100" does not conflict with "200". Many real conflicts are simply **updates** of a number [passage].
- Piskorski: numbers were the weakest clue of all [full].
- No paper was found where a number conflict raised a group score on mixed news. Ours in look80 did not either [ours].

## 2. Without a network at run time
| Idea | Measured elsewhere | Tried here | My view |
|---|---|---|---|
| Main verb or action of the headline as a likeness | no help (Feng); strongest single part in gun news (Bugert) | look80: 17 action lists, score fell to .447 in the mean | **no** as a likeness |
| Classes from WordNet, VerbNet, FrameNet | WordNet: +0 | no | **no**: they say that "arrest" and "detain" are alike, which the lists already know. They do not say that arrest comes *after* attack |
| Learned list of equal actions from our archive | perfect list +5.5 or +1.6; so a real one gets less | look90 (which words mean the same): +.002 | **no** |
| **Stage table:** accused, arrested, bailed, charged, sentenced; tabled, passed, signed | **no measured gain found** | no, only as "type" | small trial, only as a veto that passes section 3 |
| Place conflict, type conflict | exact slots harm (survey above-80) | study 013: -.06 and -.03 | **no** as a rule for all news |
| Dull words per kind of news | cost -17% (Yang), -3% then -9% (Kumaran) | look98 inside rooms: +.020, not shown | **the best supported idea** against "two drug arrests" |
| Same quote in both articles | none found | partly inside text and words | no separate step |
| **Marks of opinion, review, list, live blog** | whole texts: F1 .89 to .91 on papers not seen in training, but with network vectors; function words are steady clues (German). **Headline alone: nothing found** | **no filter found in our code** | **do it: the rule itself decides these** |

### Licences and sizes
| List | Size | Licence | Read |
|---|---|---|---|
| WordNet | 117,000 to 121,000 synsets by the common counts, about 12 MB packed | free, "BSD-like" | [page], Wikipedia; its counts disagree inside the page |
| VerbNet 3.3 | 274 classes, 3,769 verbs | free, also commercial, notice must stay (licence text of version 3.0) | [page], [snippet] |
| FrameNet 1.7 | about 1,221 frames, 13,500 units | said to be CC BY; **the maker's page did not show it** | [snippet] |
| Chirps | 456,221 predicate pairs (2017); right in 60 to 86% | code and list public; licence not checked | [passage] |

None is installed here (no NLTK, no spaCy). Each would need the owner's yes. **I do not recommend asking for any of them.**

## 3. What a rule must achieve (check this before building)
Used numbers: 471 right pairs, 193 wrong, 174 missed (F1 .72) [ours]. For a small change, a pair helps F1 exactly when its chance of being right is above **half the F1** (Lipton 2014). Half of .72 is .36.

| Rule | It helps F1 only if |
|---|---|
| **forbids joins** | at most 36% of the pairs it removes were right. As 71% of our joined pairs are right, the conflict must be **4.3 times more frequent among wrong joins than among right ones** [sum] |
| **adds joins** | more than 36% of the added pairs are right |

**Our old conflicts against this bar** (study 013, all pairs, not only joined ones, so only a hint) [ours, sum]:
| "They do not share a ..." | same event | same story, other event | times more frequent |
|---|---|---|---|
| place | 75% | 91% | 1.2 |
| type of event | 39% | 49% | 1.3 |
| rare name | 11% | 39% | 3.5 |

None reaches 4.3. **This one count, made before any run, would have predicted both failed vetoes.** Every new conflict rule should pass it on the learning sets first. It costs nothing.

**What the errors are worth** [sum]:
| Change | F1 |
|---|---|
| all "same story" joins gone, nothing lost | +.054 |
| all "same kind" joins gone, nothing lost | +.024 |
| half of both gone, one right pair lost per four wrong | **+.022** |
| 40 missed pairs found, 20 new wrong ones | +.027 |
| the last two together | +.050, so **.77** |

## 4. Version 2: a small language model on a laptop
**Which kind answers "same event?" best**
| Kind | Example, licence, size | Speed on a processor | Untaught | Taught on event pairs |
|---|---|---|---|---|
| **Sentence vectors** (each text once) | all-MiniLM-L6-v2, Apache-2.0, 22.7 million numbers | 750 short texts a second (makers' table for models of this size, processor not named) [page]; ours: whole look104 in 5 minutes | SemEval .51 to .60; ours +.038 as one voice of five | SemEval .79 to .82 |
| **Cross-encoder** (reads both texts together) | ELECTRA-base as in HLGD; nli-deberta-v3-xsmall, Apache-2.0, 70.8 million | not given for a processor; must run once for each pair, so **doubtful pairs only** | paraphrase .626, with day .688: **like our word rule** | HLGD **.828**; FRECO .78 to .81 |
| **Small instruction model** | Qwen3 0.6B | about 20 to 28 word pieces a second [snippet, private tests] | FRECO 15 to 62 for the larger 3B and 8B | .81 to .85 with 3B and 8B; too slow and large here |

**A model for paraphrase or inference is the wrong ready-made tool.** Only 30% of same-event headline pairs are paraphrases, and the HLGD authors argue that inference is too strict: one headline often has a detail the other lacks [full]. No score of an inference model on HLGD was found.

**Networks alone lose.** On big stories a network taught on event likeness had B-cubed 69 alone, TF-IDF with time 91.7, both together 94.8 (Saravanakumar 2021) [passage]. In Slovene news, short summaries: MiniLM .600, TF-IDF .650, a large model .780 (adjusted mutual information) [passage]. look104 says the same (MODEL alone .665, EQUAL .700, together .738) [ours].

**How much of the gap is really closed?**
| Where | Words | Best small network | Person | Part of the gap closed |
|---|---|---|---|---|
| HLGD pairs, headline only | .671 (ours) | .796 | .900 | 55% [sum] |
| HLGD pairs, headline and day | .671 (ours) | .828 | .900 | 69% [sum] |
| our groups, untaught MiniLM added | .700 | .738 | not known for people | +.038 [ours] |

HLGD has 1 true pair in 6 and stories known beforehand. Ours has far fewer true pairs, and one wrong pair can pull two groups together. **So do not carry 69% over to our score.** Honest expectation with a taught cross-encoder: about **.76 to .80**. **.90 is not in sight of any small model.**

## 5. Where is the border of an event?
| Who | Rule | Follow-up | Reaction, opinion | Agreement | Read |
|---|---|---|---|---|---|
| TDT | something at a specific time and place, **with its necessary causes and consequences** | inside | inside | not found (pages would not open) | [passage], [snippet] |
| Nallapati | time and place; the reader should **avoid single-article events** | apart | apart | one reader only | [full] |
| Feng, Allan | time, place, persons and action; "updates do not belong to the old incident" | apart | apart, linked as "comment" | general news given up because of **poor agreement** | [full], [passage] |
| ECB+ | action, time, place, persons all the same | apart | apart | kappa .68, but for marking the parts, not the events | [passage] |
| Gun Violence Corpus | the incident is known from a register | sub-events by class | not covered | kappa .72 | [passage] |
| **HLGD** | an action at a specific time and place; vague headlines stay alone | apart | apart in most cases | **person against five: F1 .900**; adjusted mutual information .81 | [full] |
| **Russian task** | same time, numbers, places; "could the two titles be exchanged?" | apart | **apart** | only pairs with 4 of 5 votes were kept | [full] |
| **UA-RU News 2026** | one newsworthy event; later updates and summaries inside | "distinct" follow-up apart | **apart** | disagreement on under 10% of the clusters; these had been prepared by machine | [full] |
| RECB | same event; "nearly the same" as an own class | apart | apart | kappa .70; **.78 when "nearly the same" counts as "not the same"** | [passage] |
| Wikinews | one single current event; after a day a new article | apart | not said | none | [page] |
| GDELT | same actors, action, place and day (as others remove its repeats) | apart by day | not covered | none | [snippet] |
| **Ours** | one happening, decision or speech; **reactions of the same day inside**; a later step apart; opinion, review, list each alone | apart | reactions inside, opinion apart | two AI readers F1 .964 | [ours] |

**Best agreement:** a plain yes or no, one story read in order of time, an event = an action at one time and place, and doubtful cases = *not* the same. The agreement scores above are of different kinds and cannot be ranked exactly.

**Our rule has one soft spot:** "reactions of the same day". The three nearest modern sets put reactions apart. A minister's statement on a bill is a reaction (inside) and also "one person's one speech" (apart). The rule allows both answers. That is exactly the kind of pair in our largest error.

**Would another rule change what a good score means?** Yes.
- *Reactions apart:* closer to the published sets, sharper, fewer "voices" to be found. More follow-ups would count as wrong joins. I cannot say whether the score would rise.
- *Reactions in:* more true pairs in large groups; nearer to what a reader of a news app wants; one large event weighs even more.
- *Story as a second mark:* earlier, 65% of joined pairs were the same event and 90% the same event or story (one reader, not blind) [ours]. Part of what we call errors is a level question.

**Recommendation.** Old labels stay. For **new** sets write down, before labelling: (1) the title-exchange question of the Russian task as the test in doubt; (2) one clear answer for reactions; (3) a second label "story". Report event F1 first, and beside it how many wrong joins are in the same story. *Point 2 is the owner's decision.*

## 6. Proposals for this system, in rank order
Gains are F1 over pairs on new news and are my guesses. They overlap. A test on about 680 pairs cannot see gains under .04, so 1 to 3 are to be judged by their **counts** first.

### Without a network (starts from EQUAL, .700 to .704)
| # | Change | Expected | Effort | Needs | Tried here? |
|---|---|---|---|---|---|
| **1** | **"This article stands alone" marks.** Title patterns and address parts for opinion, editorial, review, horoscope, list, "explained", live blog, daily bulletin. A marked article never joins. By the rule of the two newest sets it is always single, so a correct mark cannot cost a right pair there. *First count:* how many wrong pairs touch such an article, and how many right ones | 0 to +.015 | low, half a day | nothing; the owner can read the list. Take care: a live blog of *one match* belongs to the match | no |
| **2** | **Kind words count less.** For each kind (crime, court, sport, weather, business) count the words typical of it in the frozen archive. If two articles are alike mostly through such words and share no rare name or number of the matter, lower their likeness. One strength for all kinds, no learned weights | 0 to +.02 | low to middle | nothing | near: look98 changed weights inside rooms, +.020, not shown |
| **3** | **Stage table as a veto.** About eight ladders written by hand (attack, arrest, charge, bail, sentence; tabled, passed, signed; plans, does, reacts). Two headlines on *different* rungs of *one* ladder, hours apart, are not joined. **Build only if the count shows 4.3 times** (section 3) on at least three of the learning sets | -.01 to +.015 | low | nothing | actions as a likeness: yes, no gain. As a signed ladder: no |

### Version 2 (starts from EQUAL + MODEL, .738 on used data)
| # | Change | Expected | Effort | Needs | Tried here? |
|---|---|---|---|---|---|
| **4** | **A small cross-encoder taught "same event?"**, asked only about doubtful pairs; its answer is one more voice in the mean. Teach on HLGD, then on our learning sets | +.02 to +.07; .80 about 20% | middle: some hours of a graphics card, then the laptop | **owner's yes:** download of a base model (ELECTRA-base or a small one with Apache-2.0). HLGD is public, so that part can run on Kaggle **without our headlines leaving the laptop**. Teaching on our own pairs would send headlines to a private notebook: separate yes | no. HLGD with word clues travelled badly (.580), so set the cut on our data |
| **5** | **Teach the sentence model we already have** in the same way. Weaker, but each text is read once and it fits the present code | +.01 to +.04 over look104 | middle | as 4, but no new model to download; training needs PyTorch, so Kaggle | the untaught form: look104, +.038 |
| **6** | **Small instruction model** as a reader of doubtful pairs, to *suggest* labels to a person, not to decide | no direct gain; -.05 to +.03 if it decided | middle | download; slow | no. Published: untaught ones are the weakest of all |

**Order I recommend.** 1 and the free count of 3 first, together, on the learning sets. Then 2 as one plan with a shuffled control (kind words exchanged for words of like rarity). Then ask the owner about 4. If the answer is no, stop work on the score of version 1 and use the time for new labelled days.

**A control for 4, fixed before the run:** the same model untaught. Without it nobody knows whether the teaching or the size did the work.

## 7. Judgement
- **The step "event or story" is a question of meaning.** Three clean studies without networks (2004, 2007, 2021) end where we end: time helps, names and places do not, action words help little.
- **.80 without a network: I agree with the first survey, about 1 in 10, and rather less for news of all subjects.** Even half of both wrong-join classes gone gives only about .74.
- **.80 with a taught small model: about 1 in 5.** .90: no.
- **The label rule is part of the limit.** The soft spot in section 5 touches the largest error class. Clearing it for new sets costs one decision.
- *Confidence:* high that names, places and verb lists do not carry it (many independent sources, and our own tests). High that teaching matters more than the model (three data sets). Low on the exact size of the gains on our news: no study has our setting.

## 8. Gaps
- No paper with Indian English news, mostly single articles and pairwise F1.
- No measured gain found for stage ladders, title marks from headlines alone, or number conflicts in news grouping.
- TDT's agreement figures, the ACLED rule and FrameNet's licence could not be read.
- Penn Discourse, NewsEdits and update summaries: not read deeply.
- Nothing was downloaded except the papers. No experiment was run.
- `results/look104`, `news-clean2` and `news-clean3` were not opened. The numbers of look104 come from card C67; the event rule of the newest sets was read in the heading of its label program.

## Sources
[Nallapati 2004](https://ciir-publications.cs.umass.edu/pub/web/getpdf.php?id=499) · [Feng, Allan 2007](https://maroo.cs.umass.edu/pub/web/getpdf.php?id=705) · [Feng 2008, thesis](https://ciir-publications.cs.umass.edu/pub/web/getpdf.php?id=848) · [Yang 2002](https://www.cs.cmu.edu/~jgc/publication/Topic_Conditioned_Novelty_Detection_ACM_2002.pdf) · [Kumaran, Allan 2004](https://ciir-publications.cs.umass.edu/pub/web/getpdf.php?id=485) · [Piskorski 2018](https://aclanthology.org/W18-4309.pdf) · [ECB+ 2014](http://www.lrec-conf.org/proceedings/lrec2014/pdf/840_Paper.pdf) · [Vossen, Cybulska 2017](https://arxiv.org/abs/1704.04259) · [Gun Violence Corpus 2018](https://aclanthology.org/L18-1480.pdf) · [Bugert 2021](https://arxiv.org/abs/2011.12249) · [WEC 2021](https://arxiv.org/abs/2104.05022) · [Ahmed 2023](https://arxiv.org/abs/2305.05672) · [Meged 2020](https://arxiv.org/abs/2004.14979) · [Chirps 2017](https://aclanthology.org/S17-1019.pdf) · [Min 2024](https://arxiv.org/abs/2406.02148) · [Zhao 2023](https://aclanthology.org/2023.conll-1.38.pdf) · [RECB](https://par.nsf.gov/servlets/purl/10596625) · [FRECO 2025](https://aclanthology.org/2025.emnlp-main.1440.pdf) · [HLGD 2021](https://arxiv.org/abs/2105.05391) · [Eventist 2024](https://ceur-ws.org/Vol-3671/paper9.pdf) · [SemEval 2022 task 8](https://aclanthology.org/2022.semeval-1.155.pdf) · [its winner](https://arxiv.org/abs/2204.04844) · [Hanley 2025](https://aclanthology.org/2025.acl-long.124.pdf) · [RED 2016](https://aclanthology.org/W16-5706.pdf) · [HiEve 2014](http://www.lrec-conf.org/proceedings/lrec2014/pdf/1023_Paper.pdf) · [De Marneffe 2008](https://aclanthology.org/P08-1118.pdf) · [Russian task 2021](https://arxiv.org/abs/2105.00981) · [UA-RU News 2026](https://aclanthology.org/2026.findings-emnlp.104.pdf) · [Saravanakumar 2021](https://arxiv.org/abs/2101.11059) · [Slovene stories 2025](https://arxiv.org/abs/2508.08272) · [Alhindi 2020, news or opinion](https://www.cs.columbia.edu/~tariq/papers/2020COLING__Facts_vs__Opinion_in_Newspaper_Articles.pdf) · [German opinion articles 2025](https://aclanthology.org/2025.konvens-1.10.pdf) · [Lipton 2014](https://arxiv.org/abs/1402.1892) (through the first survey) · [Wikinews guide](https://en.wikinews.org/wiki/Wikinews:Content_guide) · [VerbNet](https://verbs.colorado.edu/verbnet) · [WordNet, Wikipedia](https://en.wikipedia.org/wiki/WordNet) · [model speeds](https://sbert.net/docs/sentence_transformer/pretrained_models.html) · [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) · [small inference model](https://huggingface.co/cross-encoder/nli-deberta-v3-xsmall) · snippets only: FrameNet sizes, GDELT repeats, Qwen3 speed
