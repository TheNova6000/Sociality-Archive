# To do

> **Guide.** *What:* What is open, most important first. *Use it when* you start a session and ask what next. *Watch out:* tick, do not delete; the owner decides the order.

2026-12-25. Most important first.

## Before handing in
- [ ] **New report in the college style:** `Abstractor/report/Project-Report.docx` (27 pages, 2026-12-27; replaces `Abstractions/report/Project-Report.docx`). Fill the yellow places, check the last page, then Ctrl+A and F9 in Word.
- [x] The presentation from it, same sections in the same order: `Abstractor/report/Presentation.pptx`, 40 slides in nine sections with notes (2026-12-27); a short version with 24 beside it. Names on slide 1 are missing.
- [x] Slides: use `Abstractor/report/Presentation.pptx`, not the older ones in `Abstractions/report/`.
- [ ] Go through the slides once, aloud, with `Viva-Practice.docx`.

## Soon
- [x] Backend in the style of the course, with tags, Your Feed and saved stories; study guide for six people in `2-backend/study-guide/`. Done 2026-12-29.
- [ ] **Backend presentation, 2026-12-30:** try sign-up, tags, Your Feed and Save once with a real account; make one account admin in Atlas; test Atlas on the college network.
- [ ] The daily update of 2026-12-29, 13:00 stopped while grouping, cause not known. Look at `data/update-status.txt` after the next run.
- [x] Load the online database. Done 2026-12-27: 19,301 stories, 29,711 articles, same as the laptop.
- [x] News reaches MongoDB by one command, `pipeline/update.py`; the import sends only what changed. Built 2026-12-29; Windows task "Sociality update", daily 13:00.
- [ ] Take the articles off the laptop (owner's wish, 2026-12-29). Done the same day: the running backend, search included, needs only Atlas. Left: the grouping and the import still use `archive.db`, `events.json` and `search.tsv`.
- [ ] `api.test.js`, the area filter test: it uses the newest day and fails when that day has just begun (seen 2026-12-27). Use a full day.
- [ ] Keep the collector on the Oracle server running. `python deploy/oracle/check.py` shows its health.
- [ ] A backup of `data/` outside this laptop.

- [x] **Atlas:** the field `why` ("What ties it together"). Done 2026-12-27, all 20,708 stories equal to the laptop.
- [ ] **Torn stories, small ones too.** Pulling stray articles back did not pass (EX51, 2 of 5): headlines hold too little. Next: **opening sentences are missing for every article since 2026-12-23**, because `capture.py` is started by hand and only for Telangana. EX52: openings as the app uses them today help too little (not passed, 3 of 5). Used in all three comparisons they look strong (+.14), **to be confirmed first** (idea I166); only then change `analyse.py` and read 4,881 pages, with the owner's yes.
- [ ] The word list of `events.py` ("words" view) throws away *fire*, *bill* and *mine*. Test on labelled news whether keeping them makes better stories, before changing it.

## Next phase, with 14 days of news or more
Read [Phase-2-closed.md](Phase-2-closed.md) first, then [Phase-1-closed.md](Phase-1-closed.md).
- [ ] **Owner to decide:** whether to open HBCL for a class ladder by evidence (step A in [Future-applications.md](Future-applications.md), section 6). Until then the order above stands. Plan: [Future-applications.md](Future-applications.md), section 6.
- [ ] **Bay's lab:** its slow forgetting in place of our 48-hour fading (which causes the 73-hour limit); then `abstract()` on its concepts. Steps in section 5 there.
- [ ] **Stories over weeks, without a limit of hours:** link events by names and places. Plan: `Abstractions/docs/component-research/C89-stories-over-many-days.md`.
- [ ] Find a second happening inside a story (accident, then arrest). Seven of 18 cases in `pipeline/tests/bundle_cases.json` wait for it.
- [ ] Recognise changed numbers ("7 dead", then "8 dead") as an update.
- [ ] Labels by people, at least 100 pairs. Until now AI made them.

## Ideas of 2026-12-27, for later (all in `Abstractions/docs/IDEA-BOOK.md`)
- [ ] **Views** over finished stories: fire, accident, place, people, course of a matter (O18). Sociality has topic, area and state today.
- [ ] A few labels choose the level that is wanted: from unsupervised to semi-supervised (O21).
- [ ] Torn stories: "Christmas truce" and "Christmas ceasefire" are two stories today, one matter (S15).
- [ ] A small news dictionary: word vectors propose pairs of like meaning, a person says yes or no (O19).

## Later
- [ ] Library: let several draws of luck vote, so that one unlucky draw does not close a branch (digits: 2 of 12 stop early).
- [ ] Topics and states tested against labels made by hand.
- [ ] Whole articles, where a site allows it: analysis pieces say more than their headline.
- [ ] Entry of police reports by hand, with names hidden (PRD, number 9).
- [ ] Faster analysis: most of the 7 minutes goes to single reports that need no comparison.
