// The news routes on the real Atlas data. It only reads. Start the backend first, then:
// node --test backend-tests/news.test.js        (another port: PORT=3102)
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const {test} = require('node:test')

const base = `http://localhost:${process.env.PORT || 3000}/api`
const analysis = JSON.parse(fs.readFileSync(path.join(__dirname, '../data/events.json'), 'utf8')).events
const get = async url => {
  const reply = await fetch(base + url)
  return {status: reply.status, body: await reply.json()}
}
const day = '2026-12-24'
const from = '2026-12-23T18:30:00', to = '2026-12-24T18:30:00' // this day in India, in UTC
const ofDay = analysis.filter(e => e.last >= from && e.last < to)

test('a day: the right number of events of each kind, on pages without repeats', async () => {
  const wanted = {
    stories: ofDay.filter(e => e.articles.length >= 2),
    singles: ofDay.filter(e => e.articles.length === 1),
    onepaper: ofDay.filter(e => e.articles.length >= 2 && e.support.owners === 1),
  }
  for (const [kind, list] of Object.entries(wanted)) assert.equal((await get(`/events?day=${day}&kind=${kind}`)).body.total, list.length, kind)
  const pages = Math.ceil(wanted.stories.length / 10)
  const replies = await Promise.all(Array.from({length: pages}, (_, i) => get(`/events?day=${day}&kind=stories&page=${i + 1}`)))
  const seen = replies.flatMap(r => r.body.events)
  assert.deepEqual(seen.map(e => e.title).sort(), wanted.stories.map(e => e.title).sort())
  for (let i = 1; i < seen.length; i++) assert.ok(seen[i - 1].support.owners >= seen[i].support.owners)
})

test('one event has everything the story page needs', async () => {
  const list = (await get(`/events?day=${day}&kind=stories`)).body.events
  for (const {_id, title} of list) {
    const {event, articles} = (await get(`/events/${_id}`)).body
    const original = analysis.find(e => e.title === title && e.first === event.first)
    for (const key of ['title', 'first', 'last', 'support', 'bundles', 'about', 'pieces', 'why']) assert.deepEqual(event[key] ?? null, original[key], key)
    assert.deepEqual(articles.map(a => a._id), original.articles.map(a => a.url))
    assert.equal(event.size, articles.length)
  }
})

test('filters', async () => {
  const {topics, states} = (await get('/events/filters')).body
  assert.ok(topics.includes('sports') && states.includes('Telangana') && !states.includes(null))
  assert.ok((await get('/events?topic=sports')).body.events.every(e => e.topic === 'sports'))
  assert.ok((await get('/events?area=state&state=Kerala')).body.events.every(e => e.state === 'Kerala'))
  assert.ok((await get('/events?area=national')).body.total > (await get('/events?area=state')).body.total)
})

test('search: every word, any capitals; strange input does no harm', async () => {
  for (const q of ['hyderabad metro', 'HYDERABAD Metro', 'c++ (', '$ne', 'a.*b']) {
    const {status, body} = await get(`/articles/search?q=${encodeURIComponent(q)}`)
    assert.equal(status, 200, q)
    const words = q.toLowerCase().match(/[a-z]+/g)
    assert.ok(body.articles.every(a => words.every(w => a.title.toLowerCase().includes(w))), q)
  }
  assert.equal((await get('/articles/search?q=')).status, 400)
  assert.equal((await get('/articles/search?q=%2B%2B')).status, 400)
})

test('calendar, newest event, counts and mistakes', async () => {
  const {days} = (await get('/articles/calendar/2026-12')).body
  assert.ok(Object.keys(days).every(d => d.startsWith('2026-12-')) && days[day] > 100)
  const newest = analysis.reduce((a, b) => (a.last > b.last ? a : b))
  assert.equal((await get('/events/latest')).body.last, newest.last)
  assert.equal((await get('/articles/stats')).body.events, analysis.length)
  assert.equal((await get('/articles?topic=sports')).body.articles.length, 20)
  assert.equal((await get('/events/unknown')).status, 404)
  assert.equal((await get('/events?day=yesterday')).status, 400)
  assert.equal((await get('/articles/calendar/abc')).status, 400)
  assert.equal((await get('/nothing')).status, 404)
})
