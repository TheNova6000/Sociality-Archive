# Survey and plan: database and API

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-20. Written before building. [excerpt] = read in search excerpts of the official page, not the whole page.

## What we learned
| Finding | Source | What we do |
|---|---|---|
| One document can't be larger than 16 MB, and arrays that grow without limit are a known mistake | [MongoDB manual](https://www.mongodb.com/docs/manual/data-modeling/design-antipatterns/unbounded-arrays/) [excerpt] | Keep articles in their own collection |
| Arrays with a known small size are fine inside a document | [MongoDB blog](https://www.mongodb.com/company/blog/technical/cost-optimization-with-optimal-document-size) [excerpt] | Support, timeline and change stay inside the event |
| Never trust what the user sends | [Express security guide](https://expressjs.com/en/advanced/best-practice-security/) [excerpt] | Check every query value is plain text, and in range, before using it |
| Express 5 sends errors from `async` routes to the error handler by itself | [Express database guide](https://expressjs.com/en/guide/database-integration/) [excerpt] | One error handler. It hides details from the visitor |

## Options compared
| Choice | Options | Pick | Why |
|---|---|---|---|
| Where articles live | Inside the event / own collection | **Own collection** | Events can grow; search also needs single articles |
| Database library | Mongoose / official driver | **Official driver** | One less layer to explain. Python already checks the data |
| Search | Atlas Search / our C++ program | **Our C++ program** | It is our DSA part |
| Joining C++ | Start it per search / keep it running | **Keep it running** | Starting again would rebuild the index every time |

## Collections
- `events`: `_id`, title, first, last, support, bundles, timeline, drift, number of articles. Index on `last`.
- `articles`: `_id` (link), event, title, excerpt, published, source, owner. Index on `event`.

## Safety
- The password lives only in `.env`, which is ignored by git.
- The API only reads. A separate import script writes.
- The database user is named `admin`. For the running API, a read-only user would be safer. **Sri Krishna can add one in Atlas under Database Access.**

## Next
Tests are in [prereg-011-api.md](prereg-011-api.md).
