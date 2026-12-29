# Future applications: abstraction everywhere, and an AI without a neural network

> **Guide.** *What:* Where the idea could go: other fields, and a language model without a neural network. *Use it when* you choose the next project or want the larger picture. *Watch out:* marks show what is proven, guessed or dreamed; nothing in sections 4.4 to 6 is built.

25 December 2026. The owner asked: *"lets think outside the box … how abstraction is everything in all domains … how we can use this to build ai like llms but non neural or more"*. Checked the same day by fresh AI reviewers in four rounds (claims, reasoning, two confirming passes); all real faults found were repaired, the last pass found none. The version before review is in `data/old/`.

**How to read the marks:** ✅ shown (by us or in a paper) · 🟡 a sensible guess, not tested · 💭 a dream · ❌ not there. How a source was read: [passages] = parts of the text, [abstract] = summary only, [own] = our own projects, [known] = a standard result, [search] = found in this session's searches, not in our surveys.

## 1. The idea in one minute
To abstract is to **forget on purpose**. "Dog" forgets the colour and the name. One operation, repeated, gives a ladder: Rex → dog → animal → living thing.

There are **two kinds of ladder**:

| Ladder | Question | What it forgets | News | Language | Where we stand |
|---|---|---|---|---|---|
| **is a kind of** (concept) | what is alike? | the differences between members | 30 reports → one message | *dog, cat* → animal word | ✅ news events (better than our first method on two clean tests) · 🟡 bundles: built, locked test not passed (.916 against .921 for "all one bundle") · 🟡 words: `abstract()` was never tried on 10,000 words |
| **is a part of** (chunk) | what belongs together in order? | the border inside: the parts count as one | accident → arrest → court: one matter | *New* + *York* → one unit | ❌ news: the 73-hour limit cuts matters apart (Hasina's return became 11 stories) · HBCL joins word pairs for its memory, ❌ not yet for prediction |

A theory from September 2026 joins concepts and chunks in one account: Trellis (Singaravadivelan and Langley, [arXiv 2609.30414](https://arxiv.org/abs/2609.30414)) [passages]. It has two linked trees, one grouping by content and one by surroundings; reading them as our two ladders is our interpretation. Without a neural network it learned small made-up grammars from 320 sentences, but only with the parse trees given, and it has not been tried on real text.

## 2. Is abstraction really everything?
**Nearly everywhere useful, but not a law of nature.** Evidence on both sides, from our surveys (`Abstractions/docs/survey-3-general.md`, `survey-10-problem-terms.md`) and this session's searches:

| For | Against |
|---|---|
| Simon 1962: complex systems tend to be built from nearly separate parts inside parts (survey 10) [known] | "Hierarchy" is used in several different senses in brain research alone ([Hilgetag and Goulas 2020](https://doi.org/10.1098/rstb.2019.0319)) [abstract, search] |
| Physics finds the variables that matter on a large scale by throwing detail away ([Koch-Janusz and Ringel 2017](https://arxiv.org/abs/1704.06279)) [abstract, search] | Without saying **what may be forgotten**, no level is the right one (ugly duckling theorem, survey 3) |
| Predicting well and compressing well are the same task ([Delétang et al. 2023](https://arxiv.org/abs/2309.10668)) [abstract, search] | Some real levels cannot be found from the data ([Peel and Schaub 2020](https://arxiv.org/abs/2009.07525), survey 3) [abstract] |
| Our machine found known groups in five kinds of data [own] | All ways of grouping form a lattice, not one tree (Yu, Mineyev and Varshney 2018, survey 3). And our tree depends on luck: on digits it stopped early in 2 of 12 seeds (card C90) [own] |

**A sentence that holds:** *"Abstraction is not everything, but nearly every field needs it, and few fields check each of their levels against chance. Ours does, but it does not say which level is wanted."*

## 3. Applications, field by field
What our library does that k-means or topic models do not: **it can say "there is nothing here"** (99 of 100 empty sets). Some statistical tests can too (gap statistic, SigClust).

The "who is there already" column is a first look, not a search of each field.

| Field | The ladder | What `abstract()` could do | Who is there already | |
|---|---|---|---|---|
| **News** | matter → event → message → detail | events, messages, timelines | large news sites, trained models | ✅ events · 🟡 bundles (locked test not passed) · 🟡 stories over weeks (card C89). By the archive's own method (`events.py`, `pieces.py`), not by `abstract()` |
| **Medicine** | disease → subtype → patient | test whether a "subtype" is only luck | studies test whether subtypes repeat in other hospitals (survey 9) | 🟡 needs experts and data rights |
| **Biology** | family → species → variety | same depth in every branch | GTDB does this for bacteria | 🟡 |
| **Software** | system → module → function | find repeated code and name it once | DreamCoder, babble, Stitch | 🟡 |
| **Education** | subject → topic → skill → mistake | group wrong answers by the misunderstanding behind them | not searched properly | 🟡 good student project |
| **Complaints, support, law** | theme → problem → case | for example, 10,000 complaints → a few real problems | topic models, which always return topics, even from noise | 🟡 near to what we have |
| **Security and machines** | system → behaviour → event | normal groups, and what fits none | a large field | 🟡 |
| **Science papers** | field → question → claim → evidence | who supports or contradicts a claim | citation tools | 🟡 like our bundles |
| **Looking inside neural networks** | concept → finer concept | check whether a found "feature" ladder is real or luck | concepts form ladders inside LLMs ([Park et al. 2024](https://arxiv.org/abs/2406.01506)), and the usual tools tear them apart ([Chanin et al. 2024](https://arxiv.org/abs/2409.14507)) [abstract, search] | 🟡 the largest research opening |
| **Memory for AI agents** | life → project → day → moment | keep the summary, forget the detail slowly | RAPTOR and GraphRAG build such trees, with an LLM writing the summaries [abstract, search] | 🟡 joins Bay's lab |
| **Planning, robots** | goal → plan → step → movement | group situations that need the same action | a large field | 💭 |
| **Mathematics** | theory → theorem → step | find lemmas used again and again | library learning | 💭 |

## 4. An AI like an LLM, without a neural network
### 4.1 You already have the first floor
Your project **HBCL** is a language model without a neural network [own, `Perplexity-Ledger.md`, `Navigated-Evolution.md`]. Perplexity on the Penn Treebank test, lower is better:

| Model | Neural? | Perplexity |
|---|---|---|
| 5-gram (counting) | no | 141.76 |
| Best non-neural blend in Mikolov et al. 2011 | no | 108.7 |
| Recurrent networks combined, 2011 | yes | 101.0 |
| HBCL, frozen system (turn 35) | no | 95.22 |
| **HBCL, served model (with adaptation, an evidence gate, knowledge and a grammar layer; the grammar layer uses tag counts from outside treebanks)** | **no** | **89.46** |
| Good recurrent networks, about 2017 | yes | about 58, from summaries, not checked |

**Not a fair ranking:** the test set was scored many times on the way, one seed each. What carries over: the frozen system's whole step on top of its mixing node was tried once, with no dial changed, on a second text and kept its gain (15.9% there against 16.1% on PTB).

### 4.2 What others have reached
| System | What it shows | What it does not |
|---|---|---|
| **OLIFANT** ([arXiv 2510.22317](https://arxiv.org/abs/2510.22317)) [passages] | Remembers examples, no network, ordinary processors. Gets steadily better with more text; **an extrapolation** of its curve suggests it could reach GPT-2 of 2019. The authors estimate about 1,000 times less CO2 in training | Sees only 4 tokens back; large models need about 256 GB of memory; one run each |
| **Infini-gram** ([arXiv 2401.17377](https://arxiv.org/abs/2401.17377)) [passages] | Pure counting over 360 billion tokens names the next token in **47%** of cases; short n-grams 29%. (The full index holds 5 trillion tokens) | Good at finishing words, phrases and names; not very good at recalling facts (sec. 4.1 of v4; its appendix reports it doing well on fact probes such as LAMA). When **writing** it makes odd mistakes, even mixed with a network |
| **Nguyen, Google DeepMind** ([arXiv 2407.12034](https://arxiv.org/abs/2407.12034)) [passages] | For 68 to 79% of a transformer's top predictions, **some** simple counting rule gives the same word | The rule is picked **afterwards**, looking at the answer. Which rule to use is the hard part. It describes, it does not explain |
| **Cobweb/4L** ([arXiv 2409.12440](https://arxiv.org/abs/2409.12440)) [passages] | A **tree of concepts** fills gaps in sentences: 38%, against 34% for word2vec (CBOW) and 31% for BERT (guessing 20%), on Sherlock Holmes stories | One test, one run; Cobweb and CBOW saw a third of the stories, BERT all of them, which is still very little text for BERT |
| **Backoff hierarchical class n-grams** (Zitouni and others, 2002 to 2007, [Eurospeech 2003](https://www.isca-archive.org/eurospeech_2003/zitouni03_eurospeech.html)) [abstract, search] | **Our "climb the class ladder when evidence is thin" already exists.** Gains mostly on unseen word combinations | Speech recognition; not tested with a cache, topics and neighbours like HBCL's |

### 4.3 What this tells us
1. **Counting carries surprisingly far.** Most next words are easy.
2. **The missing part is the choice:** which part of the past matters now? Transformers learn this with attention. In HBCL the gains here came from the cache, the neighbours' votes and the passage votes, not from the Bayesian mixing node, which only matched a fixed blend (`Perplexity-Ledger.md`, `Research-Map.md`) [own].
3. **Classes help** when the exact words were never seen. In HBCL the class expert, replacing the back-off inside a blend, gave −9.87, the largest single step after the baseline [own].
4. **What was already tried in HBCL** (`p25_many_groupings`) [own]: letting several groupings vote at once in the neighbours' vote: the best set, three groupings, gave 0.06%, under its keep mark of 0.1%; six and nine were worse. *"More groupings do not add information; they add up the same information."* The extra groupings were k-means groups; **Brown classes of other sizes were not tested** (its own "not tested here"), and nothing in HBCL climbs the Brown tree inside the class expert (our reading of its records). HBCL's Improvement Plan step 3 (more than one class size) is still open.
5. **HBCL's own lesson:** gains came from new information, not from rearranging the same (Improvement Plan, pattern 1). An 8-gram gave only −0.46 and skip patterns "the same information, rearranged". **So chunks in prediction will probably add little**: an 8-gram already sees most fixed pairs.

### 4.4 The design: a ladder language model 💭
```
 text ──► 1 CHUNKS     New+York → one unit                  part-of ladder  (HBCL has it for memory)
      ──► 2 CONCEPTS   doctor → medical person → person      is-a ladder     (Brown tree, or abstract())
      ──► 3 MEMORY     now / this text / for good            Bay's lab       (slow forgetting)
      ──► 4 PREDICT    mix every rung; climb when evidence is thin   HBCL + Zitouni's backoff
      ──► 5 PLAN       topic → message → sentence → word     ladder downwards (a dream)
```
*Which tree gives the rungs:* for words, Brown's merge tree, because `abstract()` was built for hundreds of things and became worse in texts when it started anew inside small groups (card C90). The luck test could then decide which rungs are kept.

*Step 5* is the boldest part and has nothing behind it yet: an LLM writes word after word; a ladder could be walked downwards, first the matter, then the message, then the sentence.

### 4.5 What it could be good at, and what not
| Could be better (all 🟡, untested) | Will very likely stay worse |
|---|---|
| **trace a prediction** to the counts behind it, *if* a view is built for that; today mass is spread over many parts | fluent, free text (HBCL: greedy writing loops) |
| **add or remove counts without training anew**; whether that adds or removes a "fact" is untested, since classes and weights would also need refitting | reasoning over many steps |
| **say "I do not know"**, *if* an evidence threshold is defined; a backoff model always gives some probability | following any instruction |
| runs without a graphics card | rare combinations of ideas, knowledge of the whole world |

**It will not be a second ChatGPT.** A realistic aim: a small assistant for one field that shows where its answers come from. Bay's lab already tries this for physics questions. Like all of this section, it belongs to HBCL and Bay's lab; **nothing of it enters Sociality** (no language model there).

## 5. Outside the box 💭
Dreams. Each has a smallest test, so that it can fail.

| Idea | Smallest test |
|---|---|
| **A map of ignorance.** Where does the ladder have a gap that its neighbours fill? | Hide one group of animals. Does the tree show the hole? |
| **Analogy as the same shape in two trees.** Atom and solar system | Two trees of known pairs; does matching by shape beat chance? |
| **A compressor as a judge.** The right ladder is the one that makes the data shortest | Choose the cut by description length instead of luck copies |
| **Two ladders argue.** One from words, one from time; trust only what both find | Agreement of both against people's labels |
| **Curiosity.** Ask for exactly the example that would settle a doubtful split | How many labels does it need, against random questions? |
| **An archive of beliefs.** Not only what happened, but what was believed on which day | 20 finished stories where a number was later corrected |

## 6. Possible first steps: a proposal for the owner
**Nothing here starts without the owner's yes.** HBCL and Bay's lab stay read only until then. The order of the next phase stays as in `Phase-1-closed.md` section 5 (Bay's lab first) unless the owner changes it. Runs go to Kaggle, not the laptop.

**Rules for steps A and B** (language model), written before any score: settings are chosen on PTB validation; test is read **once**; a gain counts only if it is **at least 0.1%** (HBCL's own keep mark) with a 95% interval above zero, **and** the same frozen settings help on the WikiText-2 slice (as in HBCL p35). Each step has its control **inside** it: the real gain must be at least twice the control's, with the intervals apart.

| | Step | Compared with | Control | Expectation | Costs |
|---|---|---|---|---|---|
| A | **Class ladder by evidence** (Zitouni's backoff along Brown's merge tree) inside HBCL's class expert | the served model with its 100 flat Brown classes | a random tree of the same shape | small; the method is known, the question is whether it adds on top of HBCL's cache, topics and neighbours | coarser rungs come free from the merge tree; finer ones need the cost table of HBCL's Improvement Plan step 3 first |
| B | **Chunks in prediction** (HBCL's entity pairs predicted as one unit) | the served model, which uses entity units in memory only | random pairs of the same count | probably little (point 5 above) | **score per original word**, so fewer tokens cannot fake a gain |
| — | **Plan before writing** (section 4.4 step 5) | not ready to test: readers, number and margin undefined; the owner does not judge news, AI readers would have to be called AI | | 💭 | |

**Slow forgetting for stories** is not in this table: it is already step 2 of `Phase-1-closed.md` section 5 (Sociality, not HBCL), and its plan is written there and in card C89. Its plan must still name, before any score: the control (shuffled times), the score, who labels (the owner does not judge news; AI labels are called AI), that look88 already saw it level on our news and better on other news, and the wait for 14+ days of news.

**Why A before B:** A is a known method with a clear open question; B rearranges what an 8-gram already sees.

*History:* the first version put a class ladder first and called it untried; the second put chunks first and called p25 a test of class ladders. Both were wrong. The review found it.

## 7. For the viva
> "My project turns a pile of things into a ladder of groups and checks each step against chance. The same idea appears in physics, biology and language. In a second project I have a language model without a neural network. My next question is whether a ladder of word classes, a known method, still helps it on top of everything else. I expect a small gain. Because it is built from counts, a prediction could in principle be traced to what it counted, but I have not built that view yet."

**If they ask "Why not just use a neural network?"** *"Three reasons. The archive must show its reasons. As research, I want to know how far counting goes. And it runs on a laptop. For quality alone a trained network wins; my event tests on public sets showed that too."*

## 8. What was not checked
- 16 searches for the first version and a few more during the review, in one sitting, not a complete survey. Newer non-neural language models may be missing.
- Most papers in sections 2, 3 and 5 were read as abstracts only.
- The "who is there already" column is a first look.
- Nothing in sections 4.4, 4.5, 5 and 6 has been built or tested.
