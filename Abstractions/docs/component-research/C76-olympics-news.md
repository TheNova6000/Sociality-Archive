# C76. Our frozen system on news sorted by people: the Tokyo Olympics (EX33)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"run this on kaggle lets test our model if its actually good if we have doubt on label then lets change dataset so yea"*. No language model.

## Sources
OG2021: Novak and others 2502.06648 [passages]; Novak, PhD thesis, tables 5.8 to 5.12 [pages read]; survey [labelled-news](../../Abstractor/docs/surveys/labelled-news.md). Titles version, CC BY-NC-ND 4.0, CLARIN.SI 11356/1922: used for this test only, nothing of it passed on.

## What we learned and what it changes
| We learned | Change |
|---|---|
| Our labels follow a narrower rule than the owner's | labels by other people, whose rule is close to the owner's (one final, two views: one event) |
| EX28 (shooting news, labels by people): .499 against .495 | a second such test, 8 times larger |
| The best published score here is .340 with a network, all languages, settings chosen on the test data | our system also runs on all languages: the same task, so the scores may stand side by side |
| Pairs with headlines only want a higher cut (.27 instead of .22, debug mode) | shown as a described line, the claim stays with the frozen .22 |

## EX33, one run (`code/real_data/ex33.py`)
**Data:** English part (about 4,009 articles, 729 events) for the claim; all 10,940 articles for the ranking. **Titles only**, so three voices: letters, words, first sentences (= title). Rarity from the titles themselves, no labels.
**Frozen:** EQUAL, 48 hours, average link, cut .22. RECIPE, letters, 48 hours, .24. LIVE, the app's way: one by one, letters, .38, 72 hours.
**Described:** EQUAL with cut .27; EQUAL without time; same day; every article alone; best cut seen with the labels.
**Bar, fixed now:** EQUAL minus LIVE on the English part, F1 over pairs, 95% interval (events redrawn) above 0, **and** also without the largest event.
**Ranking line, no bar:** EQUAL on all languages beside the published .340 (.156 for the second method).
**Also shown:** clean cards, events whole, B-cubed.
**Predictions:** English: EQUAL .30 to .50, LIVE .20 to .40, bar passed 60%; all languages: EQUAL .15 to .30, above .340 in 15%.
**Pre-mortem:** titles alone name the athlete but not the event; articles of one sport on one day are alike; one event told over several days is cut by the fading; events across languages cannot be joined by letters.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| **EX33** (2026-12-25 11:24) | our frozen system on labels by people | **BAR PASSED: .448 against .372 for the live way** (+.076, +.017 to +.162; without the largest event +.111) | the equal mean is the proposal for the app |

## Result of EX33 (one run; `results/ex33/recount33.txt`; F1 counted a second time with scikit-learn: the same)
| English, 4,009 articles, 729 events | F1 | P | R | without the largest event | B-cubed | clean cards | events whole |
|---|---|---|---|---|---|---|---|
| **EQUAL, ours, frozen** | **.448** | .817 | .308 | .559 | .762 | 76% | 63% |
| recipe | .423 | .823 | .285 | .528 | .753 | 77% | 62% |
| EQUAL, cut .27 | .392 | .854 | .254 | .499 | .745 | 81% | 59% |
| **live app's way** | **.372** | .590 | .272 | .448 | .723 | 79% | 58% |
| no time | .364 | .453 | .305 | .432 | .676 | 49% | 64% |
| same day | .162 | .093 | .648 | .115 | .185 | 2% | 57% |

EQUAL minus LIVE **+.076 (+.017 to +.162)**, without the largest event **+.111 (+.055 to +.179)**. Best cut seen with the labels .08: .553.

| All nine languages, 10,940 articles: the published task | F1 pairs | B-cubed |
|---|---|---|
| WAC, network of 278 million numbers, titles and body, settings chosen on this data | **.340** | .587 |
| **ours, titles only, nothing chosen here** | **.204** | **.574** |
| MSC, titles and body, settings chosen on this data | .156 | .511 |
| ours, best cut seen with the labels (as theirs) | .355 (cut .08) | |

1. **First proof on labels by people that our system is better than the live app's way.** Two earlier clean tests were not passed (EX28, EX30).
2. It is careful: P .82, R .31. It leaves long events in pieces: ten events hold 76% of all true pairs; clean cards 76%.
3. Fading in time matters here: without it .364.
4. In the published task ours stands second of three with titles only. With the cut chosen on the data, as theirs was, it would be level (.355, .340); that number is described, not a result.
5. The lower absolute score (.448 against .723 on our used sets) comes from the data: titles only, one theme, large events.

*Limits:* one theme; titles only; the first sorting was made by a program and corrected by people; the live way is the app's rule run on these titles, not the app itself; B-cubed and F1 rank the same here. The number of the largest events weighs heavily, therefore both lines of the bar.
*Predictions:* EQUAL .30 to .50 right; LIVE .20 to .40 right; bar passed 60% right; all languages .15 to .30 right; above .340 no.
