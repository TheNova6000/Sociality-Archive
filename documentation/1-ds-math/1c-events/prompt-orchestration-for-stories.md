# Prompt: solve story grouping in Sociality with the Abstractions system

> **Guide.** *What:* The prompt that joined Sociality with the Abstractions research. *Use it when* you want to see how it began. *Watch out:* history; done since 25 December.

Written 2026-12-24 00:10 by Claude, after reading the Abstractions records (handoff §0, SYSTEM.md, LOOP-REBUILD.md, error-classes.md, EX18) and the Sociality event tests (001, 010, 012). **[experiment]**: a proposal; it becomes [generality] only when Sri Krishna agrees to it. Pass marks below are proposals until he confirms them, and they are fixed before any score is seen.

How to use: open Claude Code in `D:\College\Year 2\Term 2\Sociality News Archive` and paste the block below.

---

```
You are working on Sociality, an event-centric news archive, and its research branch Abstractions.
Read from disk first, in this order: documentation/Memory.md, documentation/handoff.md,
documentation/1-ds-math/1c-events/prereg-012-whole-window.md, this file
(documentation/1-ds-math/1c-events/prompt-orchestration-for-stories.md), then
Abstractions/handoff.md section 0, Abstractions/docs/LOOP-REBUILD.md (STATE), Abstractions/LAB-RULES.md
(section 13 first) and Abstractions/docs/error-classes.md. Files win over any chat summary.

THE PROBLEM
Sociality groups news articles into stories ("events"). Today most stories have one article:
1,573 of 1,808 (87%) on 2026-12-23, after 13,064 articles were collected. Example: "11 Indians die in
Sharjah bus crash" shows one article, though three papers carried it.
The current method (012: four clues, fading e^(-h/48), average linkage, one cut at 0.30) was tested
once on 2026-12-23: precision .881, recall .468, F1 .612, 74 of 158 true pairs (79 needed). It failed
on recall. A looser cut (0.24) gave recall .589 but precision .782: one global cut only moves along
the same trade-off.

THE IDEA TO TEST (the owner's)
Abstractions is a general system, not a text system: several methods propose groupings and a judge
picks one without being told how many groups there are. Its records show the proposals are good and
the choosing is weak:
- best answer in the list (picked with labels, a ceiling): made-up shapes .951, all made-up .931,
  32 benchmark sets .909; what the judge picks: .829, .785, .745 to .801;
- the judge's wrong picks cost 2 to 3 times more than missing answers (.099 vs .049 on shapes,
  .318 vs .128 on tables); over 95% of the judge's loss is the wrong NUMBER of groups;
- exception: on the 9 real tables even a perfect judge reaches only .838 plain accuracy.
Story grouping is the same question at a different scale: how many stories are in this pile, and
which articles go together? The hypothesis: an orchestrated system (several proposers + a judge that
chooses the number and the cut, per branch of the tree) beats 012's single fixed cut on news.
Keep the system GENERAL. News is one branch it is tested on, not what it is designed around.
Whatever is built for news must also run on the Abstractions collections, and the 85% benchmark
goal stays beside it.

WHERE THE LOSS CAN LIVE (measure each, in this order; do not guess which one it is)
A. Data lost before grouping: analyse.py keeps only Telangana-relevant articles, so national and
   world copies of a story are dropped (the Sharjah case: Siasat and NIE were dropped). 
B. How articles become numbers: headline + text vectors miss what makes two reports the same
   happening: names, places, numbers ("11 Indians"), time, two different papers.
C. Choosing: one global cut for 1,800 stories of very different tightness.
The orchestration idea fixes C. It cannot fix A, and it cannot fix B if no proposal contains the
right groups. That is why stage 1 below measures the ceiling before any judge is built.

STAGES (each needs its card/pre-registration and pre-mortem before it runs; document every step and
every score at once, in documentation/1-ds-math/1c-events/ and Memory.md)

Stage 0 - software, not a test. Drop the Telangana-only filter in analyse.py (scope is now all India
+ world, decided 2026-12-23). Add the working feeds from data/feed-survey.csv to sources.json; re-ask
the feeds that gave 403 through the VPN from Kaggle. Rebuild events.json. Record the single-article
share before (87%) and after. This is a description, never a pass.

Stage 1 - the ceiling on news (development only). On the 379 labelled articles in
pipeline/labels/events-2026-12-22.json (data/events_pool.json): run every proposer of the Abstractions
pool (Abstractions/code/ex/answers*.py: HDBSCAN, mixtures, k-means, Ward, spectral, Lumbermark tree,
average linkage at every cut) on several representations (012's clues; headline+text TF-IDF; names,
places and numbers; each with time fading). For each, report the best pairwise F1 any cut or answer
reaches, picked with the labels. This is a CEILING, never a result. These labels were already scored
for 012, so they may guide design but can never be the proof.
Decision rule, written before the run:
- ceiling at least .75 F1 -> the choosing layer is the main lever on news: go to stage 3;
- ceiling .65 to .75 -> do stage 2 and stage 3 together;
- ceiling under .65 -> representation first (stage 2); no judge work on news until a representation
  lifts the ceiling.

Stage 2 - representation. Add clues one at a time, each measured by the ceiling of stage 1 on the
same 379 articles: shared rare names and places, shared numbers, a "different paper" signal (copies
from one paper are not independent), time fading. Keep a clue only if it lifts the ceiling by .02 or
more with a bootstrap interval (resampling whole events, review_events.ranges) above 0.

Stage 3 - the judge for news. The judge must choose the number of stories and the cut without labels.
Two problems the benchmark judge does not have:
(i) many tiny groups: most stories have 1 to 3 articles, and a luck test cannot confirm a group of 2
    by its size. Evidence for small groups must come from elsewhere (two different papers, shared rare
    names and numbers, close in time), and "alone" must be an allowed answer;
(ii) one cut does not fit all: choose cuts per branch of the tree (Carlsson & Memoli; "keep the whole
    tree, choose cuts afterwards", Abstractions/docs/where-we-are.md).
Practice data for the judge: made-up story piles and the 379 development labels. Never the fresh test
labels. Report every claim with its detection limit (what this much data could not have shown).

Stage 4 - pre-register (prereg-014) before any fresh label exists. Proposed marks, same as 010/012 so
the results compare:
- precision at least .80 and recall at least .50 (pairwise);
- F1 above 012's F1 on the same fresh set, with the 95% interval of the difference above 0;
- also reported, never a gate: B-Cubed, the single-article share, results by story size.
Predictions, pre-mortem, and what each outcome means, all written first. The marks never move after.

Stage 5 - fresh labels. Articles collected after 2026-12-24 only. Build the label pool from candidates
of every method (012, the new system, the side method) so no method is favoured. About 400 articles,
aiming at 150+ true pairs. Labelled by Sri Krishna on the review page
(pipeline/validate/review_events.py, titles only, no numbers). NOT by Gemini: he found it unreliable
(2026-12-23). Doubtful calls are listed, and scores are given with and without them.

Stage 6 - one locked run of the old method, 012 and the new system on the fresh labels. Report every
score, pass or fail, in the pre-registration, handoff.md, Memory.md, and the Abstractions records
(news becomes one of its test collections).

RULES
- Talk first, then survey -> pre-register -> test. Development data chooses; held-out data reports once.
- Never move a pass mark after seeing a result. Never reuse scored labels as a test.
- Everything explainable from the syllabus; tag docs [experiment] or [generality].
- Document everything, scores included, at once.
- No subagents. Do not touch Abstractions files another session owns (check LOOP-REBUILD STATE; EX19
  was on Kaggle from 2026-12-23 23:56); never fetch or resend its Kaggle jobs.
- Never print the Kaggle token or MONGODB_URI. Time real sizes before any Kaggle push.
- Exams start 2026-12-28. Stages 0 to 2 and the pre-registration fit before then; fresh labels need a
  few days of collection, so stages 5 and 6 likely come after exams unless Sri Krishna says otherwise.

START by telling Sri Krishna in a few plain lines where things stand and what stage 0 and stage 1 will
do, then wait for his word.
```

---

## Why this order (Claude's reasoning, for the record)
- The Abstractions records show the judge is the main loss **on the data it was tested on**. Nobody has measured that on news. Stage 1 measures it in an hour and decides the rest, so we don't spend days on the wrong part.
- Stage 0 comes first because no grouping method can join an article that was thrown away.
- The pass marks copy 010/012 so a pass means "better than what the site uses now", not "better than a mark chosen afterwards".
- Fresh labels are pooled from every method because the 2026-12-22 pool came mostly from the old methods, which can favour them.
