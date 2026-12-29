# Person 6: Articles, search and calendar

> **Guide.** *What:* The list of articles, the search, the calendar and the counts. *Use it when* you are person 6. *Watch out:* read [0-Everyone.md](0-Everyone.md) first; practise the search filter.

**Say first:** "I explain the articles: how to search them, and how the calendar counts them."

**Remember three things:**

1. An **article** is one report from one paper. Its `_id` is its link.
2. Search: the title must contain **every** word, big or small letters don't matter.
3. The database has UTC time; people in India need Indian time.

## `searchArticles`: `GET /api/articles/search?q=Hyderabad metro`

| Code | What it does | Why | Without it |
|---|---|---|---|
| `const {q = ''} = req.query` | takes the search text; empty if missing | | `q.replace` fails: error 500 |
| `q.replace(...)` | removes signs like `(` and `*` | they are commands in a regex | a search for `(` gives an error 500 |
| `if (!text)` → 400 | nothing to search | | an empty search finds everything |
| `text.split(/\s+/)` | `['Hyderabad', 'metro']` | we check each word alone | only titles with exactly "Hyderabad metro" are found |
| `words.map(...)` | one condition for each word | any number of words works | |
| `.sort({published: -1})` | newest first | news should be new | a random order |
| `.limit(20)` | 20 results | nobody reads thousands | slow |

The filter then looks like this:

```js
{
  $and: [
    {title: {$regex: 'Hyderabad', $options: 'i'}},
    {title: {$regex: 'metro', $options: 'i'}},
  ]
}
```

| Word | Meaning |
|---|---|
| `$regex` | the title contains these letters |
| `$options: 'i'` | ignore capital letters |
| `$and` | all conditions must be true |

*Example:* "Metro work begins in Hyderabad" is found, although the words stand in another order.

## `getCalendar`: `GET /api/articles/calendar/2026-12`

| Code | What it does | Why |
|---|---|---|
| `.select('published -_id')` | loads only the time; the minus leaves out `_id` | `_id` is the long link. Without the links, December needs 1 second instead of 2 to 4 |
| `+ 330 * 60 * 1000` | adds 330 minutes = 5 h 30 min | UTC to Indian time |
| `.slice(0, 10)` | `2026-12-24T00:30:00` → `2026-12-24` | we need the day, not the hour |
| 32 days, then `startsWith(month)` | takes a little too much, then keeps only this month | months have 28 to 31 days; so we need no special rule |

The counting line:

```js
days[day] = (days[day] || 0) + 1
```

**Why `|| 0`?** For the first article of a day there is no number yet. Then we start at 0.

*By hand:* 23 December 19:00 UTC + 5:30 = 24 December 00:30 in India. It counts for the 24th. Without the 330 minutes it would be on the wrong day.

Result: `{"2026-12-23": 4009, "2026-12-24": 5979}`

## The other functions

| Function | Does | Why |
|---|---|---|
| `getAllArticles` | newest articles, 20 on a page, by topic or state | the same idea as events |
| `getStats` | `countDocuments()` for articles and events | the numbers on the home page |

## `Article.js`: why these fields?

| Field | Why |
|---|---|
| `_id` = the link | a link exists once, so no article is saved twice |
| `published` | UTC time as text; this form sorts correctly |
| `source`, `owner` | the paper, and the company behind it |
| `event` | the id of its story: this connects both collections |
| `place` | its position in the story |

## Show it live

1. `http://localhost:3000/api/articles/search?q=hyderabad metro`
2. The same with `HYDERABAD METRO`: the same number of results.
3. `http://localhost:3000/api/articles/search?q=`: 400.
4. `http://localhost:3000/api/articles/calendar/2026-12`
5. Search page and calendar on the website.

## Questions

**What is a regex?** A pattern for finding text.

**Why does "art" also find "party"?** We look for the letters anywhere, not for whole words. It is a known limit.

**Is this search fast?** It reads every title. That is fine for 41,000 articles. For millions we would use a text index.

**What is a text index?** A list from each word to its articles, like the index at the end of a book.

**Why save UTC and not Indian time?** UTC is the same everywhere. We change it only when we need the Indian day.

**Do you copy the articles?** No. We keep the headline, a short excerpt and the link. The reader opens the original page.

**Close the presentation:** "So a request goes from the route, through the middleware, to the controller and the model, and comes back from MongoDB Atlas as JSON. Thank you."
