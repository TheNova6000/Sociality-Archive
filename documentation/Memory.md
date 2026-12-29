# Memory: where the project stands

> **Guide.** *What:* Diary of facts and decisions, oldest first. *Use it when* you need to know why something is as it is. *Watch out:* only add lines with date and time; never rewrite old ones.

Read this first in any new chat. Last updated: 2026-12-23.

## The project in three lines
A news archive arranged by event, not by page. Articles are collected, grouped into events, and copies are bundled so they count as one source. Every claim shows who said it, and AI can query the result.

## Decisions by Sri Krishna
- Fresh start. The old `poc/` files are ignored.
- AI may write the code; the group learns all of it before the viva. Everything must be explainable from the syllabus.
- Three parts: backend (MERN), data science and maths, C++ for data structures.
- For each component: survey → pre-register → build → test → if it fails, research why.
- A bundle keeps the shared core **and** what each article adds, drops or rewords.
- Build on the laptop first, then move the collector to the small Oracle cloud machine.

- **The ladder** (2026-12-21): facts → article → bundle → event → story → pattern across years, one tree to climb down and up. See `1-ds-math/ladder.md`.

## Suggested, not yet confirmed
- "Events, not people": public sources only, names in FIRs hidden.
- Independence is counted by owner, not website.
- Version 1 is English only.

## Done
| Step | Result |
|---|---|
| 1a collect | Works. Experiment 001 done: **RSS alone** passes the rule (93.5% recall, 0 junk); A+B finds 100%. Provisional until Sri Krishna confirms the junk check |
| 1b clean | Passed (002) |
| 1c events | 003 doesn't hold at full size (precision 0.66). **010 and 012 both failed the final test** (012: P 0.881, R 0.468, F1 0.612; recall mark 0.50). Side experiment F1 0.671. The app still uses the old method |
| 1d bundles | **Failed three times** (004, 005, 009). Article text is far better than headlines, but precision is 0.74 |
| 1e support | Passed (006), but an easy test |
| 1f change | Passed (007). Needs 8 or more articles |
| 3 C++ search | Passed (008): 2,000 of 2,000 answers correct |
| 2 API | Passed on Atlas (011) |

Run everything: `pipeline/process/analyse.py` writes `data/events.json`. Viva notes: `1-ds-math/learn.md`.

## Next
1. **Fix the failed parts with article text** (see `1-ds-math/problem-space.md`):
   - `collect/capture.py --similar` reads pages. It skips pages already read, so it can be run again after a stop.
   - Copies: 009 failed on precision (0.74). Next: show the share of phrases in common, tested on new articles with labels made from the whole text. Method chosen, no final test yet: `1-ds-math/1d-bundling/deep-dive-nicholls.md`. Needs about 40 pairs labelled by people.
   - Events: 003's pass doesn't hold on all 555 articles (precision 0.66). **So `data/events.json` and Atlas contain too many wrong joins.** Two new methods are locked: 010 (fading with time) and **012 (whole window, the main one)**. On 2026-12-22 after 17:30: run `collect/capture.py --similar`, then `validate/test_events_final.py --pool`, label, then run it once without `--pool`. The app still uses the old method.
   - **What the score means** (`1-ds-math/1c-events/does-the-score-mean-anything.md`): it is not luck, but it measures shared wording close in time, not meaning. It missed every true pair more than 24 h apart, so timelines need a separate linking step.
   - **Facts first** (013, `1-ds-math/1c-events/prereg-013-facts-first.md`): who, where and type don't improve grouping into events, because they belong to the story. They look useful for linking events into timelines. Not tested on long spans yet.
2. Phase 2: the API is written in `backend/` and passes `npm test` with an in-memory database. **Passed on Atlas (011).**
3. After 2026-12-22 19:13: run `pipeline/validate/test_discovery_methods.py --junk`, check the junk list by hand, write up experiment 001, then stop the collector.
4. Phase 4, website.

## Waiting for Sri Krishna
- Confirm experiment 001's junk check (6-7 flagged pages in `data/junk-check.csv`), then 001 is final.
- Events: write version 2 as a pre-registration (side experiment + a different-people/places rule), or accept 012 and move to timelines.
- Topics: agree the topic list and a pass mark, then label about 200 articles by hand for the test.
- Which of the 30 working feeds go into `sources.json` (survey: `1-ds-math/1a-collection/survey-more-sources.md`).

## 2026-12-23: scope widened by Sri Krishna
- Go to **all news (Telangana, India, world)** from many sources, including government feeds, Telugu papers and tech (Hacker News etc.). The website lets readers pick area and topic.
- Done: feed survey (50 asked, 30 work); topics and areas on the website, rules only, untested (`4-website/topics-and-areas.md`); the website data rebuilt from 10,534 articles (1,538 stories). Not done: new feeds in `sources.json`; dropping the Telangana filter in `analyse.py`; the topic test.

## Early event look (2026-12-22 02:40)
- On 264 new articles, 012 had precision 0.81, recall 0.494 (needs 0.50) and F1 0.61, against 0.54 for the old method. Details: change log of 012. The 17:30 test still runs but is no longer clean.

## Final event test (2026-12-23 08:45, run once)
- 379 articles, 158 true pairs. 012: P 0.881, R 0.468, F1 0.612: **FAIL on recall** (74 of 158 pairs, 79 needed). 010 FAIL. Old F1 0.518. Side experiment (not judged) F1 0.671, R 0.589, P 0.782. Not a clean test (early look; AI labels, 9 doubtful cards checked by Gemini). Results in the Result sections of 010 and 012.

## Known problems
- **Collector on Kaggle** from 2026-12-22 ~04:00 IST: `pipeline/collect/kaggle_collect.py push 11.5`, then `status`, then `merge` after it ends (output only appears at the end). Run 1: 04:45-15:45 IST 22 Dec (+1,369). Gap to 21:43 except one laptop round at 19:21 (+483). Run 2: 21:43-08:43 (+1,698, no refusals). Run 3: 10:31-21:31 IST 23 Dec (+2,530; The Hans India 403 and GDELT 429 as before), merged; website data rebuilt (13,064 articles). **After each merge, run `analyse.py` and `export_search.py` and restart the backend, or the website shows old news.**
- **Proton VPN blocks MongoDB's port 27017** (tested on two servers), so the backend can't reach Atlas on the college network. Use `npm run start:local` in `backend/` (same API from the local files; accounts last until restart).
- **Gemini as a label checker was unreliable** (Sri Krishna, 2026-12-23): it marked already-paired items wrong. 012 fails with or without its corrections.
- **The collector was down** from 2026-12-21 10:07 to 2026-12-22 01:39 IST (cause unknown). Restarted; most articles were recovered. See the change logs of 001 and 010.
- **Times of India and The Hans India** refuse article pages (403). We stopped asking. They have headline and excerpt only.
- **The laptop slept** on 2026-12-20, so experiment 001 has missing rounds.
- **GDELT** answered 429 (too many requests) in the trials. We have no GDELT articles yet.
- **PIB** sends Hindi instead of English.
- **Telangana Today's** RSS clock is 5 h 30 min behind. Corrected in `sources.json`; remove the correction if they fix it.
- The collector stores title and a 300-character excerpt, not full text. Phase 1c must test whether that is enough to detect events.

## Dates
Planned build finish 2026-12-24. Exams start 2026-12-28.

## Website look (2026-12-23)
- Sri Krishna liked the **earlier Sociality home page** (screenshot he downloaded): white, Playfair Display serif headings, navy ink #1b2340, blue #3d5a99, centred "Stay informed with Sociality", a big search box with a Search button, "News Feed" and "Archive Calendar" links with icons, the S logo with a blue bracket. The site now follows it: light by default (dark still one click away), all headings in the serif. Screenshot: `4-website/shots/home-sociality-style.png`. Area and topic filters sit under the search.

## Website (2026-12-21, plan 014)
- React + react-router 8 (declarative) in `website/`; pages: home (today, yesterday, earlier days, stacked), day, calendar, search, story, login/register/account.
- Look (21 Dec, research 016 §8): Ground News structure; white or near-black with light blue only (user's rule), plain sans headlines, numbered story rows; theme switch; GSAP + Lenis motion (off under reduced motion). The Sociality logo is `website/public/logo.jpg`: use it unchanged (user's rule).
- Accounts in Atlas: `users` and `sessions`. scrypt (N=2^16, r=8, p=2), session cookie HttpOnly + SameSite=Lax, only a SHA-256 of the token is stored, 5 wrong tries lock the account for 15 min. Code: `backend/src/controllers/authController.js` (+ `utils/password.js`, `utils/session.js`, `middlewares/authMiddleware.js`); Indian days: `backend/src/utils/days.js`.
- New API: `/api/auth/*`, `/api/days/:day?page=`, `/api/days/:day/events?kind=stories|singles|onepaper` (with `summary`), `/api/latest`, `/api/months/:month`. 13/13 tests pass.
- Next: domains (research first: URL sections as free labels + nearest centroid), then events/timeline after the 010/012 tests, recommendations last.
- Atlas data ends 20 Dec: re-import after the 22 Dec tests.

## Abstractions (2026-12-21)
- New thread in its own top-level folder `Abstractions/` (docs, experiments, code, results, handoff, memory). Thesis: every rung of the ladder is a partition; nested rungs = a tree = an ultrametric (Johnson 1967); counts up the tree = Hᵀv. Kleinberg 2002 / Carlsson & Mémoli 2010 explain why one-threshold levels are fragile. Identity tree (bundle/event/story) ≠ kind tree (domain/pattern).
- Draft questions A01 nesting, A02 tree-likeness, A03 not-a-tree rate, A04 one tree vs per-level methods, A05 kind tree. None locked; use only the 555 seen articles until the 22 Dec test is labelled.

## 2026-12-24 00:10: plan for story grouping with the Abstractions system
- Owner's view, checked against the records: the Abstractions proposals are good (best possible .931 to .951 on made-up data, .909 on the 32 sets) and the judge is the weak part (wrong picks cost 2 to 3x more than missing answers; >95% of it is the number of groups). Exception: real tables, ceiling .838.
- Not yet measured on news. Plan and paste-ready prompt: [1-ds-math/1c-events/prompt-orchestration-for-stories.md](1-ds-math/1c-events/prompt-orchestration-for-stories.md) [experiment]. Stage 1 (ceiling on the 379 development labels) decides whether the judge or the representation comes first.
- Before figure: 1,573 of 1,808 stories (87%) have one article (2026-12-23, 13,064 articles).

## 2026-12-24 09:30 to 10:00: 83 feeds, all news, Oracle server
- Owner: "add 50 or more rss feeds … remove filter … i have a oracle cloud computer". Done on the laptop: second survey of 66 candidates; `sources.json` now **62 sources, 83 RSS feeds** (30 international, 24 national, 8 state); Telangana filter removed from `analyse.py`; grouping made memory-light (`events.CosineRows`). Details and numbers: [survey-more-sources.md](1-ds-math/1a-collection/survey-more-sources.md), last section.
- First round with all feeds: 81 of 83 answered, +4,416 articles (13,064 → 17,480).
- On 2026-12-23 data, all news gives 9,830 stories, 1,304 with 2+ articles (Telangana only: 1,808 and 235). Single-article share stays 87%.
- Oracle server: `deploy/oracle/` (pack.sh, setup.sh, systemd service, README). Not yet installed: needs Sri Krishna to copy the bundle and run setup.sh (server address and key stay with him). While it runs, no Kaggle runs.
- `store.merge` and `store.seed` moved from kaggle_collect.py into store.py, so Kaggle and the server share them.
- Website data rebuilt 2026-12-24 ~10:10 on 17,480 articles, all news: **12,506 stories, 1,718 with 2+ articles, 10,788 single (86.3%)**; 16,541 searchable. Backend tests 16/16. Restart the backend (`npm run start:local`) to see it.
- **Oracle collector running since 2026-12-24 10:12 IST** on `recursive-kg-vm` (Hyderabad, 500 MB, shared with another project's Neo4j and API). Service `sociality-collector`, capped 200 MB, round every 30 min. Fixes needed: Python 3.9 "Z" dates, SELinux (system python + PYTHONPATH), Unix line endings. Details: `deploy/oracle/README.md`. **No Kaggle runs and no laptop collector while it runs.** Bring data home: scp `~/sociality/data/archive.db`, then `store.py merge … oracle`.

- 2026-12-24 12:49 IST — first Oracle merge: +1,056 new articles (17,480 → 18,536); rebuild 12,988 stories (1,827 with 2+), 17,385 searchable. Backend restarted. Details in deploy/oracle/README.md.
- 2026-12-24 15:00 IST — **server health check**: `python deploy/oracle/check.py` → `data/oracle/health.md`. Collector now backs off on every non-200/304 answer (ESPN 202 was asked every round). Abnormal from server: Indian Express, DNA, Hans India, GDELT, ESPN. Details in deploy/oracle/README.md.
- 2026-12-24 15:20 IST — **server errors now reach us**: SessionStart hook in `.claude/settings.json` runs the health check every session; server timer `sociality-alert` sends serious problems to the phone via ntfy (topic in `deploy/oracle/alert-topic.txt`). Shared checks in `deploy/oracle/health.py`.

## 2026-12-24 evening: grouping of news, tested in Abstractions (nothing switched on)
- Asked for by Sri Krishna: test the Abstractions system on Sociality's news, then a loop on news only. Rules and state: `Abstractions/docs/LOOP-NEWS.md`; results: `Abstractions/docs/experiment-log-ex.md` (EX26, EX27), card `C45`.
- **EX27, clean test on 563 new articles** (2026-12-22 12:00 to 12-24 07:13 UTC, 420 events, 276 true pairs, labelled by AI before any method ran): **one fixed recipe F1 .616, the live app .417** (+.199, range +.110 to +.280). Recipe: letter pieces of headline and excerpt, the whole window at once, average link, fading over 48 h, cut .24. Precision .652 (live .680), recall .583 (live .301). 012: F1 .563, precision .825. **Not in the app: Sri Krishna's decision.** A version for the whole archive is ready (`Abstractions/code/news/whole_archive.py`, about 12 s, same groups).
- On the 379: the changed Abstractions system .681, the old "side experiment" .671, 012 .612, live .518. The unchanged Abstractions system fails on news (.004).
- **New articles had no saved text** (23 of 563). `capture.py` was run once on the Oracle server in its own folder (`~/sociality-text`): 313 of 317 pages read, collector undisturbed. Times of India, The Hans India and NDTV refuse and are not asked. A regular run is not set up.
- **EX28, clean test on other news** (Gun Violence Corpus, 510 American articles, labelled by people): the recipe .499, the live way .495: **no gain**. Its settings fit our news, not every news. With whole article text .654.
- **EX30, clean test on news of all subjects** (1,323 articles, five hours, AI labels, once): best system .704, recipe .567, live app .515; without one cricket match .674, .639, .623. **No system is shown better than the live app** there; the app is the most precise (.82).
- Did not help: facts (what happened, numbers, day, place) as clues, a rule learned on 20,056 public headline pairs, our learned judge.
- The labels of the 555 were checked again by a written rule for "one event"; the corrected copy is in `Abstractions/results/news-labels/`, `pipeline/labels/` is unchanged.
- 2026-12-24 — **backend moved to sir's folder layout** (routes / controllers / models / middlewares / services / utils). Same answers: 16/16 tests, 28 requests identical old vs new. See documentation/4-website/backend-folders.md.
- 2026-12-24 — **backend uses only Mongoose** (driver removed). Schemas: models/Article, Event, Stat, User, Session. 16/16 tests; Atlas check on a throwaway database (sociality_mongoose_test) — result below.
- 2026-12-24 — Atlas check on a throwaway db was stopped by the owner (worried about the 512 MB free limit). It had written 6,000 test articles; that db was dropped. Measured: real `sociality` db = 1,079 events + 4,008 articles, ~3.4 MB data+indexes (an OLD import; the laptop has 12,988 stories / 18,536 articles). A full import is estimated ~35-40 MB, under 10% of 512 MB. **Rule: ask the owner before writing anything to Atlas, even a test database.** Mongoose code is still unchecked against a real database.

- 2026-12-24 22:35 IST: second Oracle merge. 3,610 new articles (18,536 → 22,146). Rebuild: 14,881 stories, 2,162 with 2+; 20,338 searchable; set aside 89 repeat / 1,469 not English / 250 routine. Backup archive-2026-12-24-before-oracle-merge-2.db. Atlas untouched.
- 2026-12-24 22:55 IST: owner asked for all collected news in the Sociality database. Imported to Atlas `sociality`: 14,881 events, 20,338 articles; about 17 MB of 512 MB (data 16.6, storage 8.8, indexes 8.5). Set-aside articles (89 repeat, 1,469 not English, 250 routine) are not in the import. First real-database run of the Mongoose code: import worked.
- 2026-12-24 23:10 IST: read-only check after the import: all 14,881 stories and all 20,338 articles from Atlas (Mongoose store) are identical to the local files (fields compared sorted; only field order differed). Mongoose backend verified against the real database.
- 2026-12-25 09:00: **Page reader repaired** (`pipeline/collect/capture.py`, with the owner's yes). Menus, login boxes, video notices, comment rules, pop-ups and footers were saved as article text (The Hindu, France24, partly Independent and Mint). They are now skipped by the box they sit in; a box around the headline is always kept. 4 new tests, 72 pass. Compared on one page each of 33 further sites: 28 unchanged, 5 lose only footers, forms and side boxes. Rows saved earlier are not changed.
- 2026-12-25 09:25: **Cloud server: page reader updated** (the owner's yes). The repaired `capture.py` is in `~/sociality-text`, same file as on the laptop; 4 checks pass there. Old file kept beside it as `capture-before-2026-12-25.py`. The news collector does not use it and was not touched. Pages saved before stay as they are.
- 2026-12-25 09:33: **55 pages with notice or menu text read again and replaced** (the owner's yes). `data/features.db` 15 rows: 4 now real text, 11 had only menu and now count as without text. Research copy `text3.db` 40 rows: 32 real, 8 without. No other row changed (compared row by row). Backups: `Abstractions/results/reread55/*-before.db`. Events were not rebuilt.
- 2026-12-25 11:04: **40 article pairs judged blind by ChatGPT** (corrected: not by the owner; no person has checked our labels). It sided with the system on 15 of 20 arguable pairs. Scores so far are by the old rule. Rule to be written with the owner before new labels.
- 2026-12-25 11:24: **EX33, clean test on public news sorted by people (Tokyo Olympics, 4,009 English titles, 729 events): our frozen system F1 .448, the live app's way .372**, difference +.076 (95%: +.017 to +.162). Titles only, one theme. Nothing changed in the app; offered to the owner.
- 2026-12-25 12:00: **EX34, last test, large stories (Miranda news stream, 8,065 articles):** our system as it is .512, live app's way .534, no gain; both adjusted .505 against .480 (+.003 to +.082). So: better for events of a day (EX33), not shown for stories of weeks.
- 2026-12-25 13:30: new folder `Abstractor/` in the main folder (the owner's wish), to share with friends: one machine for any data, its tests from easy to very hard, a short report; older results apart. No news text and no keys in it.
- 2026-12-25 16:30: **Timeline of new information** (`Abstractions/results/timeline.html`, card C84): test on seven unused events passed, 72.0 and 71.2% (mark 70, guessing 50; two AI readers). The owner likes it and wants it in Sociality. Nothing in the app changed yet.
- 2026-12-25 16:41: **Sociality rebuilt on the laptop** (owner: "rebuild sociality dude from what we found all events bundles and timeline"): new event grouping, `pieces.py`, story page with timeline, blue words of a story. Result in `data/new/`; look at it with `DATA=data/new node src/server.js --local`. 83 Python and 16 API tests pass, with old and new data. Old state in `data/backup-2026-12-25-before-rebuild/`. **`data/events.json` and Atlas not changed; they wait for the owner's yes.** `data/word-vectors.npz` (GloVe cut) is needed by the analysis.
- 2026-12-25 17:23: third Oracle merge, 4,392 new articles (22,146 to 26,538), backup `archive-2026-12-25-before-oracle-merge.db`. `data/events.json` now comes from the new analysis: 15,955 stories, 468 with a timeline (3,646 articles, 2,485 pieces). Website: simpler story cards, topic war, one collection per state, all papers named. 83 Python and 18 API tests pass.
- 2026-12-25 17:23: **Atlas is half updated:** the import was stopped by the owner; new articles are mostly in, stories are of 24 December, without the new topics and states. Until `npm run import` has run through, use `npm run start:local`. `db.js` now asks for compressed traffic (not tried yet).
- 2026-12-25 17:30: **bundling repaired** (the owner saw it: the trade truce stood in 5 of 11 boxes). `pieces.py` now groups the finished story instead of deciding headline by headline: 2,485 to 1,754 pieces in 468 stories; F1 .38 to .50 on 11 judged stories (development, AI readers). Missing full text was not the cause. Attention left out: no gain. Card C85.
- 2026-12-25 17:48: **two rungs inside a story, by the owner's rule** ("us china is actually 1 bundle"): line .12 = bundle, .30 = detail. 468 stories: 529 bundles, 129 single reports. The page shows each detail on the day it first appeared. Not measured: AI readers used narrower bundles than the owner.
- 2026-12-25 18:01: **bundles on many cases:** line .10 and a hint by kinds of happening; 501 bundles, 78 single reports. Locked test of 12 stories not passed (.916; always one bundle .921), but better than before (.889). New `pipeline/tests/test_bundle_cases.py` with 18 situations, 7 of them listed as not yet solved. 90 Python tests.
- 2026-12-25 18:05: **paused by the owner** ("lets leave it as of now document everything"). Two limits named: only 8 days with enough news (median story 17 hours), and the time rule (73 hours), which the owner does not want: it is against the vision of a timeline over weeks. Keep collecting; plan in Abstractions card C89. Laptop version is complete; Atlas half loaded; `npm run start:local`.
- 2026-12-25 18:36: **project tidied and documented** (the owner's wish): README, CLAUDE.md, Prompts.md, To-do.md, guide line on every document (`documentation/add_guides.py`), loose files moved to `data/old/`, nothing deleted. **Library `Abstractor/abstractor`** with `abstract(data)`; recursive ladder tested (EX39): not passed, a switch.
- 2026-12-25 18:42: **the first development phase is closed by the owner.** Summary, lessons and the way back: `Phase-1-closed.md`. Next phase: Bay's lab together with this project, first lead slow forgetting instead of the 73-hour limit.
- 2026-12-25 18:47: `Future-applications.md` written after 16 searches: abstraction in other fields, a design for a ladder language model without a neural network (HBCL + Bay's lab + `abstract()`). Reviewed by fresh AI reviewers in four rounds until clean (first round: 10 real, 23 small faults; all repaired); proposal: a class ladder by evidence in HBCL, only with the owner's yes. Nothing built.
- 2026-12-27 01:20: **Atlas complete again** (owner's yes). No news had arrived because copy, analysis and import are manual, not because of an error. Fourth Oracle merge: 7,076 new articles (33,614); 19,301 stories, 621 with bundles; Atlas equals the laptop. Compressed traffic works; the import took 39 minutes. 90 Python tests passed before the merge; API 17 of 18 on the new data: the area test expects a full newest day, and 27 December had 9 articles.
- 2026-12-27: **study guide for the maths and data science exam** in `Abstractor/study-guide/` (one Markdown file, for friends and for an AI, and a PDF made by `build_pdf.py`). Every sum computed again. Found: what older documents call "Rand index" in the Abstractor results is the adjusted Rand index.
- 2026-12-27: two demonstrations in `Abstractor/study-guide/`: `show_digits.py` and `show_animals.py` draw what goes in and which groups come out. Zoo data (UCI, 101 animals) downloaded to `data/zoo/` with the owner's yes. Animals: 9 groups, first split = all 41 mammals against the rest; the same in 8 of 12 seeds, in the other 4 two small insect groups stay one.
- 2026-12-27: **demo for the presentation** in `Abstractor/demo/`: `DEMO.html` (six slides, no internet needed), `RUN-LIVE.bat` (tested), `WHAT-TO-SAY.md`. Digits, animals, and the real tree beside ours.
- 2026-12-27: **JEPA world models researched** at the owner's word (card C91 in `Abstractions`): a level is what still predicts itself when looking farther ahead. Fits our closure results; the plain form fails on text. Plan without a neural network drafted, nothing run.
- 2026-12-27 15:35: fifth Oracle merge (3,035 new, 36,649 in all) and Atlas brought up to date: 20,708 stories, 684 with bundles, 32,152 articles, every record equal to the laptop. Sending only changed records took 42 seconds instead of 39 minutes; this was a one-off script, `import.js` is not changed yet. All 18 API tests pass.
- 2026-12-27 17:03: **Abstractor 1.1 and "What ties it together"**, at the owner's word ("update sociality with what we already have and update abstractor with already existing unsupervised model"). *Library:* `abstract(table, kind="series")`, the ladder from the lab for data in the order of time; 12 of 12 series give exactly the lab's groups; 13 tests; limits in its README (bursts, not compared with a hidden Markov model). *Sociality:* new step `pipeline/process/why.py`, field `why` in every story of 3 or more articles (2,081 stories), shown on the story page. **It changes no group:** all 20,708 stories are equal to before but for the new field. 96 pipeline tests, 18 API tests pass. New `data/events.json` in place, the old files in `data/old/before-2026-12-27-ladder/`. **Atlas does not have the field yet:** `npm run import` needs the owner's yes. The equation as the maker of events lost its test (.333 against .447, EX47) and is not used.
- 2026-12-27 17:10: **Atlas has the field `why`** (owner's yes). First compared, reading only: all 20,708 stories equal but for the new field. Then only that field was set, 2 minutes with the check; read back: all 20,708 equal to the laptop, 2,081 with an explanation. Data 26 MB, storage 19 MB. Done with a one-off command; `import.js` is not changed.
- 2026-12-27 17:23: **Small stories are torn too** (owner's claim, holds): on news sorted by people 17% of events with 2 articles, 32% with 4 to 5, 76% with 10 to 19. Reason: different words for one thing; the true pairs lie just under the cut. Nothing in the app was changed. Details in `Abstractions/results/torn/README.md`.
- 2026-12-27 17:24: repair for torn stories planned (EX51, `Abstractions/docs/component-research/C107-pull-stray-articles-back.md`): articles that stand alone or in a wrong story are pulled back. Nothing built, marks wait for the owner.
- 2026-12-27 17:34: code of EX51 (pull stray articles back) written and checked on made-up headlines, in `Abstractions/code/newsbits/`. Not sent, the app is not changed.
- 2026-12-27 17:44: EX51 (pull stray articles back) **not passed**, 2 of 5 marks; app unchanged. Owner asked whether old wrong events spoil new ones: no, everything is grouped anew each time. Found on the way: opening sentences are missing for all articles since 2026-12-23.
- 2026-12-27 18:01: test of opening sentences planned (EX52, `Abstractions/docs/component-research/C108-more-than-the-headline.md`). Reason for the gap: `capture.py` was last run in full on 2026-12-22, by hand, for Telangana. Nothing built or fetched.
- 2026-12-27 18:24: code of EX52 (opening sentences) written and rehearsed in `Abstractions/code/openings/`. Not sent, the app is not changed.
- 2026-12-27 18:46: EX52 (opening sentences) **not passed**, 3 of 5 marks; app unchanged. Lead: the opening in all three comparisons gave F1 +.14 on both sets, not confirmed yet (I166).
- 2026-12-27 19:11: **phase 2 closed by the owner.** Summary: `documentation/Phase-2-closed.md`. All tests pass (13, 96, 18), the website builds, no broken links. Open: torn stories, too little text (I166) and time (C89).
- 2026-12-27 19:18: **documents of all new parts written out** at the owner's word ("explain each part in detail why how what"): `documentation/What-is-new-explained.md`, `Abstractor/THE-LADDER.md`, study guide section 15 with PDF, study notes, method, architecture, equations. Every example calculated with the real code (`Abstractor/code/ladder_by_hand.py`). `add_guides.py` had overwritten 25 handwritten guide lines; all restored, and it now keeps them.
- 2026-12-27 19:32: **project report written in the college style** (template: the ADBMS report): `Abstractor/report/Project-Report.docx` and PDF, 27 pages, sections as the owner listed them; names and guide are yellow gaps for the friends. Seven works checked in OpenAlex. Source: `Abstractor/report/project/report.js`. Next: the presentation, same sections.
- 2026-12-27 19:46: **presentation built from the report**, same sections and numbers: `Abstractor/report/Presentation.pptx` (24 slides, notes for six speakers) and PDF; source `Abstractor/report/slides/`.
- 2026-12-27 20:08: report and slides rebuilt in the owner's nine sections (Abstract, Introduction, Problem Statement, Literature Review, Methodology = theory, Implementation = pipeline, Results, Future Scope and Limitations, Conclusion): report 27 pages, slides 40 with a title slide for every section. First versions in `data/old/report-2026-12-27-first/`. Slides are built by `slides/assemble.py`, then `slides.js`.
- 2026-12-27 20:22: separate file **`Abstractor/report/Theory-slides.pptx`** (14 slides, 5 animations: hyperspace, clustering, luck test, border, entropy ladder) for the methodology; the owner copies them into the presentation. Sources: `Abstractor/report/theory_figures.py`, `animations.py`, `slides/theory.js`.
- 2026-12-27 22:35: **report version 2** (`Abstractor/report/Project-Report-v2.docx`, PDF, 31 pages): the owner missed the theory, so section 5 now explains hyperspace (5.3) and, in 5.7 to 5.14, entropy, differentiation, integration with the real prediction formulas (least squares, step 25: 71.0 against 138.9), boundary cost, decomposability and the entropy ladder. The first file was open in LibreOffice and was not touched; copies in `data/old/report-2026-12-27-second/`. `report.js` and `build.ps1` now write to v2 by default.
- 2026-12-28: **demo notebook** `Abstractor/notebook/Abstractor-Demo.ipynb` (Colab or Kaggle, library and Zoo data inside, 7 demos, outputs saved; run locally from start to end, not yet on Colab) and the graph `Abstractor/report/clusters-against-data.png` (`growth.py`: digits 1 cluster at 300, 8 at 500 and 600, middle of 5 orders; without groups 1).
- 2026-12-28: second notebook `Abstractor/notebook/Abstractor-Digits.ipynb`: the whole pipeline on 600 digits, one picture a step (10 groups; 453 of 600 right if a group is named after its most common digit; a fake gives nothing). Run locally, not yet on Colab.
- 2026-12-28: both notebooks are on Kaggle, private, by the owner's request: `abstractor-digits` and `abstractor-demo`, version 1; both ran there without errors, same results as on the laptop.
- 2026-12-28: third notebook `Abstractor/notebook/Abstractor-Animals.ipynb`, also private on Kaggle as `abstractor-animals`: 101 animals, luck test 32.2% against 7.5%, 93 of 101 right if a group is named after its most common class, shuffled animals give nothing.
- 2026-12-28: **Abstractor is on GitHub**, private, by the owner's request: `TheNova6000/Abstractor`, branch main, first commit 7d9f3bb (library, tests, three notebooks, study guide). `Abstractor/` is now a git repository; `report/`, `older-results/`, `demo/RUN-LIVE.bat` and `IN-SOCIALITY-AND-BENCHMARKS.md` are kept out by `.gitignore`. Sociality itself is not on GitHub.
- 2026-12-28: `TheNova6000/Abstractor` made **public** by the owner's request.
- 2026-12-29 10:00: **sixth Oracle merge and Atlas up to date** (owner's request): 11,180 new articles (47,829 in all); 26,145 stories, 935 with bundles, 41,460 articles in Atlas, every record equal to the laptop. Atlas about 50 of 512 MB. 96 pipeline and 18 API tests pass. The owner wants the articles in MongoDB, not on the laptop; search (`search.tsv`), startup (`events.json`) and grouping (`archive.db`) still need the laptop's files. Not planned yet.
- 2026-12-29 10:35: **backend cleaned for the course presentation, Atlas only** (owner's request): local mode removed; at start the API writes the C++ search file from Atlas (about 2 s); every file in `backend/src` commented; the import code moved to `services/importer.js`; `npm run check` now only reads. 21 of 21 tests; 51 of 55 live answers identical to the old code, the other 4 are searches with equal scores in another order. Study guide for six people: `documentation/2-backend/study-guide/`. Old code: `data/old/backend-before-cleanup-2026-12-29`.
- 2026-12-29 11:15: **backend rewritten in the style of the course** (owner: the group must be able to explain every line): `backend/src` with server, routes, middlewares, controllers, models; bcryptjs, jsonwebtoken, dotenv installed with the owner's yes; login by JWT (1 hour), roles user and admin; search by MongoDB `$regex` instead of the C++ program (owner's choice). The import and the labels moved to `pipeline/upload`, used by `update.py`. Website changed to match. 16 tests pass (7 import, 4 accounts in memory, 5 news on Atlas); website checked in the browser with accounts in memory. Lost: best-match ranking, and/or/not search, lock after 5 wrong passwords, logout on all devices, article and paper totals of a day, story counts beside the states. Old code: `data/old/backend-mvc-atlas-2026-12-29`, `data/old/website-src-before-jwt-2026-12-29`.
- 2026-12-29: **the website keeps news it has loaded** (`website/src/cache.js`, owner's request): 10 minutes, in memory and sessionStorage; after that it asks again, and shows the older copy if the server is down. Checked in the browser: going back, repeating a filter and reloading ask 0 times. Accounts are never cached. The backend was not changed.
- 2026-12-29 20:50: **accounts have a purpose: tags, My Feed, saved stories** (owner's request). `User.js` got `topics`, `areas`, `savedEvents`; new routes `/api/events/my-feed`, `/api/users/saved`; sign-up asks for at least one topic and one area. Feed = topic AND area, stories of 2+ articles, newest first. Tests: 6 accounts (memory), 3 feed and 5 news (Atlas, only reading); full flow checked in the browser with accounts in memory. Before: `data/old/before-my-feed-2026-12-29`.
- 2026-12-29 13:00: the daily update stopped while grouping (844 new articles merged, nothing uploaded; Windows reports the program ended unexpectedly). Atlas still holds the 10:29 state. Cause not known; next run 30 December, 13:00.
- 2026-12-29 21:00: **Your Feed is only a filter of the normal news** (owner): one button per tag, never mixed, with the home page's Today / Yesterday sections and the normal `/api/events`. `getMyFeed` and its route removed. Save button now on every story card for a logged-in user. 11 backend tests pass; checked in the browser. First version: `data/old/my-feed-first-version-2026-12-29`.
- 2026-12-29: **Sociality is on GitHub, public**, by the owner's request: `TheNova6000/Sociality-Archive`, branch main. This folder is now a git repository. Kept out by `.gitignore`: `.env`, the collector's server address and alert topic, `data/`, `pipeline/labels/`, `Abstractions/results/` (article texts), `Abstractions/report/` (names, roll numbers), pictures of other websites. `Abstractor` is linked to its own repository.
- 2026-12-29 22:30: optional `DNS_SERVERS` in `.env` (owner's request): on a group mate's laptop Node asked 127.0.0.1 for DNS, `querySrv ECONNREFUSED`, website 502. Without the setting nothing changes.
- 2026-12-29 23:10: **slides and report for the backend course**: `documentation/2-backend/presentation/Sociality-Backend.pptx` (30 slides, notes for six people) and `documentation/2-backend/report/Backend-Project-Report.docx` (25 pages, college layout). Yellow places are open. The report folder stays out of the public repository, because it will hold names and roll numbers. Measured: four routes 130 to 271 ms, calendar 3.6 s.
- 2026-12-30 02:15: **calendar faster**: `getCalendar` loads only `published`, not the long `_id` links: December median 1.0 s (21 requests), before 2.1 to 3.6 s, same numbers. While loading the page shows dots, not dashes. Guide, slides and report corrected.
