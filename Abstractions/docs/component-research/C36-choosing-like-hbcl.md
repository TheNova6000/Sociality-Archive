# C36. How HBCL and Bay's lab choose between many methods (component 1, the judge)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Written 2026-12-23 14:05. **The owner's idea:** both systems hold many parallel methods and win by choosing well; take that part here. C30 took HBCL's tree sum and left the choosing for "later"; this card is that part. **Nothing built.** Both labs are in `Year 2/Term 1/Hiearchical Bayesian Context Latice-research` (read-only).

## 1. How the two systems choose, and what each choice was worth
| Way of choosing | Where | Measured there | Read |
|---|---|---|---|
| **Compare the candidates of one question with each other** (a softmax over them) instead of judging each one alone as right or wrong | Bay's lab, e006 phase 4d | gain 25.1% to 40.5%. Several cues changed at the same time, and it missed its own bar (right answer first 14.4%, bar 30%) | [passages] |
| **Evidence gate:** each expert's trust depends on how much evidence it has here; back off to coarser experts where evidence is thin | HBCL, `knowledge/gate.py`, p41 | PTB test 92.06 to 90.57 (1.6% better, interval 1.5 to 1.8) | [code, results] |
| **Calibrated gate:** a separate small model answers "is the top pick right?" from the top score, its margin, the number of candidates and the route | Bay's lab, e024; phase G | right when it answers: 21% to 74%, but it answers 135 times instead of 741 | [passages] |
| **Neighbours vote for the kind of word, not the word** | HBCL, p22 | 109.99 to 107.71 (2.07%) | [results] |
| **Two different views together;** more than two add nothing | HBCL, p23, p25 | 107.35 to 106.86; a third view 0.06% | [results] |
| **Take away what is always likely** (MMI): score given the question minus score in general | Bay's lab, e010 | right reply of 10: 14.3% to 20.0%; stock replies fall | [results] |
| **Two systems:** one restricts, one overrides, the second only where its facts are definite | HBCL, p43, p48 | +0.17 points, below its bar | [results] |
| Value of an expert = the loss when it is removed, not its own score | HBCL, `System-Workings.md` | the worst expert alone (context cache, 5,852) was the most costly to remove | [passages] |

Did not help there: a gate on low scores (p20), a fitted space for neighbours (p28), more copies of one view (p25), one fixed formula for trust by nearness (turn 21).

## 2. What our judge does today
One forest gives **each answer alone** a predicted AR; the highest wins. It has ranks inside the set as inputs, but it is never trained on "which of these two is better?". No comparing judge appears in our records before today.

**The same mistake in both places:** "one group" is our stock reply ("I don't know" in the chat): safe everywhere, and our largest error (62.0 of 157.8 AR lost in EX14).

## 3. The same component in other fields
| Source | Result | Read |
|---|---|---|
| Kotthoff 2013, arXiv 1311.4319, ten ways to rank algorithms, 4 data sets | approaches looking at algorithms alone do worse than those looking at pairs or the whole list. Exception: regression **on the rank** does well. Predicting the plain run time was among the worst. Differences over all approaches together not significant | [passages] |
| HARRIS 2022, arXiv 2210.17341, forests with a mixed loss | an exact score is not needed for a right choice. Best on 4 of 9 scenarios, average rank 2.11 against 2.33 (regression forest) and 2.00 (SATzilla'11), with its settings chosen in hindsight: **no clear win** | [passages] |
| Wegmeth 2024, arXiv 2409.05461 | predicting ranks instead of scores raised the median Spearman by .124 | [abstract] |
| ClustRecNet, arXiv 2509.25289 | the choice of clustering method learned from 34,000 made-up sets, with a neural network | [abstract] |
| Default with a learned switch: SATzilla 1111.2249; 2611.15263; Tanabe 2109.08377 | common practice; beating the best single method depends on the list and the validation | [abstract] |

## 4. Candidates for us, in order
1. **Compare in pairs.** The present judge makes a shortlist; a second forest sees two answers of the same set and predicts the difference in AR; most wins is picked. It must learn from shortlists made by a judge that had not seen that family (HBCL p49: scored on its own counting data, the trust went to 1).
2. **Calibrated "is this pick right?"** on the comparison's own evidence; if not sure, fall back (to the consensus answer or HDBSCAN).
3. **Evidence gate for families of methods:** trust in density, compact and model answers by points per feature and by agreement between families. The forest has these inputs already, so the gain may be small.
4. **Similar data sets vote for the kind of answer** (compact, dense, linked, one), not for the exact answer.
5. **Remove-one table** of our answer families: what does the list lose without each?

## 5. The simple margin is out (`code/ex/look50.py`, idea I50; explains, claims nothing)
Start from HDBSCAN 1% and replace it only when the judge is surer by a margin. EX14's made-up sets, six families left out, 900 sets, small copies: margin 0 .759; .05 and .10 .760; .20 .757; .30 .736; always HDBSCAN .584. A perfect choice between the two: .817. Where HDBSCAN was better by .1 or more (130 sets) the judge gave its own pick .65 and HDBSCAN .40: **confidently wrong**, so a margin cannot see it.

## 6. The comparing judge, first look (`code/ex/look51.py`; explains, claims nothing)
*Done, written 14:20.* EX14's made-up sets, six families left out in turn (900 sets), two seeds, small forests (40 trees, a third of the training sets). Mean AR:

| | All | rings | curves | boxes | scene | warp | gauss |
|---|---|---|---|---|---|---|---|
| A. each answer alone (ours) | .768 | .538 | .656 | .856 | .851 | .792 | .915 |
| B. aim at the loss against the best | .757 | .534 | .665 | .819 | .815 | .783 | .923 |
| C. compare in pairs (Bay's shape) | .778 | .592 | .691 | .820 | .838 | .806 | .920 |
| best of the 12, with labels | .855 | .662 | .777 | .978 | .910 | .838 | .967 |
| best of all, with labels | .933 | .750 | .952 | .992 | .996 | .932 | .976 |

- **Pairs: +.010 (95% -.0001 to +.019): leaning the right way, not shown.** Better on rings, curves, warp; worse on boxes (-.036) and scene.
- **B is worse:** -.011 (-.020 to -.003). Out.
- **The short list is a second problem.** Cutting to 12 already loses .078 even with a perfect choice after it; the pairs step cannot win that back. The 12 best by our judge are probably near copies of each other (*guess, not checked*). A longer or more mixed list comes first.

## 6a. The short list, 14:58 (`code/ex/look52.py`; EX14's made-up sets, seed 0, small forest; explains, claims nothing)
Best answer in the list, picked with the labels, mean AR over six left-out families:

| List | 12 answers | 24 answers |
|---|---|---|
| the best by our judge | .856 | .877 |
| at most 2 per number of groups | .858 | .880 |
| at most 1 per number of groups | .868 | **.908** |
| **at most 2 per kind of method** | **.876** | **.907** |
| all answers | .933 | |

- **The guess of section 6 was half right.** The 12 best hold many different numbers of groups (median 9) but only 4 kinds of method (median): alike in method, not in number.
- **For step 3: 24 answers, at most 2 per kind of method.** It loses .026 instead of .077. The list was chosen on EX14's sets, so it must be shown again on fresh ones.
- A longer list is also harder to choose from; a better list is not yet a better score.

## 6b. Two more measures for the short list (second report, 2026-12-23 14:08)
- **Repeatability** (CARVE, arXiv 2606.00327, [passages]): group two random parts of the data, compare where they overlap. Made-up rings: AR .97 to 1.00 against .65 to .72 for silhouette; round clouds: no gain. Slow, so only for the short list.
- **Silhouette after weighting the columns** (FIR, arXiv 2503.00379, [passages]): helps when columns are useless, otherwise little.

**Recipes read and code written, 15:21 (`code/ex/choosing.py`; no experiment opened):**
- **CARVE** [passages: algorithms 1 and 2, default table]: two random parts of 61.8% each, 100 rounds, AR where they overlap; they take the largest number of groups within one standard error of the best. **Ours differs, to save time:** each part (at most 1,000 points) is compared with the answer on the whole data, 4 rounds, and all methods are run again on it, so every answer gets a mark, not only a short list. The judge gets the mean; no rule for the number.
- **FIR** [passages: formula 11, algorithm 3]: a column is multiplied by 1 / its squared spread inside the groups. The paper suggests doing it twice; as we read its algorithm the second round, done on the result of the first, cancels it exactly (our self-check found it, then the algebra: 1/(a x a x D) x a = 1/(a x D) = 1). **Ours: once.** Its authors say it suits k-means-like groups; so it may mislead on rings.
- Trap: a very coarse answer repeats easily (two far groups), so repeatability alone favours few groups. The judge must weigh it against the rest.

**First look, 15:34** (54 practice sets with several groups, 4 to 8 per kind, design seed 7777; one measure alone picks; no intervals; explains, claims nothing). Mean AR of the pick, best possible .841:

| Pick by | All | rings | curves | boxes | gauss | bent | overlap | long | skewed | steps |
|---|---|---|---|---|---|---|---|---|---|---|
| silhouette | .221 | .17 | .20 | .67 | .95 | .22 | .06 | .00 | .00 | .03 |
| path silhouette | .188 | .37 | .68 | .50 | .07 | .00 | .00 | .00 | .00 | .01 |
| **repeatability** | **.448** | .60 | .62 | .43 | .39 | .78 | .27 | .47 | .20 | .26 |
| weighted silhouette | .265 | .11 | .55 | .44 | .60 | .49 | .05 | .26 | .01 | .07 |
| repeatability + weighted | .380 | .16 | .56 | .44 | .71 | .74 | .23 | .41 | .08 | .29 |

- **Repeatability is the best single measure here by far**, and the only one of these that works a little on every kind. Silhouette stays best on round clouds and boxes. Same direction as CARVE's paper.
- What it adds to the learned judge, which already weighs about 65 measures, is **not known**: that is the experiment.
- Weighted silhouette is only a little better than the plain one.
- **Cost:** repeatability 5.8 s per set, as much as everything now (6.0 s); weighted silhouette 1.7 s. So step 3 doubles the measuring time.

**The experiment's program, 15:35 (`code/ex/ex17.py`, counting in `recount17.py`; no plan yet, it waits for EX16's verdict):** the sets of EX15 and EX16 are made again from their numbers and only the new measures are computed. So the old and the new judge see the same sets and answers, and only the measures differ. The comparison in pairs is left out: it did not show a gain and costs three more trainings per judge.

**Trial, 15:39:** 45 stand-ins from start to end, no errors, recount agrees. **Rebuilding works:** for 30 of EX14's sets, measured on Kaggle, the laptop made the same list of answers with the same numbers of groups (0 missing, 0 moved). Its scores (+.002, interval -.036 to +.043) say nothing with 45 sets. Time 7 s per set on the laptop: about 2,500 sets need roughly 3 to 4 hours on Kaggle, and some 32 judges 1.5 to 2 hours: **4.5 to 6 hours**, a night run.

**Where the base judge loses on the 32 sets (16:57, from EX15's result; the right answers were in the list):** AR lost against the best answer 7.2 in total.
| Sets | What happens | Lost |
|---|---|---|
| ring, ring_noisy, ring_outliers, target, atom | rings cut into 12 to 53 pieces, AR about .58; HDBSCAN solves all five | 2.1 |
| engytime, x2 | too few groups (one instead of two; two instead of three or four) | 1.5 |
| graph, mk2, mk4, parabolic | cut too fine | 2.2 |

If only the five ring sets were right, the mean on the 32 sets would go from 0.740 to 0.805 (HDBSCAN .775). *This explains; no setting is chosen from it.*

**Do the measures of agreement between methods mislead the judge? No (17:27, `code/ex/look55.py`, on EX15's table after its result; explains, claims nothing).**
- *The suspicion:* on 52 made-up rings and curves that were cut too fine (21.5 AR lost), the right answer had less agreement with the other methods than the chosen one in 96 to 98% of cases, while dunn, the tree gap and the dip at the borders favoured the right one in 88 to 92%. But these cases were picked because the judge was wrong, so that alone proves nothing.
- *The test:* small copies of the judge (a third of the practice sets, 40 trees, two forest seeds), each family left out, with and without all agreement measures.

| Family (150 sets) | All measures | Without agreement | Difference (95%) |
|---|---|---|---|
| rings | .549 | .507 | -.042 (-.082 to -.002) |
| curves | .652 | .611 | -.041 (-.083 to +.002) |
| gauss | .914 | .892 | -.023 (-.045 to -.005) |
| boxes | .844 | .825 | -.018 (-.050 to +.010) |
| dense | .902 | .915 | +.012 (.000 to +.024) |

- **Taking agreement out makes rings worse, so it stays.** Idea closed. The other five families were not run (time limit).

**Does repeatability see the cut rings? Half of them (17:44, `code/ex/look56.py`; 30 made-up rings and curves of EX14, seed 8801, that its judge cut too fine; EX17 never uses these sets; explains, claims nothing).**

| Parts of the data | Right answer repeats (AR) | Picked answer | Right one higher | Repeats at .98 or more: right, picked |
|---|---|---|---|---|
| .618 of the points (as built) | .77 (.66 to .87) | .75 (.71 to .78) | .63 (.47 to .80) | 15, 0 of 30 |
| .8 of the points | .85 (.76 to .94) | .83 (.79 to .87) | .70 (.53 to .87) | 20, 2 of 30 |

- **On average no difference, but a clear pattern:** the right answer repeats almost perfectly in half the cases, the wrong pick never does. In the other cases the right answer often falls apart. A forest can use "almost perfect"; one rule "take the highest" cannot.
- A likely reason, not shown: with fewer points a thin shape gets gaps, so methods that follow density lose it. Bigger parts may help, but .70 against .63 is within luck.
- *Tilt:* where several answers were right, the best repeating one was taken, which favours "right" a little.
- Weighted silhouette: right one higher in .57 (.40 to .73), no better than a coin here.
- **EX17 stays as built (.618).** Parts of .8 are the first thing to try if it falls short on rings.

**Noise instead of removing points (18:02).** Mourer et al., arXiv 2006.08530 [passages]: with enough points, resampling is stable for trivial reasons; a little noise on every point makes the borders of too many groups wobble. Tested by them on 73 sets with k-means, Ward and mixtures; best overall with their full criterion, weaker with Ward. Their warning: repeatability cannot see **too few** groups; they subtract the stability found *inside* each group (not built here). Kinger et al., arXiv 2609.17892 [passages]: when gaps inside a shape are about as wide as the space between shapes, the number of groups cannot be known from the data.

The same 30 cut rings and curves (`look56.py 1 9999 <noise>`; uniform noise of +- noise x spread of the column, all points kept, 4 rounds):
| Way | Right answer repeats (AR) | Picked answer | Right one higher | At .98 or more: right, picked |
|---|---|---|---|---|
| .618 of the points | .77 (.66 to .87) | .75 (.71 to .78) | .63 (.47 to .80) | 15, 0 |
| .8 of the points | .85 (.76 to .94) | .83 (.79 to .87) | .70 (.53 to .87) | 20, 2 |
| noise .03 | .94 (.88 to .98) | .87 (.82 to .91) | .77 (.60 to .90) | 24, 5 |
| **noise .1** | .82 (.71 to .91) | .72 (.66 to .77) | .77 (.60 to .90) | **21, 0** |

- Noise .1 looks best, but four ways were tried on the same 30 sets, so part of this may be luck. Whether it harms round clouds and tables: next look (`look57.py`).

**Noise on every kind of set: worse (18:16, `code/ex/look57.py`; 63 fresh practice sets of 15 kinds, design seed 7779; one measure alone picks; explains, claims nothing).** Mean AR of the pick, best possible .891:

| Pick by | All | rings | curves | highdim | dense | gauss | scene |
|---|---|---|---|---|---|---|---|
| parts of .618 (as built) | **.408** | .45 | .48 | .41 | .55 | .55 | .67 |
| noise .1 | .289 | .36 | .56 | .10 | .19 | .30 | .52 |
| both added | .396 | .37 | .48 | .41 | .46 | .55 | .67 |

- Noise minus parts -.119 (-.183 to -.056), and noise costs 6.9 s per set against 4.0. Only curves lean to noise (5 sets).
- **Why the look before it misled:** it compared the right answer only with one pick that was cut too fine. Noise is good against too many groups, but other wrong answers repeat just as well under it; the paper itself warns of this for too few groups. Lesson: try a measure against **all** wrong answers and on all kinds before liking it.
- **EX17 stays as built: parts of .618, no noise.** Not tested: whether noise helps the forest as an extra column.

**6c. Draft of EX17's plan (16:57, before EX16's result was seen; it becomes the log entry once EX16 is closed)**
**Question:** does the judge choose better when repeatability and the weighted silhouette are among its measures? **Changes:** seven more columns. **Held:** sets, answers, forest, practice data (as EX16 decides).
- **P1.** All 15 left-out kinds together: new minus old between +.01 and +.04 mean AR, interval above 0.
- **P2.** Rings and curves gain most among the shapes, at least +.03 together.
- **P3.** Round kinds (gauss, many, dense, tails) within .01.
- **P4.** Tables gain at least as much as shapes.
- **P5.** At least 2 of the 5 ring sets above are solved (now 0), and the mean on the 32 sets rises.
- **P6.** `repeat` or `repeat least` is among the ten most used measures.

Pre-mortem. *Looks good and is wrong:* the practice sets were already used for EX15 and EX16, though never to choose these measures; a gain should be shown once more on fresh sets before it is called a result. *Fails for a dull reason:* very coarse answers repeat easily, so the judge may join too much; four rounds are few and noisy. *Hidden cost:* measuring takes about twice as long.
Threshold: as in "Plan after EX15", step 3 (+.02, interval above 0, no kind more than .03 lower).

**6d. Simple picking rules from papers, side by side (plan written 2026-12-23, before the run; `code/ex/look58.py`; Kaggle `levels-dev-look58`, seed 7781, 20 sets of each of 15 kinds; explains, claims nothing)**
The owner asked for good heuristics to pick a good answer. Rules tried alone: silhouette, path silhouette, dunn (nearest-neighbour form), share of neighbours cut, BIC, Wemmert-Gancarski (new here), mean agreement, DISCOTEC's vote (new here; two forms), repeatability; four sums of places; and the small judge's place plus one rule's place.
*Seen before this plan:* nine sets of seed 7780 (agreement .685, small judge .680, vote .530, silhouette .473). They are not counted.
- **E1.** Mean agreement is the best single rule, and the vote is lower than it (the paper found the opposite on its own lists).
- **E2.** No rule or sum of rules beats the small judge by more than .02.
- **E3.** Adding agreement to the judge gains at most .03.
- **E4.** Silhouette, dunn and neighbours cut are each at least .10 below agreement.

Pre-mortem: 18 rules are compared on one set of draws, so the best looks better than it is; a rule is only taken further if its gain over the judge has an interval above 0 **and** shows again on fresh sets. The judge here is small, so a rule may help it and not the full one.

**Result of look58, fetched 2026-12-23 20:59** (142 minutes; 216 of 300 sets usable: at least two groups, at most 2,500 points; seed 7781). Mean AR; best possible .878:
| Rule | AR | Minus the small judge (95%) | Too many / too few groups |
|---|---|---|---|
| judge + repeatability | .734 | +.002 (-.012 to +.016) | .41 / .25 |
| **small judge** | **.732** | | .60 / .15 |
| agreement, one vote per kind of method | .672 | -.060 (-.090 to -.032) | .32 / .30 |
| judge + vote; + agreement; + Wemmert-Gancarski | .650; .649; .646 | -.08 to -.09, all below 0 | .65; .79; .45 / .21; .09; .23 |
| BIC | .645 | -.087 (-.124 to -.048) | .31 / .37 |
| agreement + path; + silhouette | .624; .612 | -.108; -.120 | .81; .69 / .10; .13 |
| agreement, all answers equal | .603 | -.129 (-.163 to -.096) | .81 / .07 |
| four rules together | .592 | -.140 | .32 / .44 |
| vote, one per kind; vote (DISCOTEC) | .586; .573 | -.146; -.158 | .49; .61 / .36; .25 |
| repeatability | .528 | -.204 | .05 / .65 |
| silhouette; Wemmert-Gancarski; path; neighbours cut; dunn | .419; .376; .307; .220; .137 | -.31 to -.60 | .22; .21; .19; 0; 0 / .52; .55; .61; .84; .84 |

- **E1 failed:** plain agreement (.603) is not the best single rule; agreement with one vote per kind (.672) and BIC (.645) are better. The vote is lower than agreement, as expected, but not shown (-.029, -.065 to +.006).
- **E2 held:** nothing beats the small judge by .02; the best gains .002. **E3 held:** adding agreement makes it worse (-.083). **E4 held:** silhouette, neighbours cut and dunn are .18 to .47 below agreement.
- **No simple rule goes on.** A learned judge is worth .06 more than the best of them.
- **Lesson for idea I59:** plain agreement has too many groups on 81% of the sets, with one vote per kind of method 32%. The trap named in 6f is real; the weights must counter it.
- **Lesson for EX17:** repeatability errs the other way (too few groups on 65%), so it may balance the judge, but simply adding its place gains nothing. Whether the judge can use it better is EX17's question.
- *Time:* 155 processor seconds per set against about 9 on the laptop; that fits the missing thread limit (notebook, 20:35).

**6e. Review of EX17 before sending (19:36, before EX16's result; the owner asked for an adversarial review).** Done by the session alone (no helpers), so not independent. Walked: `ex17.py`, `recount17.py`, `choosing.py` line by line, the parts of `ex14.py` to `ex16.py`, `answers.py`, `answers2.py` they use, `kaggle_run.py`, plan 6c.
| Finding | Verdict | Evidence or repair |
|---|---|---|
| The check that answers made again are the same compared only the **number** of groups; "kmeans 5" has 5 groups on any data | **real, serious** | wrong seed: old check 2 of 250 and 0 of 226 changed. Now also smallest and largest group: 247 and 223; right seed: 0 and 0 (`review17b.py`) |
| The count of changed answers was not shown by `recount17.py`, and errors did not matter to the verdict | **real** | more than 2% changed, any error or any wrong choice: "NOT VALID". Over 20% changed after 40 sets: the run stops |
| `PRACTISE` stood on True before EX16's verdict | **real** | now empty; the program refuses to start until it is written |
| The interval draws sets, though the claim is about unseen **kinds** (15) | **real, for reading** | an interval that draws whole kinds is printed beside it. The threshold is not changed. The same holds for EX16 |
| Answers with many groups get repeatability 0 because a smaller part does not allow that number | true, harmless | right answer hit in 5 of 1,267 sets, .0001 AR (`review17.py`) |
| One forest seed only: part of a gain can be the forest's luck | later | not measured; with +.02 or near it, train once more with another seed before believing it |
| "One group" always repeats perfectly | not an error | the ranks and the best leave it out; the forest knows it by its number of groups |

On the laptop 32 of 216 answers of one set (`many` 3) differ from Kaggle's by up to .07 AR: other library versions, a guess. On Kaggle both runs should agree; the new count shows it.

**Second reviewer, one agent (allowed by the owner, 19:37).** Cut off by the account's usage limit after its reading, taken up again at 20:01, reported at 20:24: *not clean to send*; the program itself safe (no crash, no leak, fair comparison), the reading of its results not. Every finding was checked by the session:
| Finding | Verdict | Repair |
|---|---|---|
| "long" is a kind of table and a kind of empty set; five empty sets were counted as tables | **real** (150 + 5 rows on the saved tables) | only made-up rows count (`part == 'T'`) |
| **F1.** The small test's stop rule can be set off by seven useless columns (noise: -.018, -.029 to -.007; second draw -.007; 40 trees, 270 practice sets) | **real**, would have led to a wrong decision | third judge with the new columns shuffled; the rule compares new with it |
| **F2.** `recount17.py` gave verdicts on unfinished runs and on the small test ("PASSED" with 3 of 15 kinds) | **real**, repeated by the session on made-up result files | verdict only for a finished run at scale 1, 15 kinds, 150 each; old version said PASSED on a small test, new one does not |
| **F3.** At scale 1 the early stop for wrong seeds never sees a set that depends on the seeds (benchmark and empty sets go first) | **real** (read in the code) | 40 made-up sets spread over all kinds go first. Tested at scale 1 with wrong seeds, 20:34: stops after 40 sets, "87% of the answers are not those of the saved tables", exit 1, under 3 minutes |
| **F4.** One failed download of a real set made the whole run NOT VALID | **real**, repeated | only the 15 kinds decide |
| **F5.** Changed spectral answers had no limit | **real**, minor | more than 2% of all answers: not valid (normal: about .4%) |
| **F6, F7.** Fetching one block overwrites the other; nothing read both together | **real** | fetch into `ex17a` and `ex17b`; the result file stores its block; `recount17.py` reads both and refuses the same block twice |
| **F8.** Block sizes and stop rule were not in the draft plan (6c) | **real**, already in the log since 20:05 | none needed |
| **F9.** Nothing is saved until all sets are measured | **real**, minor | left: a small test is short, and a run that breaks on Kaggle is started again anyway |
| **F10.** The last pair of judges was trained twice (about 7 minutes) | **real**, minor | used again |
| **F11.** The recount did not print P2, P3, P5 | **real**, minor | printed |

**Second pass by the same agent, 20:43: CLEAN to send,** small test and full run; the four repairs hold. Three small points, repaired 20:44:
| Finding | Repair |
|---|---|
| **G1.** One shuffle of the control columns has luck that the interval does not show | rule in the log: a stop close to 0 is repeated with another shuffle |
| **G2.** `recount17.py` counted sets but did not check which sets and settings (tiny trials, a relabelled block, a set recorded twice, other settings still got a verdict) | exactly the planned sets, once each, and the planned settings; tested with each of these cases |
| **G3.** A failed `frames` or `solid` set was counted as one of the 15 kinds | counted right |

*Reading note by the agent:* "no kind more than .03 lower" fails by luck in 38% of draws when nothing changed, and in 6% when the true gain is .02. The threshold stays; this is said beside the result. *Judged invalid by the agent itself:* answers found in only some rounds get inflated marks (0 of 4,413). *Open:* whether the cost of useless columns fades with full practice.

**Found by the session at the same time**
- **Spectral answers differ between computers.** The stand-in tables come from Kaggle (44 of 44 sets equal EX14's). Made again on the laptop, all 77 changed answers were spectral, with up to .26 AR difference; threads are not the reason (1, 2 or free: the same 30 and 19). Library versions are a guess. Spectral is now counted apart, so it cannot make a good run "not valid", and wrong data is still caught (173 of 206 and 212 of 248 other answers).
- **The answers of the nine real sets were not saved** in EX16. EX17 saves them.
- **Trial of the final program, 20:04:** two halves of 30 sets, 0 errors, 0 answers changed except 25 and 33 spectral ones of about 7,000.

**6f. Choose by expected agreement instead of the highest score (research 20:05, idea I59; not built)**
*The fault it answers:* the judge scores each answer alone and takes the top one. A single score that is too high by luck wins. EX16 showed how much luck there is: the same judge got .740 and .767 on the 32 sets after only rounding and row order changed.
*The idea:* turn the judge's scores into weights (how likely is this answer the right one?), then take the answer with the highest **weighted mean AR to all answers**. If several good answers look alike they support each other; a lonely lucky one does not win.
| Source | What it says | Read |
|---|---|---|
| Wade and Ghahramani, arXiv 1505.03339 (Bayesian Analysis 2018) | with many possible groupings, report the one with the smallest expected distance to all, weighted by belief; they prefer variation of information to Binder's loss | [search summary] |
| Minimum Bayes risk decoding in translation (arXiv 2203.00201, 2512.07540) | choosing by weighted similarity to the other candidates instead of the top score; helped by quality scores as weights | [search summary] |
| 1704.03169 | plain versions need many candidates to help. We have about 200 | [search summary] |
| DISCOTEC (2505.04464), our EX6 | the same without weights. EX6: 16 of 32 against 17, so unweighted agreement is **not** enough | [passages], own result |

*Trap:* fifty cuts of a ring into 12 to 53 pieces look alike and support each other. Weights must come from the judge, and each kind of method should have a limited vote. *First test:* a look on fresh made-up sets, three sharpness values of the weights, set beside the top score; a real test needs its own plan.

**Other ways looked at**
| Way | Source | For us |
|---|---|---|
| Test every merge of a tree, stop when a split is real | Hierarchical clustering with confidence, arXiv 2512.06522 [passages, first two thirds] | assumes round Gaussian groups; heavy tails not tested, and that is our case. No |
| Cut fine, join pieces while the pair has one peak | UniForCE, arXiv 2312.11323 [passages]: right number on 4 of 9 real sets, AMI .71 to 1.00 | our `dip.py` already has its balanced pair test. Nothing new |
| Train on ranks and scores together | HARRIS, arXiv 2210.17341 [passages, read again]: better than a plain forest on 4 of 9, with settings picked afterwards | weak; our look at a relative target (`look51.py`, B) showed no clear gain either |
| Special training for unseen kinds | NeurIPS 2022 study of tree ensembles; TableShift 2312.07577 [search summary] | plain tree ensembles are already hard to beat there. No |

**6g. Look at idea I59: expected agreement instead of the top score (plan written 2026-12-23 20:16, before any run; `code/ex/look59.py`; explains, claims nothing)**
*Papers read further, 20:16:*
| Source | What it adds | Read |
|---|---|---|
| Wade and Ghahramani, arXiv 1505.03339 | The simple pair-counting loss (Binder) **makes too many groups**: 9 and 12 where 4 is right, 41 with 1,600 points. Variation of information gives 4 each time and fewer wrong points (9 against 13; 10 against 18). Two made-up sets and one real one, by its authors | [passages] |
| Error-span decoding, arXiv 2512.07540 | Weighted agreement beats the most likely candidate, but the gain is shown only with 256 candidates, not with 64 or fewer; its own measure is also the one it is scored by | [passages] |

*For us:* too many groups is our main fault, so both agreement measures are tried. We have about 200 answers, near the lower edge of where it helped.
*Design:* 450 fresh made-up sets (seed 7782, 30 of each of 15 kinds, sets with one group included). Judge: 200 trees, a third of EX15's shapes, tested family left out, trained with two seeds. Weights: `trees` (share of trees that put an answer first, nothing to set) or exp(score / T) with T = .02, .05, .1 and one shared vote per kind of method. Agreement: AR or variation of information. Eight forms, beside the top score.
*Main form, named now:* **`trees ar`**. The other seven are shown, and chosen from only for a later test on fresh sets.
- **F1.** `trees ar` minus top score: between -.01 and +.03 mean AR.
- **F2.** Picks of the two seeds differ less with `trees ar` than with the top score.
- **F3.** The variation-of-information forms have too many groups less often than the AR forms.
- **F4.** Higher T (flatter weights) is worse: T.1 below T.02.

*Goes on to its own experiment if* `trees ar` has an interval above 0. *Pre-mortem:* eight forms on one draw, so the best one looks too good; the answer "one group" agrees with nothing else (AR 0), so agreement may push it out where it is right (`tails`, single groups); many cuts of one ring agree with each other and may win together; this judge is smaller than EX17's.

**Result of look59, fetched 2026-12-23 22:20** (423 of 450 sets: the program leaves out sets with more than 2,500 rows; no errors; 121 minutes, slow for want of a thread limit). Mean AR, best possible .920:
| Way to pick | AR | Minus top score | Two seeds differ by | Too many groups |
|---|---|---|---|---|
| top score (today) | .733 | | .021 | 37% |
| **`trees ar`, the main form** | .726 | **-.007 (-.023 to +.008)** | .018 | 39% |
| `trees vi` | .720 | -.012 (-.031 to +.006) | .022 | 32% |
| most trees | .666 | -.067 (-.090 to -.043) | .040 | 18% |
| T .02, ar / vi | .733 / .734 | +.001 / +.001 | .018 / .018 | 35% / 33% |
| T .05, ar / vi | .729 / .734 | -.003 / +.002 | .009 / .019 | 35% / 31% |
| T .1, ar / vi | .724 / .734 | -.008 / +.001 (-.012 to +.014) | .009 / .009 | 38% / 30% |

**F1 held** (-.007 lies in the range, on its lower side). **F2 held**, barely (.018 against .021). **F3 held** in all four pairs. **F4 held** for AR (.724 below .733), not for variation of information (equal). **No form gains; I59 goes no further.** Variation of information does lower "too many groups" (37% to 30%), but pays for it with too few.

**6h. EX17's small test read (2026-12-23 21:55).** The seven columns say something real: +.015 against the same columns shuffled (+.004 to +.027). Gain on tables (+.023), through fewer wrong "one group"; none shown on shapes; rings and curves -.022 (-.068 to +.022), against what we hoped. "Too many groups", the largest loss on shapes, is untouched. Details in the log.

## 7. The check question, and traps
**Right component?** For made-up sets yes: the best answer in the list is worth .951, the judge gets .837. For real sets partly: .838 against .742 plain accuracy (AR .704 against .599).
- Their gates were fitted on the kind of text they were used on. Ours must work on kinds of data it has not seen; that is where the last cut-off failed (C35).
- Bay's gains were on questions and perplexity, not on AR: they are reasons to try, not forecasts.
- A comparing judge can only reorder its shortlist.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX17 | Seven columns: repeatability and weighted silhouette, small test, 900 sets | +.015 against shuffled columns (+.004 to +.027); tables +.023, shapes +.011 (-.003 to +.025) | Useful but small; carried into EX18 as one part |
