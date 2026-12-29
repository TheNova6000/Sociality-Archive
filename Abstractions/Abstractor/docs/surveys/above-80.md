# What gets news grouping above .80 without neural networks? (2026-12-25)

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

**Question.** Which changes could lift our event score (F1 over pairs) from about .72 to .80 or .90, without neural networks?
**Answered means:** a ranked list the session can act on, and a frank yes or no on .80.

**How each source was read:** [full] = method and result parts of the paper itself. [passage] = the quoted table or section only. [abstract]. [snippet] = a search result. [ours] = our own files. [sum] = my own arithmetic.
Some PDF tables lose their row order when turned into text. I matched rows by the paper's own sentences. Where that was not possible I give no number.

## Short answer
1. **No system without a neural network was found that reaches .80 pairwise F1 on data like ours** (short text, most events with one article, all kinds of news). The famous .94 to .98 come from big stories with full text.
2. **The nearest comparison is headline pairs in HLGD:** our own count-based rule .671, best network of the paper .828, a person .900.
3. **.80 is possible but not likely** (my guess: about 1 in 10 on new news). **.90 is not realistic.**
4. The best chances: more own labels, a second rule that joins **groups**, and word vectors taught by **our own headline and body pairs** (free, no labels).

## 0. What .80 means in pairs [sum from ours]
SMALL + ladder: precision .709, recall .730, 645 true pairs. So about 471 right pairs, 193 wrong, 174 missed.

| To reach | What must change |
|---|---|
| .80 by fewer wrong pairs only | wrong pairs from 193 to 61 |
| .80 by more found pairs only | 88 of the 174 missed found, no new wrong pair |
| .80 by both | about 60 wrong pairs fewer **and** 48 more found |
| .90 | 82 pairs are found by none of 52 methods. If every other pair were found (563), only 43 wrong pairs would be allowed |

| Our own limits | Number | Reading |
|---|---|---|
| Best single cut per set, chosen by looking (SMALL + ladder) | .750, .809, .701, against .731, .787, .668 used | a perfect cut gives only about **+.02** |
| Range of a score on 645 pairs | about ± .045 | gains under .04 cannot be seen |
| Text removed from SMALL | .641 against .699 | text is the largest proven gain |

## 1. What systems without neural networks really reach
**Never compare across score names.** B-cubed gives credit for single articles (our live app has .889 B-cubed and .417 pairwise).

### Big stories, full text: easy
Data of Miranda 2018, English test part: 8,726 articles, 222 stories, about 39 articles each, about 520 words each.

| System | Pairwise F1 | B-cubed F1 | Read |
|---|---|---|---|
| Miranda 2018: nine TF-IDF vectors, time, two learned rules | 94.1 | 92.4 | [full] |
| the same with one cut instead of the learned "is it new?" rule | 82.8 | | [full] |
| Staykovski 2019: TF-IDF and Louvain, no learning | 98.1 | 94.4 | [full] |
| the same with learned logistic weights | 98.1 | 94.3 | [full] |
| Linger 2020: TF-IDF, batches, replay | 98.3 | 93.9 | [passage] |
| Santos 2022: sentence model | 96.5 | 92.4 | [passage] |
| Saravanakumar 2021: TF-IDF, time, network that knows names | not given | 94.8 | [full] |

**What made the difference:** full text, time, many articles per story, and seeing a whole window at once. Learned weights added nothing in Staykovski. The learned "is it new?" rule gave +11.3 pairwise F1, but had 12,233 training articles.

**The same systems tested by others** (USTORY 2023, no labels, table 2 [passage]), **B-cubed F1**:
| Data | Miranda | Staykovski | Story Forest | USTORY (network) |
|---|---|---|---|---|
| Newsfeed | .706 | .669 | .696 | .789 |
| WCEP18 | .694 | .697 | .673 | .810 |
| WCEP19 | .698 | .701 | .697 | .825 |

### Harder data, nearer to ours
| Data and system | Score | Value | Read |
|---|---|---|---|
| Russian news of 24 hours, pairs judged by five people (4 of 5 had to agree). TF-IDF with SVD, average link | pairwise F1 | .805 | [full] |
| the same, one learned **linear** layer on word vectors | pairwise F1 | .848 (plain word vectors .801) | [full] |
| the same, best without a language model (boosted trees on word and **network** sentence vectors, links, names) | pairwise F1 | .930 | [full] |
| the same, best network | pairwise F1 | .960 | [full] |
| **Dutch Google News headlines, one third in no group** (Wubben 2009): TF-IDF cosine | pairwise P .76, R .41 | F1 .53 [sum] | [passage] |
| the same, lone headlines left out | P .93, R .39 | F1 .55 [sum] | [passage] |
| HLGD, pairs inside one long story: our word rule (look82) | pairwise F1 | .671 | [ours] |
| Three event corpora, 5 rule sets, boosted trees on hand-made clues (Bugert 2021) | LEA F1 | .608, .398, .456 | [full] |
| 371 event sets on terror attacks (2026): TF-IDF | F1 per event set, best match | .10 | [passage] |

**Take care with the Russian .805:** about half of its pairs are true and doubtful pairs were thrown out. Ours has all pairs of all articles, nearly all false. So .805 there is much easier than .805 here.

**Our own check says the same** [ours]: our data without single articles .85, with one event per story .86, both .95, same method.

### Other names from the question
| Source | What it gives | Read |
|---|---|---|
| Story Forest 2018 | loose topics by keywords, then a trained pair rule inside: V-measure .962 against .710 for keywords only; own Chinese data. V-measure is high by nature when groups are many. Retested by others: .67 to .70 B-cubed | [full] |
| Event Registry (Rupnik 2016) | a trained rule decides whether two **groups** are one event (across languages): F1 .856 when both groups are large, **.649 when together under 20 articles** | [passage] |
| Kumaran, Allan 2005 (TDT) | names and topic words as separate clues: lower detection cost, significant | [passage] |
| Yang 2015, distance-dependent restaurant process, ECB+ | CoNLL F1 58.7; average of simple pair rule with chains 53.6 to 55; same head word 53.4 | [full; row order partly rebuilt] |
| Lee 2012, joins groups by a learned regression | CoNLL F1 for events 54.8 against 52.2 and 51.2 for rules | [full] |
| Upadhyay 2016, one simple baseline scored five ways | pairwise part of BLANC **.11** with all difficulties, **.53** in the usual kind setting | [full] |
| EMM NewsBrief | no comparable score found | not found |
| Mazoyer 2020, French tweets | TF-IDF beat all network vectors tested (best-matching F1); on tweets, simple one-by-one method | [passage] |

## 2. Learning the grouping when labels are few
| Source | What was learned | Gain over pair rules | Read |
|---|---|---|---|
| **Culotta 2007**, noun phrases | clues of the **whole group** (all, most, least alike pair; size) | B-cubed 62.4 to 69.2; with training on its own mistakes 72.5 to 79.3 | [full] |
| the same | training on own mistakes, pair clues only | 62.4 to 72.5 | [full] |
| Clark, Manning 2015 | joins groups using pair scores, easy ones first | CoNLL F1 +0.6 to +1.1 | [passage] |
| Clark, Manning 2016 (network) | easy-first order; learning to search | +0.15; +0.32 | [passage] |
| **Santos 2022**, news across languages | a last rule that **joins finished groups** | pairwise F1 93.8 to 97.2; B-cubed +0.9 | [full] |
| **Finley, Joachims 2005**, *news articles* | trains the grouping itself instead of pairs | **no significant difference on news**; clear gain on noun phrases | [full] |
| Yadav 2019, four data sets, **average link** | training that fits the linkage, against all pairs | pairwise F1: +11.8, -6.6, +1.1, -0.5 | [full] |
| Bugert 2021 | several corpora together | worse on each corpus, better on the average of all | [full] |
| Yang 2015 | | says why simple chains fail: "ineffective thresholding" and errors of the pair rule that cannot be undone | [full] |
| Draisbach 2019, duplicates | better grouping after the pair rule | small: best about 3%; "very limited" even for a perfect one within linked parts | [passage] |

**Reading.** The gain is real where pairs hang together through others, and small where one look at two items is enough. 57% of our missed pairs hang together through other articles, so ours is partly the first kind. But the gains above come from hundreds of labelled documents. This also explains look101: a rule trained on **all** pairs is trained on the wrong question. The useful examples are the **joins the method really considers**, right and wrong.

### The cut on a new day, without labels
- Lipton 2014 [abstract, passage]: if the rule gives honest chances, the best cut for F1 is **half of the best F1**. For .72 that is .36.
- For groups: for each cut, expected right pairs = sum of the chances of the joined pairs. Expected F1 = 2 x that sum / (joined pairs + sum of all chances). Take the cut where it is highest. No labels of that day are needed. *(The step to groups is ours. Inside a group the chances are not independent, so test it.)*
- **Limit:** a perfect cut is worth about +.02 for us (section 0). No paper with a measured gain on news was found.
- CSLS and local scaling were tried by the main project: no clear gain.

## 3. More training pairs without hand labels
| Source of pairs | Evidence | Catch |
|---|---|---|
| **Headline and body of the same article** (ours, free, thousands) | Russian task: one linear layer trained only on "does this headline belong to this text?" gave .801 to .848 pairwise F1, no event labels [full] | teaches topic and event together; needs the word counts we already have |
| Links between articles | HyperCoref 2021: 2.7 million pairs from links; models trained only on them were 4 points worse to 4 points better in CoNLL F1 than with hand labels [passage] | networks; links often point to **older** background news; only from pages we may read |
| Rules and paraphrases | Choubey, Huang 2021: collected pairs match hand labels on **other** kinds of news and add a few points when mixed in [abstract] | network, inside one document |
| Copied agency text | no measured gain found | easy pairs only. **Remove the copied part** before learning, or the rule learns what it already knows |
| Self-training | "barely improves" event extraction because of noise [snippet] | look90 fits: .644 against .642 |
| Asking for the **most useful** labels | active learning for duplicates: decision trees reach .96 to .99 F1 with 260 to 2,360 labels; plain linear rules stay at .61 to .72 on the two hard sets [passage] | clean product data; our test sets must stay **random**, only learning sets may be chosen |

### Public English sets (nothing was downloaded; each needs the owner's yes)
| Set | Size | Text | Licence | Use |
|---|---|---|---|---|
| [UCI News Aggregator](https://archive.ics.uci.edu/dataset/359/news+aggregator) | 422,937 headlines, March to August 2014, with story number, 28 MB zip | headlines, address, paper, time | **CC BY 4.0** [page summary] | largest and cleanest licence; labels made by a machine, four subjects only |
| [HLGD](https://github.com/tingofurro/headline_grouping) | 1,679 headlines, 20,056 pairs | headlines, dates | Apache-2.0 on the data card [snippet]; authors claim fair use [readme] | **already used in look82: +.007** |
| [Miranda](https://github.com/Priberam/news-clustering) | 12,233 + 8,726 English | full text | **code** BSD-3; for the articles no licence found | checks our recipe against papers; big stories |
| [WCEP](https://github.com/complementizer/wcep-mds-dataset) | 10,200 events | text | MIT for the repository [page summary] | noisy: of the added articles 52% on topic, 30% related, 18% wrong [full] |
| [Tokyo Olympics 2021](https://arxiv.org/abs/2502.06648) | 4,009 English articles, 729 groups; checked by people | public form: titles and addresses, **no body** | CC BY-NC-ND 4.0 (no changed copies) | small events with many near neighbours; sport only |
| UA-RU News (EMNLP Findings 2026) | English and 38 other languages | full text | not cleared up | strict event rule, much like ours |
| Indian English news grouped by event | none found | | | |

**Warning from two sides:** look82 (.580 with public headlines alone) and Bugert 2021 show that such rules travel badly. Use public sets for **word knowledge**, not for the final rule or the cut.

## 4. What explains the last step from .7 to .8?
| Kind of knowledge | Measured gain | Read |
|---|---|---|
| Names as separate clue | choosing the right story: 85.9 to 86.5% (Miranda); lower cost (Kumaran) | [full], [passage] |
| Network told which words are names | B-cubed 92.0 to 94.8 | [full] |
| **Aliases learned from the groups, then grouping again** (Gallé 2016, no network) | "consistent" gain for a careful setting, **shown only as a curve**; worse when too many names are joined | [full] |
| Shared partners of the event (who, to whom) | events +2.6 CoNLL F1 over rules (Lee 2012) | [full] |
| **Full slots**: action, place, time, people | **worse**: CoNLL 64 with words only, 60, 57, 50 with each slot added (Cybulska 2015); precision rises, recall falls | [full] |
| Time words in the text | removing them hurts on two of three corpora (Bugert 2021) | [passage] |
| Role words such as "Chief Minister = name" | no measured gain found | not found |

**Reading.** Exact slots are too brittle, as in our own look80. Aliases are cheap and explainable, but the evidence is thin. **No paper shows that they carry a system from .7 to .8.** What measurably makes that step is general knowledge of language: in HLGD from .67 (words) to .83 (network), in the Russian task from .81 to .94. In both the network had read huge amounts of text before.

## 5. Upper limits
| Who | Data | Score | Value | Read |
|---|---|---|---|---|
| One person against the joint view of five | HLGD | **pairwise F1** | **.900** (test), .884 (dev) | [full] |
| Annotators among themselves | HLGD | adjusted mutual information | .81 | [full] |
| Two of four people | ECB, events and names | CoNLL F1 | 73.6 | [full] |
| Two people | gun violence news; ECB+ | Cohen's kappa | .72; .68 | [passage] |
| Two people | UA-RU News | same clusters | over 90% | [passage] |
| **Our two readers, both AI** | fresh 563 | pairwise F1 | .964 | [ours] |
| Best network | HLGD | pairwise F1 | .828 | [full] |
| Large language models, group by group | terror events 2026 | F1 per event set | .35, improved to .63 | [passage] |
| Fixed network vectors with one cut | the same | the same | .59 | [passage] |
| Large language models | StreamBench 2026 | B-cubed F1 | about .77 to .92 | [passage] |

**Reading.** Expect **about .90** between two people. Our .964 is probably too kind: one kind of reader with one written rule judged twice. Even large models are not safely above .80 on hard event sets.

### One thing above my level: what is "one event"?
68 of the 118 hard pairs are "one happening, many voices" (a debate with ten speeches). Two published rules put these **apart**: the Russian task separates an event from a comment on it, and UA-RU News says "a reaction or opinion piece ... forms a separate cluster". Our rule puts them together. **The owner may choose, but only for new sets, before labelling.** Changing the old labels now would be moving the pass mark.

## 6. Ranked changes for this system
Gains are F1 over pairs on **new** news and are my estimates. They overlap and must not be added up. Start is about .68 to .71, since .720 was the best of seven on used data.

| # | Change | Expected | Effort | Risk | Needs | Tried before? |
|---|---|---|---|---|---|---|
| 1 | **More own labels, about 2,000 true pairs** from many days and other places than Telangana. Test days random; learning days may be picked where the method is unsure | +.01 to +.04, and the range shrinks from ± .045 to about ± .025 [sum] | high | AI labels share one blind spot: a person should check a sample | labelling; the owner's check | no. Learning failed on 128 cases, then worked a little on 645 |
| 2 | **Second rule that joins groups.** First a strict cut. Then a logistic rule for each pair of nearby groups: mean, highest and lowest chance, shared rare names, words of the whole group, hours, sizes. Learn from joins the method **really proposes** | 0 to +.04 | middle | few examples; one wrong join adds many wrong pairs. Finley 2005 found nothing on news | nothing new; better after 1 | partly: "second look", CLOSURE, look97. **Never a learned rule on groups** |
| 3 | **Headline-to-body map.** One matrix learned from our own archive so that a headline lands near its own body (scikit-learn: CCA or ridge regression on GloVe or SVD). Its likeness becomes one clue | 0 to +.03 | low to middle | may learn topic, not event, as GloVe did (.243 alone) | word counts of many articles, frozen before the test days; no labels | no. SVD, GloVe and look90 are near, but not taught by pairs |
| 4 | **Text for more articles**, saved in time | +.01 to +.03 | middle | two large papers refuse, and that is final | server reader, robots.txt | text yes (+.058 inside SMALL); wider cover no |
| 5 | **Cut for each day by expected F1** (section 2) | 0 to +.02, no more | low | needs honest chances; they were learned from pairs of other days | nothing | no. CSLS and local scaling yes |
| 6 | **Name and number table from the archive:** "Chief Minister X", short forms, party names; lakh and crore made equal, near numbers count as near | 0 to +.02 | middle | joining too many names hurts (Gallé); roles change over time | nothing; the owner can read the table | numbers and facts yes, no gain; **aliases and roles no** |
| 7 | **Free weak pairs:** copied agency text with the copied part hidden, links between articles | 0 to +.02 | middle | easy or old pairs | links must be saved by the reader | look90 near (+.002); links no |
| 8 | **Public word knowledge:** UCI headlines to teach the map of number 3 | 0 to +.02 | low | American news of 2014 | **the owner's yes to a download** | HLGD in look82: +.007 |

**Not worth more time** (evidence above and [ours]): other ways to form groups, Louvain, more word clues, full event slots, more mixtures on the three old sets.

**Order I recommend:** freeze SMALL + ladder and measure it on the new days as planned. Then 1. Then 3 and 5 (cheap, one plan). Then 2 as the main bet, on the new learning days. Fix each bar before the run.

**A side measurement worth asking for:** one small sentence model on the **learning** sets, never in version 1. It tells whether the gap is "knowledge of language". If it also ends near .72, the labels or the event rule are the limit, not the method.

## 7. Judgement: is .80 realistic without neural networks?
**Possible, not likely.** My guesses, not measurements:

| On new, blind-labelled news | Chance |
|---|---|
| .70 or more after changes 1 to 5 | about 60% |
| .75 or more | about 30% |
| **.80 or more** | **about 10%** |
| .90 | under 2%: that is what one person reaches against five on HLGD |

**Conditions for .80, all together:**
1. text for nearly all articles, not 60 to 80%;
2. about 2,000 or more true pairs to learn from;
3. a learned group rule that really works;
4. an event rule that keeps voices and comments apart, fixed **before** labelling new days.

**With a sentence model** .80 becomes more plausible, since networks gained .13 to .16 over word counts in the two nearest comparisons. That is a decision for the owner and breaks Rules.md for version 1.
**For the presentation:** ".42 for the live app, .62 for a simple recipe on clean news, about .7 for one small rule; word counting stops there, and here is why" is a strong and true result.

## 8. Gaps in this survey
- No study was found with our exact setting (Indian English, short text, mostly single articles, pairwise F1).
- EMM NewsBrief, GDELT, latent-tree methods and the restaurant process on news: not read deeply, or no fitting score.
- Yang and Carbonell, Allan, Bagga and Baldwin, Fellegi and Sunter: used only through later papers.
- Licences of the articles in the Miranda and UA-RU sets are open.

## Sources
[Miranda 2018](https://aclanthology.org/D18-1483/) · [Staykovski 2019](https://ceur-ws.org/Vol-2342/paper6.pdf) · [Linger 2020](https://arxiv.org/abs/2004.08123) · [Saravanakumar 2021](https://arxiv.org/abs/2101.11059) · [Santos 2022](https://arxiv.org/abs/2204.13418) · [USTORY 2023](https://arxiv.org/abs/2304.04099) · [Story Forest 2018](https://arxiv.org/abs/1803.00189) · [Event Registry 2016](https://arxiv.org/abs/1512.07046) · [Russian task 2021](https://arxiv.org/abs/2105.00981) · [Wubben 2009](https://aclanthology.org/W09-0621.pdf) · [HLGD 2021](https://arxiv.org/abs/2105.05391) · [Kumaran, Allan 2005](https://aclanthology.org/H05-1016.pdf) · [Lee 2012](https://aclanthology.org/D12-1045.pdf) · [Yang 2015](https://aclanthology.org/Q15-1037.pdf) · [Cybulska 2015](https://aclanthology.org/W15-0801.pdf) · [Upadhyay 2016](https://aclanthology.org/C16-1183.pdf) · [Bugert 2021](https://arxiv.org/abs/2011.12249) · [HyperCoref 2021](https://aclanthology.org/2021.emnlp-main.38.pdf) · [Choubey, Huang 2021](https://par.nsf.gov/servlets/purl/10314618) · [Gallé 2016](https://arxiv.org/abs/1607.05142) · [Culotta 2007](https://aclanthology.org/N07-1011/) · [Finley, Joachims 2005](https://www.cs.cornell.edu/people/tj/publications/finley_joachims_05a.pdf) · [Clark, Manning 2015](https://aclanthology.org/P15-1136.pdf) · [Clark, Manning 2016](https://arxiv.org/abs/1606.01323) · [Yadav 2019](https://arxiv.org/abs/1906.07859) · [Draisbach 2019](https://hpi.de/oldsite/fileadmin/user_upload/fachgebiete/naumann/publications/PDFs/2019_draisbach_transforming.pdf) · [Lipton 2014](https://arxiv.org/abs/1402.1892) · [Active learning 2020](https://arxiv.org/abs/2003.13114) · [Gun Violence Corpus 2018](https://aclanthology.org/L18-1480.pdf) · [Mazoyer 2020](https://aclanthology.org/2020.lrec-1.763.pdf) · [LLM event sets 2026](https://aclanthology.org/2026.findings-acl.4.pdf) · [StreamBench 2026](https://arxiv.org/abs/2603.19250) · [UA-RU News 2026](https://aclanthology.org/2026.findings-emnlp.104.pdf) · [WCEP 2020](https://arxiv.org/abs/2005.10070) · [Tokyo 2021 set](https://arxiv.org/abs/2502.06648) · self-training snippet: [2205.12490](https://arxiv.org/abs/2205.12490)
