# Sociality Archive

> **Guide.** *What:* Front door: what the project is and how to start it. *Use it when* you are new or want to run it. *Watch out:* test every command after changing it.

**A news archive arranged by event, not by page.** 32,152 articles from about 60 papers become stories. Each story shows who reported it, what its message is, and what was new on which day.

> 30 articles say "US and China extend their trade truce". That is one message, not 30 confirmations.

College project, year 2, term 2. Started 2026-12-20. State: 2026-12-27.

## See it in five minutes
You need [Node.js](https://nodejs.org) 22 or newer, internet, and the file `.env` with the password of the database (section "With the database"). The API reads everything from MongoDB Atlas.

**Window 1, the API:**
```
cd backend
npm install
npm start
```
Wait for `Server running`. If it says it can't reach the database, the network may block port 27017 (some college networks and VPNs do): use a phone hotspot.

**Window 2, the website:**
```
cd website
npm install
npm run dev
```
Open **http://localhost:5173**.

## What happens inside
```
 about 60 papers
      |  RSS, every 30 minutes              Oracle server, Python
 [ collect ] ---> archive.db
      |
 [ analyse ]                                laptop, Python
      |   clean     set aside repeats, other languages, routine
      |   events    which articles report the same happening?
      |   pieces    inside an event: bundles, and their details
      |   why       which words tie the story together?
      |   support   how many independent papers?
      v
 events.json ---> [ API ] Node, Express ---> [ website ] React
                     |
                     +---- [ search ] C++ program
```
**Oracle collects, Python thinks, Node serves.**

The ladder of the archive: **event → bundle (one message) → detail → article.** Every step uses the same idea: turn texts into rows of numbers, measure how alike they are, join the most alike first. Explained step by step, with numbers you can check by hand: [How the pipeline works](documentation/How-the-pipeline-works.md).

## Folders
| Folder | What is in it | Language |
|---|---|---|
| `pipeline/collect` | finds new articles | Python |
| `pipeline/process` | clean, events, pieces, support, change | Python |
| `pipeline/tests`, `pipeline/validate` | tests of the code; experiments on the methods | Python |
| `search` | the search engine | C++ |
| `backend` | the API and accounts | Node, Express, MongoDB |
| `website` | the pages | React |
| `Abstractor` | **the general library:** any data without labels in, a tree of groups out | Python |
| `Abstractions` | the research behind it: every experiment, also the failed ones | Python |
| `deploy/oracle` | the collector on the server | |
| `documentation` | plans, surveys, study notes: [start here](documentation/README.md) | |
| `data` | database and results; private | |

## Bring in new articles
In PowerShell, from this folder. `$py` is your Python 3.11; once: `& $py -m pip install -r requirements.txt`
```
$py = "C:\Users\srikr\.venvs\term2\Scripts\python.exe"
& $py pipeline/collect/store.py merge data/oracle/archive.db oracle   # after copying it from the server, see deploy/oracle/README.md
& $py pipeline/process/export_search.py                               # for the search, seconds
& $py pipeline/process/analyse.py                                     # events and bundles, about 7 minutes
```
Then start the API again. **Make a copy of `data/archive.db` before merging.**

## With the database (MongoDB Atlas)
1. Copy `.env.example` to `.env` and put the password in. Never share this file.
2. `node pipeline/upload/import.js` copies the analysis into the database. Accounts are not touched. `node pipeline/upload/check.js` compares the two and only reads.
3. `JWT_SECRET` in `.env` signs the login tokens: any long random text. Then `npm start` in `backend`.

The online database was last loaded in full on 2026-12-27 at 15:35. It does not update by itself: run step 2 after every new analysis.

## Tests
```
& $py -m unittest discover -s pipeline/tests     # 90 tests, 18 typical news situations among them
node --test pipeline/upload/test/*.test.js       # 7 tests of the import and the labels
node --test backend-tests/users.test.js          # 6 tests of accounts, in memory
node --test backend-tests/news.test.js           # 5 tests of the news routes; start the backend first; only reads
& $py -m unittest discover -s Abstractor/tests   # the library
```

## How good is it?
| Question | Result | Compared with |
|---|---|---|
| Which articles report one event? Public news sorted by people | F1 **.448** | our first method .372; a trained network .340 on a harder version |
| The same on our own news, labelled by AI | **.72 to .73** | .31 to .57 |
| Bundles inside an event, 12 stories kept for the test | **.916** | before .889; calling everything one bundle **.921** |

Not a record, and the last line is a failed test. No language model and no trained network is used, so every step can be explained. All numbers and limits: [How the pipeline works](documentation/How-the-pipeline-works.md).

## Known limits
- Two articles more than 73 hours apart are never joined directly, so a matter of weeks becomes several stories.
- A second happening inside a story is hardly ever found.
- Topics, states and areas are guessed by word rules.
- Our own news labels were made by AI; no person has checked them.

What comes next: [To do](documentation/To-do.md). The first phase is [closed](documentation/Phase-1-closed.md). Working with an AI: [ready prompts](documentation/Prompts.md); the AI itself reads [CLAUDE.md](CLAUDE.md).

## Rules we keep
Public sources only, `robots.txt` obeyed, no article text republished, every headline links to its source. A score is not the truth. More: [Rules](documentation/Rules.md).

*Made with the help of an AI assistant (Claude), which wrote most of the code and ran the experiments. Ideas, rules and decisions are the author's.*
