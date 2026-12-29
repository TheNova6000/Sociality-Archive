# Prompts: copy one when you work with an AI

> **Guide.** *What:* Ready prompts for work with an AI. *Use it when* you open an AI for this project. *Watch out:* fill the brackets; keep the honest-test prompts as they are.

Open the AI in the project folder. Claude reads `CLAUDE.md` by itself; for any other AI start with prompt 1. Replace what stands in [brackets].

## 1. Start a session
```
Read CLAUDE.md, documentation/To-do.md, documentation/How-the-pipeline-works.md and the last 10 lines of documentation/Memory.md.
Tell me in 10 lines: what the project is, what works, what failed, what is open. Change nothing yet.
```
## 2. Explain it to me
```
Explain [events.py / the search engine / cosine similarity] from this project in plain words.
One example I can calculate by hand, then three questions a teacher may ask, with short answers. Use only what stands in our files.
```
## 3. Practise the viva
```
You are my examiner. Use documentation/1-ds-math/learn.md, documentation/3-cpp/learn.md and the report.
Ask one question at a time, wait for my answer, say what was missing, then ask the next. Start easy.
```
## 4. Bring in new articles
```
Copy the newest archive.db from the Oracle server as deploy/oracle/README.md says. Back up data/archive.db first, into data/old.
Merge, run export_search.py and analyse.py, run all tests, and tell me how many articles and stories are new. Do not touch Atlas.
```
## 5. Put it online
```
Check that data/events.json is newer than the online database. Run all tests. Then, with my yes, run node pipeline/upload/import.js
and compare 100 stories online with the files. Accounts must stay as they are.
```
## 6. Something looks wrong
```
Look at this story: [link or headline]. What is wrong: [two boxes say the same / two matters in one box / wrong topic].
Find the cause first and show me the numbers behind it. Check whether it happens in other stories.
Before changing the rule add the case to pipeline/tests/bundle_cases.json. Show me before and after.
```
## 7. Test an idea fairly
```
My idea: [idea]. Look in Abstractions/docs/Hypotheses.md whether it was tried.
Write a card with plan, pass marks and your guess BEFORE you run anything. Develop on data already used, test once on new data.
Tell me the result even if it failed, and compare with the simplest possible method.
```
## 8. Next big step: stories over weeks
```
Read Abstractions/docs/component-research/C89-stories-over-many-days.md. Count how many days of news we have.
If there are 14 or more: plan how events are linked into stories without a limit of hours. Show me the plan and the marks first.
```
## 8b. Come back after a break, start with Bay's lab
```
We return to the project after a break. Read CLAUDE.md, documentation/Phase-1-closed.md, documentation/To-do.md and the last 10 lines of documentation/Memory.md.
Check: how many days of news do we have now, does the collector run, do all tests pass?
Then tell me in 10 lines where we stand, and propose the first step of section 5. Change nothing before my yes.
```
## 9. Use the library on other data
```
Read Abstractor/README.md. My data: [file, one line about it]. Load it, call abstract(), show me the tree,
and tell me honestly whether the groups make sense and what the luck test says.
```
## 10. End a session
```
Run all tests. Add one dated line to documentation/Memory.md, update To-do.md and the document of the part we changed.
List what you changed, what failed and what is still open.
```

**Before you believe an AI's answer:** ask for the file and line, ask what it compared with, and ask whether the test was on new data. Our own mistakes were found by exactly these three questions.
