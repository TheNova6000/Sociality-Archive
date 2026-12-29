# Topics and areas on the website (2026-12-23) [experiment]

> **Guide.** *What:* Rules for topic, area and state. *Use it when* a story has a wrong label. *Watch out:* rules only, never tested against labels made by hand.

> **Since 2026-12-29:** `topics.js` and `states.js` are in `pipeline/upload/utils/` and run during the import. The API filters with `/api/events?topic=&area=&state=`; the names come from `/api/events/filters`.

**Asked by Sri Krishna:** let readers choose the area (Telangana, India, world) and topic (sports, politics, accidents, ...), working on the data we already have and **without changing the database**.

**Status:** built and running. **Not tested against hand labels yet**, so no accuracy can be claimed. The website says "guessed, some will be wrong".

## How it works
`backend/src/utils/topics.js`, run when the backend loads `data/events.json` and `data/search.tsv`. Nothing is written to `archive.db`; Atlas would receive the two extra fields only on the next `npm run import`.

**Area**, in this order:
1. The paper's section in the link says world news (`/world/`, `/international/`, `/us/`, `/middle-east/`, ...) → **international**.
2. A Telangana place or name in the headline or excerpt (same list as the collector's filter, plus districts, BRS, KTR, KCR, Revanth), or `/telangana/` or `/hyderabad/` in the link → **state**.
3. A foreign place or name in the headline, unless it names India or Indians ("India beat Sri Lanka" stays national) → **international**.
4. The Telangana state portal → **state**. (Telangana Today is not counted as state by itself: it also prints national and world news.)
5. Otherwise → **national**.

**Topic**:
1. The paper's section in the link, if it names a topic (`/sports/`, `/cricket/`, `/entertainment/`, `/business/`, `/sci-tech/`, `/astrology/`, ...).
2. Otherwise, word lists on the headline and excerpt, one list per topic (built like `pipeline/process/facts.py`). Headline matches count twice. The topic with most matches wins; none → **general**.

Topics: politics, crime, accidents, government, business, sports, tech, health, education, entertainment, weather, lifestyle, general.

**A story's topic and area** are the ones most of its articles have, ignoring "general" and "national" unless nothing else is there.

## API
`?topic=` and `?area=` on `/api/days/:day`, `/api/days/:day/events` and `/api/events`. Unknown names are refused (400). `/api/labels` lists the names, so the website never keeps its own copy. Tests: `backend/test/topics.test.js` (7 plain headlines, story majority) and a filter test in `api.test.js`; **16 of 16 backend tests pass**.

## Numbers on the current data (10,210 articles, 1,538 stories)
| | Articles | Stories |
|---|---|---|
| Area: national | 7,909 | 579 |
| Area: state (Telangana) | 1,223 | 880 |
| Area: international | 1,078 | 79 |

Topics of articles (before the area fix; topic rules unchanged since): general 3,637 · politics 1,452 · crime 1,093 · sports 963 · entertainment 590 · business 479 · education 469 · tech 359 · accidents 284 · health 233 · lifestyle 227 · government 225 · weather 199.

**36% of articles are "general"**: no section in the link and no word list matched. That is the main gap.

## Look by eye (not a test)
A random 30 articles, read by the AI: most labels sensible; about 5 or 6 clearly arguable or wrong, for example "Priyanka hails Operation Toofan as anti-drug initiative" → crime (politics is better), "Uttam backs AI-driven irrigation" → tech, and "Vance heckled at conservative gathering" → state, which led to the area-order fix above (it now comes out national, since no foreign word is in the headline). Roughly 80% looked right; this is an impression, not a score.

## Next (to talk through with Sri Krishna)
- Pre-register a test: about 200 articles labelled by a person (not an AI agent, see the Gemini note in 012), a pass mark set before scoring (for example 85% topic accuracy), then score these rules once.
- If the rules fail: train a classifier (TF-IDF + Naive Bayes or logistic regression) on section-labelled articles plus hand labels, as discussed on 2026-12-23.
- Events are still grouped only from Telangana articles (`analyse.py`), so national and world articles appear as articles, not yet as stories. Dropping that filter is the next pipeline step.

## Changed 2026-12-25 (the owner's wish)
- **Areas:** All, India, States, World. **India includes the news of its states.** States opens one collection for each state (`backend/src/utils/states.js`).
- **How a state is found:** first the section in the link (`/states/kerala`, `/city/lucknow`), then the first state or city in the headline. For Telangana the excerpt counts too. For sports and films only the link decides ("Mumbai Indians" is not news of Maharashtra). "Delhi" alone often means the government, so it needs a hint such as "Delhi airport".
- **A story** belongs to a state if more than half of its state articles name it; otherwise it is national.
- **Topic `war` added.** A story takes a topic only if at least a quarter of its articles have it. Before, one article in 43 made a war "crime".
- Filters: `area=state&state=Kerala`. `/api/labels` lists the states with their number of stories.
- Not tested against labels made by hand. Rules only.
