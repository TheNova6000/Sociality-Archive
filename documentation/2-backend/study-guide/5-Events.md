# Person 5: Events and filters

> **Guide.** *What:* The news stories: filtering, sorting, pages, Your Feed, one story. *Use it when* you are person 5. *Watch out:* read [0-Everyone.md](0-Everyone.md) first; practise the filter object.

**Say first:** "I explain the heart of the project: news events, how we filter and sort them, and how the same code gives each user a feed."

**Remember three things:**

1. An **event** is one story. Many **articles** belong to it.
2. We start with an empty filter and add only what was asked.
3. The home page, the day page and Your Feed all use **one** function: `getAllEvents`.

## `getAllEvents`, step by step

`GET /api/events?day=2026-12-24&kind=stories&topic=sports&page=2`

**Step 1: the filter**

```js
const filter = {}
if (topic) {
  filter.topic = topic
}
```

**Why start empty?** `find({})` means "everything". Each `if` makes it smaller. Without the `if`, a topic that nobody asked for would also be part of the search.

**Step 2: the day**

| Code | What it does | Why |
|---|---|---|
| `T00:00:00+05:30` | midnight **in India** | the database has UTC time, 5 h 30 min behind India |
| `toISOString()` | changes it to UTC | so we compare the same kind of time |
| `isNaN(start)` → 400 | not a real date | else we would search with nonsense |
| `$gte` start, `$lt` end | from midnight until just before the next midnight | an event at exactly midnight belongs to one day, never to two |

*By hand:* 24 December in India = 23 December 18:30 to 24 December 18:30 UTC.

**Step 3: the kind**

| `kind` | Filter | Meaning |
|---|---|---|
| `stories` | `size: {$gte: 2}` | two or more articles |
| `singles` | `size: 1` | one article |
| `onepaper` | also `support.owners: 1` | several articles, all from one paper |

**Step 4: sorting and pages**

| Code | What it does | Why |
|---|---|---|
| `countDocuments(filter)` | counts all that fit | the website shows how many are left |
| `.select('-bundles -pieces -why')` | leaves out long fields | the list needs only headlines, so it loads faster |
| `.sort({last: -1, _id: 1})` | newest first | `_id` decides when two are equal; else one could appear on two pages |
| `.skip((page - 1) * limit)` | jumps over earlier pages | page 3: (3 − 1) × 10 = skip 20 |
| `.limit(limit)` | takes 10 | there are over 26,000 events; all at once would be slow |

## Your Feed: why is there no extra code?

The website reads the user's tags from `/api/users/profile` and makes one button for each. A click calls the same function:

| Button | Request |
|---|---|
| Tech | `/api/events?day=2026-12-29&kind=stories&topic=tech` |
| India | `/api/events?day=2026-12-29&kind=stories&area=national` |

**Why?** A second function would be the same code twice. If we fixed one, we could forget the other.

## The other functions

| Function | Mongoose | Why |
|---|---|---|
| `getLatestEvent` | `findOne().sort({last: -1})` | the home page starts with the newest day that has news |
| `getFilters` | `distinct('topic')` | each topic once, for the buttons; new topics appear by themselves |
| `getEventById` | `findById`, then `Article.find({event: ...})` | the story and all its articles |

## `Event.js`: what are the fields?

| Field | Meaning |
|---|---|
| `first`, `last` | time of the first and the newest article |
| `size` | number of articles |
| `topic`, `area`, `state` | like sports, national, Kerala |
| `papers`, `support` | which papers reported it |
| `bundles`, `pieces`, `why`, `about`, `news` | results of our Python program for the story page |

`type: Object` means "any shape". **Why?** These parts look different in each story.

## Show it live

1. `http://localhost:3000/api/events?topic=sports`
2. The same with `&page=2`: other stories.
3. `http://localhost:3000/api/events?day=2026-12-24&kind=stories`
4. Copy an `_id`: `http://localhost:3000/api/events/<id>`
5. On the website: Your Feed, first Tech, then India.

## Questions

**Why `$in` for national?** News from Kerala is also news from India: `{$in: ['national', 'state']}` means "one of these".

**Why are the articles not inside the event?** One document may have at most 16 MB, and we also search single articles.

**How do they belong together?** Each article has a field `event` with the event's id. One event, many articles.

**Who groups the articles?** Our Python program, once a day, by comparing the texts. The backend only reads the result.

**Can the grouping be wrong?** Yes. It is automatic, and some articles land in the wrong story.

**Hand over:** "Next: the single articles and the search."
