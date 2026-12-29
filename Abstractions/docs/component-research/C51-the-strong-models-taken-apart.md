# C51. The strong news models, taken apart: what to borrow

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-24 21:34. Asked by the owner: how do the high-scoring models work, what were we trying to do, what is better and what is not. Read in passages, not whole papers; "notes" = the main project's `papers-dissected.md` and `deep-dive-miranda.md`. No new run.

## How they work
| System | How an article is seen | How it joins a story | Time | Trained on | Score (B-Cubed, their data) |
|---|---|---|---|---|---|
| Miranda 2018 [notes] | nine word vectors: title, body, names | nearest story by learned weights; a second model asks "is it new?" | nearness in time as a clue | 12,233 labelled articles | .924 |
| Staykovski 2019 [notes] | plain word counting | links in a window, then communities | window | settings only | .944 |
| Saravanakumar 2021 [2101.11059] | word counting **and** a language model that knows names, trained on event triples | as Miranda | time as a clue | the same labelled articles | .948 |
| USTORY 2023 [2304.04099] | sentence model; sentences that hold the story's current keywords weigh more | nearest story above a limit | recent words weigh more, 7-day window | no labels | .789, .810, .825 |
| SCStory 2023 [as reported in 2612.02360] | sentence model, trained on the stream itself every day | nearest story above a limit | 7-day window | no labels, needs a GPU | .872, .837, .844 |
| vmfstream, December 2026 [2612.02360] | sentence model (title and up to 49 sentences), adapted once on events of another year | probability for each story and for "new story" | old articles fade, half-life 48 h | events of another year | .899, .861, .877 |

## What carries the score
| Part | Evidence | Do we have it? |
|---|---|---|
| Word counting | Miranda data: words and time .917; language model and time .827; both .948 [2101.11059, table 1] | yes |
| Time | words alone .864, with time .917 [same] | yes: fading |
| Seeing the window together | Staykovski, Linger above Miranda [notes]; ours: -.114 without it (look86) | yes |
| **A language model beside the words** | +.030 on Miranda, only after training on event pairs; untrained beside the words it **lost** (.896 against .917) [same] | **no** |
| Whole article text | all the systems above read the body; ours: .654 against .499 (EX28) | partly |
| Many labelled events | "is it new?" .828 to .941 with 12,233 articles; no gain with our 128 cases [notes] | no |
| Large stories | our data without single articles and with one event a story: .69 becomes .95 [notes] | not our news |

## Where a language model alone fails or wins
- Fails: Miranda .690 without time. Tweets, English: word counting .701, sentence model .582; French .781 against .679 [2001.04139, 2020].
- Wins: story chains of HLGD, whole articles: sentence model .881, words .727 (V-measure; coarse stories, seven chains) [2309.06192].
- On **event pairs** inside a story, the task nearest to ours: transformers about .75, people about .90 [2105.05391, abstract].
- vmfstream's author: how finely news is cut into stories is a convention of the labellers, not a property of the news.

## Verdict
| Borrow | Why | Allowed now? |
|---|---|---|
| Whole article text | in all of them; our steadiest lead | yes; needs regular page reading on the server |
| Words **and** meaning **and** time, meaning as one more clue | the best design with labels | no: a neural network, not in version 1 |
| Recent words weigh more (USTORY) | cheap, countable; not tried by us | yes; small hope, wording ideas have ended at .67 |
| Do not borrow: one-by-one joining, daily training, a second "new?" model, swapping words for a language model | worse here (look86), needs a GPU, needs thousands of labels, loses in the tests above | |

**Prediction if the sentence model is ever allowed as a comparison:** alone level with or below the recipe (-.08 to +.05); as an added clue +.02 to +.08. It would be scored like look82 (three sets, one setting), with the same bar.
*Not known:* no paper read here has events as small as ours (1.3 articles) with a language model. Newer sentence models than those of 2020 and 2021 may do better.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
