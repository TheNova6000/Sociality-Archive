# Architecture

> **Guide.** *What:* The parts and what they hand to each other. *Use it when* you change a file format, the API or a folder. *Watch out:* keep it equal to the code.

Last updated: 2026-12-27. **Built** parts run today. **Planned** parts don't exist yet.

```
 about 60 news sources
      |  RSS, sitemap, section page, GDELT
 [collect]  Python ......... data/archive.db (SQLite)            built
      |
 [analyse]  Python ......... data/events.json                    built
      |  clean > events > bundles > pieces > why > support > change
      |
      +--> [export] ........ data/search.tsv                     built
      |
 [import] --> MongoDB --> [API] Node + Express            built
                               |
                         [website] React ... built      AI tools ... planned
```

## Parts
| Part | Folder | Input | Output |
|---|---|---|---|
| Collector | `pipeline/collect` | Public pages | `archive.db` |
| Analysis | `pipeline/process` | `archive.db` | `events.json`, `search.tsv` |
| Experiments | `pipeline/validate`, `pipeline/labels` | Labels, database | Printed results |
| Search | `search` | `search.tsv`; not used by the API since 2026-12-29 | One line of JSON per query |
| Import | `pipeline/upload` | `events.json`, `search.tsv` | MongoDB Atlas |
| API | `backend/src` | MongoDB Atlas | JSON |
| Website | `website` | API | Pages: feed, day, story with timeline, calendar, search |

## Why these choices
- **Files between the parts.** Each part can be run, tested and explained alone.
- **SQLite for collecting.** One file, no server, safe if the laptop stops. MongoDB suits events, because an event holds a list of articles of any length.
- **Python does the maths once; Node only serves the result.** Pages stay fast.
- **C++ runs as a separate program** with text lines in and out. Since 2026-12-29 the presented API searches with MongoDB `$regex`, as taught in the course.

## One event in `events.json`
`id` (first article's link), `title`, `first`, `last`, `support` (`low`, `high`, `owners`, `separate_wordings`), `articles`, `bundles` (`core`, `added`, `numbers_differ`), `timeline`, `drift` (empty below 8 articles).
From 5 articles on also `about` (up to four words the headlines share; empty = they may not belong together) and `pieces`: each bundle with `title` (whose headline names it), `since`, `articles`, `fresh` (its new words) and `parts` (the details inside it).

From 3 articles on also `why`: up to five entries `{"words", "in", "bits"}`, the words that tie the story, strongest first; `null` for smaller stories. The API sends it with one story (`GET /api/events/:id`), not in lists. The page shows it as "What ties it together" (`WhyTogether` in `website/src/pages/Event.jsx`).

## How events and pieces are found (since 2026-12-25)
1. **Events** (`events.py`, `group_together`): the mean likeness of letters, words and first sentences, fading with the hours between two articles; always the two most alike groups are joined, until none is alike enough.
2. **Pieces** (`pieces.py`): the same grouping once more inside the finished story, sentence against sentence. Words everybody uses count little; forms of a word are one word. (Until 25 Dec, 18:00: one by one in order of time; that tore the same news apart.)
3. **How good:** events on our AI-labelled articles .72 to .73 (before .31 to .57); on public news sorted by people .448 (before .372). Details inside bundles: F1 .49, first version .38, two AI readers with each other .80 (11 used stories).
4. The brain runs in Python on the laptop. Oracle only collects, Node only serves.

## API
All URLs with who may use them: [study guide](2-backend/study-guide/0-Everyone.md), section 6. Login by JWT, roles `user` and `admin`.

## Known weak points
- **Time:** likeness fades (48 hours), so nothing over 73 hours apart is joined directly. Long matters become several stories (Hasina: 76 with her name in a headline on 27 December). Plan: a story level above events, without a limit of hours.
- **Openings are missing since 2026-12-23:** `pipeline/collect/capture.py` is not part of the regular run and reads only Telangana articles. The third comparison then looks at the excerpt or the headline again.
- `analyse.py` regroups everything on each run, about 11 minutes for 32,000 articles. It never reads its old result, so old mistakes do not live on. Only pairs within 73 hours are compared.
- The same news in quite other words can still appear as two pieces, and a piece can hold two matters.
- An event's id is its first article. If an earlier article turns up later, the id changes.
- The collector runs on the Oracle server; copying its news to the laptop, analysing and importing are still done by hand.
