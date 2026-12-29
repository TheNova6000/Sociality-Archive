# C77. The last test: our model on the Miranda news stream (EX34)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"dude lets just test on miranda news stream lets test last time"*. No language model, no new idea: only our system and the live app's way.

## Sources
Miranda 1809.00540 (English test part: F1 over pairs .941, weights learned on their training part); Novak's thesis (WAC .922, not taught, all languages); card C73 (the data, its copy and terms); C76 (EX33).

## What we learned and what it changes
| We learned | Change |
|---|---|
| EX33: frozen .448 against .372 on small events with titles only | large stories, with whole texts |
| Trial of EX31, on the earliest quarter: stories last weeks, every arm wants a lower cut than .12 and no fading | the frozen system is made for events of a day and will cut these stories. So two questions: frozen, and with cut and fading learned on the first half |
| Miranda's score comes from a system taught on half of the data | learning on our first half is the fair counterpart |
| A few huge stories rule the pairs | every claim also without the largest story |

## EX34, one real run (`code/real_data/ex34.py`), after a trial on the first half only
**Split** as in card C73: stories that begin in the first half of the articles are for learning, later ones for the test, read once. The test part is unread.
| Arm | What |
|---|---|
| FROZEN | equal mean of letters, words, first sentences, text; 48 hours; cut .22 |
| LIVE | the app's way: one by one, letters, .38, 72 hours |
| **TUNED** | the equal mean; fading (24, 48, 96, 192, 384 hours, none) and cut (.02 to .70) chosen on the first half |
| **LIVE TUNED** | the app's way; cut (.02 to .70) and open time of an event (72, 168, 336, 720 hours, none) chosen on the first half |
| described | recipe; every article alone; same day; best cut seen with the labels |
**Bars, fixed now**, each with a 97.5% interval (stories redrawn) above 0, for all stories **and** without the largest: **A** FROZEN minus LIVE; **B** TUNED minus LIVE TUNED.
**Beside the published .941:** only as orientation. Our copy has 16,136 articles and no mark for their test part (8,726), and our split differs.
**Predictions:** FROZEN .20 to .50; TUNED .55 to .85; LIVE TUNED .45 to .75; A passed 50%, B 60%; .941 reached 2%.
**Pre-mortem:** one huge story decides; the cut of the first half does not carry over; copies of agency texts make everything easy; old news in American English.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| **EX34** (2026-12-25 12:00) | our model on large stories | **A not passed** (.512 against .534), **B passed** narrowly (.505 against .480) | no claim for large stories as it is |

## Result of EX34 (one run after a trial; `results/ex34/recount34.txt`; F1 counted a second time with scikit-learn: the same)
| Test part: 8,065 articles, 360 stories | F1 | P | R | without the largest story | B-cubed | clean cards | stories whole |
|---|---|---|---|---|---|---|---|
| **LIVE, the app's way as it is** | **.534** | .507 | .565 | .582 | .695 | 90% | 15% |
| FROZEN, ours as it is | .512 | .528 | .497 | .566 | .687 | 90% | 20% |
| **TUNED, ours, settings from the first half** | **.505** | .344 | .953 | .570 | **.856** | 87% | **54%** |
| LIVE TUNED | .480 | .326 | .909 | .536 | .830 | 89% | 37% |
| recipe | .497 | .530 | .468 | .550 | .658 | 90% | 17% |

**A, as they are: -.022 (-.085 to +.036), NOT PASSED.** **B, both adjusted: +.026 (+.003 to +.082), without the largest story +.034 (+.003 to +.092), PASSED,** narrowly. Best cut seen with the labels .14: .572.

1. **On large stories our system as it is has no advantage over the live app's way.** Adjusted on the same news it is a little better.
2. Adjusting did not carry over: .808 on the first half, .505 on the second, with 95% of the true pairs found and only 34% of the joined pairs right. Most of the wrong pairs lie in very few giant groups of stories joined to each other (`results/ex34/look.txt`); 87% of the groups are clean.
3. By B-cubed, which counts articles and not pairs, the adjusted system has .856. The two measures disagree here as they did in the trial.
4. The published .941 is far away. It was reached with weights and a new-story rule taught on their training part, and on another cut of the data; no exact ranking.

*Limits:* stories of weeks, not events of a day; news of 2014; a copy of the data by other authors; the live way is the rule run on these articles, not the app.
*Predictions:* FROZEN .20 to .50 just over; TUNED .55 to .85 **wrong (.505)**; LIVE TUNED .45 to .75 right; A 50% not passed; B 60% passed; .941 no.
