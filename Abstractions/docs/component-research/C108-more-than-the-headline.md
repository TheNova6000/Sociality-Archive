# C108. More than the headline

> **Guide.** *What:* Card of one component: the opening sentences as input of the news grouping; the gap in the app, what we know, plan, proposed marks. *Use it when* you build EX52 or fill the gap. *Watch out:* nothing is built or fetched; marks count only after the owner's yes; both sets were used before.

Opened 2026-12-27 18:01, idea I165. The owner: "Yes, plan it" to a test with opening sentences.

## 1. The gap in the app
The app compares letters, words and **opening sentences**. `pipeline/collect/capture.py` reads those from the article page. It is started by hand, for Telangana articles; its last large run was 2026-12-22. The app covers all of India and the world since 2026-12-24.
| Articles since 2026-12-23 | |
|---|---|
| all | 20,607 |
| with opening sentences | 0 |
| headline only, no excerpt | 10,563 (51%) |
| of these, from papers that let us read | **4,881** |
| from two papers that refuse (not asked again) | 7,933 of all |

Without openings the third part looks at the excerpt, or at the headline a second time. The line .22 was chosen when more articles had text.

## 2. What we know about text
| Test | Result | Strength |
|---|---|---|
| look85 | +.023 (99.3%: -.035 to +.080), better on 3 of 3 | not shown |
| **look100** | letters + text + openings against letters +.064 (+.013 to +.115); openings dealt to other articles: -.145 | **passed**; used data, labels by an AI |
| EX28, Gun Violence, sorted by people | whole text .654 against .499 | described only |
| EX30, all subjects | .704 against .567 (-.028 to +.266) | not shown |
| **EX51** | headline words of a lone article: 20 joins right, 24 wrong | the headline is not enough |

**Never tested:** the app's own function, with **headline only** against **headline and opening**, on news sorted by people; and a mixture where only some articles have an opening, which is what we would really get.

## 3. News sorted by people that has text
| Set | Can we use it? |
|---|---|
| Olympics with text (CLARIN 11356/1921, page read 2026-12-27) | **no:** login for academic users, no passing on, so not on Kaggle |
| **Gun Violence Corpus,** 510 articles, 241 incidents, CC BY 4.0 | **yes;** many small events of one kind, our case. Used in EX28 |
| **News stream (Miranda), test part,** 8,065 articles, 360 stories | **yes;** large stories. Used in EX34. No licence stated: numbers only leave Kaggle |

Nothing is tuned on them, but we know them: a pass is a development result. No new download by the owner is needed; Kaggle loads both as before.

## 4. EX52: plan, not sent
**One change:** the input. The app's function `group_together`, .22, 48 hours, is not touched.
| Arm | Input |
|---|---|
| HEAD | headline only: what the app sees for half of the new articles |
| **OPEN** | headline and the first 300 letters of the text, as `capture.py` keeps them |
| **SOME** | the same, but only 60% of the articles have an opening, drawn by lot: as in our archive, where papers refuse |
| DEALT | openings dealt to other articles: does the **right** text help, or just any text? |
| SAME NUMBER | HEAD with the cut that gives as many stories as OPEN: is it more than a shifted line? |
| FULL | the whole text (described) |

**Marks, set by the owner's yes 2026-12-27 18:22, before any run; they do not move**
| Mark | |
|---|---|
| **R1** | Gun Violence: F1 of OPEN above HEAD **and** above SAME NUMBER, whole 95% intervals above 0 |
| **R2** | Gun Violence: at least **a fifth fewer** torn events of 2 to 5 articles than HEAD |
| **R3** | both sets: precision of OPEN at most .05 below HEAD |
| **R4** | news stream: B-cubed F1 of OPEN above HEAD, whole 95% interval above 0 |
| **R5** | both sets: SOME not worse than HEAD (F1 and B-cubed; lower end of the interval above -.02) |

**Predictions:** R1 65%, R2 65%, R3 65%, R4 55%, R5 60%; all five 25%.
**Pre-mortem:** (1) Gun news dates are whole days and reports days apart fade away; no text mends that. (2) An article with and one without an opening look less alike than two headlines: SOME may tear stories. That is why R5 is there. (3) Openings of one agency text join different reports. (4) Long text lowers every likeness, and .22 then is too strict.
**Fixed while building (18:24, before any run; the marks did not move).** Code `code/openings/ex52.py`, `read52.py`, seed 8415; `events_live.py` is a copy of the app's file, compared: identical.
- SOME is drawn five times; mark R5 reads the mean of the five, not one lucky draw.
- FULL sees the first 3,000 letters. New arm ALSO (described): the opening is used as excerpt too, so letters and words see it, not only the third part.
- On made-up articles with fuller texts than headlines: OPEN .852 against HEAD .685; openings dealt out .718; SAME .675. *The openings were made to help: it shows that the code works, not that real openings do.*

**What follows**
| Result | Next |
|---|---|
| R1, R2 and R5 pass | ask the owner to read the 4,881 pages, once; six seconds between two pages of one site, the largest site (1,637 pages) takes about 3 hours. Then a look at our own archive |
| R1 passes, R5 fails | openings only where both articles have one; a new test first |
| R1 fails | text at this line does not help the app; the grouping itself must change |

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| **EX52** | openings in one of three comparisons | **not passed, 3 of 5:** gun news F1 +.033 (-.004 to +.070), torn events 74.5% against 76.0% | not kept in this form |
| EX52, described | openings in **all three** (ALSO) | F1 +.142 and +.140, both intervals above 0, precision higher too | **the lead;** next: stories not looked at, and a mixture with and without openings |
