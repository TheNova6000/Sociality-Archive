// Register, login, own account and admin routes. The User model is kept in memory here,
// so no account is made in Atlas.   Run:  node --test backend-tests/users.test.js
process.env.JWT_SECRET = 'only-for-tests'
const assert = require('node:assert/strict')
const {after, before, test} = require('node:test')
const need = name => require('../backend/node_modules/' + name)
const express = need('express')
const jwt = need('jsonwebtoken')
const {saved} = require('./memoryUsers')
const Event = require('../backend/src/models/Event')

// Two events in memory, enough for saving
const events = [{_id: 'aaa', title: 'One', last: '1'}, {_id: 'bbb', title: 'Two', last: '2'}]
Event.findById = async id => events.find(e => e._id === id) || null
Event.find = ({_id}) => ({select: () => ({sort: async () => events.filter(e => _id.$in.includes(e._id))})})

let server, base
before(async () => {
  const app = express()
  app.use(express.json())
  app.use('/api/auth', require('../backend/src/routes/authRoutes'))
  app.use('/api/users', require('../backend/src/routes/userRoutes'))
  await new Promise(ready => { server = app.listen(0, '127.0.0.1', ready) })
  base = `http://127.0.0.1:${server.address().port}/api`
})
after(() => { server.close(); server.closeAllConnections() })

const call = async (method, path, body, token) => {
  const reply = await fetch(base + path, {
    method,
    headers: {...(body && {'Content-Type': 'application/json'}), ...(token && {Authorization: `Bearer ${token}`})},
    body: body && JSON.stringify(body),
  })
  return {status: reply.status, body: await reply.json()}
}
const asha = {name: 'Asha', email: 'Asha@Example.com', password: 'long password', topics: ['tech'], areas: ['national']}
const login = async (email, password) => (await call('POST', '/auth/login', {email, password})).body.token

test('register: saved with a hash; wrong input and a second time are refused', async () => {
  assert.equal((await call('POST', '/auth/register', {...asha, role: 'admin'})).status, 201)
  const [user] = saved.values()
  assert.match(user.password, /^\$2/)
  assert.equal(user.role, 'user', 'nobody can make themselves admin')
  assert.equal((await call('POST', '/auth/register', asha)).status, 400)
  assert.equal((await call('POST', '/auth/register', {name: 'Bala'})).status, 400)
  assert.equal((await call('POST', '/auth/register', {...asha, email: 'b@b.in', password: 'short'})).status, 400)
  assert.equal((await call('POST', '/auth/register', {...asha, email: 'b@b.in', name: 'B'})).status, 400)
  assert.equal((await call('POST', '/auth/register', {...asha, email: 'b@b.in', topics: []})).status, 400)
  assert.equal((await call('POST', '/auth/register', {...asha, email: 'b@b.in', areas: ['moon']})).status, 400)
})

test('login: a token for the right password only', async () => {
  const right = await call('POST', '/auth/login', {email: 'asha@example.com', password: asha.password})
  assert.equal(right.status, 200)
  assert.equal(jwt.verify(right.body.token, 'only-for-tests').role, 'user')
  assert.equal((await call('POST', '/auth/login', {email: 'asha@example.com', password: 'wrong'})).status, 400)
  assert.equal((await call('POST', '/auth/login', {email: 'no@one.in', password: 'wrong'})).status, 400)
  assert.equal((await call('POST', '/auth/login', {email: {$ne: null}, password: asha.password})).status, 400)
})

test('own account: token needed; the password is never sent', async () => {
  const token = await login('asha@example.com', asha.password)
  assert.equal((await call('GET', '/users/profile')).status, 401)
  assert.equal((await call('GET', '/users/profile', null, 'nonsense')).status, 403)
  const old = jwt.sign({id: 1}, 'only-for-tests', {expiresIn: -1})
  assert.deepEqual(await call('GET', '/users/profile', null, old), {status: 401, body: {message: 'Token Expired'}})
  const me = await call('GET', '/users/profile', null, token)
  assert.equal(me.body.name, 'Asha')
  assert.ok(!('password' in me.body))
  assert.equal((await call('PUT', '/users/profile', {name: 'Asha K'}, token)).body.name, 'Asha K')
  assert.equal((await call('PUT', '/users/change-password', {currentPassword: 'wrong', newPassword: 'another one'}, token)).status, 400)
  assert.equal((await call('PUT', '/users/change-password', {currentPassword: asha.password, newPassword: 'another one'}, token)).status, 200)
  assert.ok(await login('asha@example.com', 'another one'))
})

test('tags can be changed, but not emptied; the name stays', async () => {
  const token = await login('asha@example.com', 'another one')
  const changed = await call('PUT', '/users/profile', {topics: ['sports', 'health'], areas: ['international']}, token)
  assert.deepEqual([changed.body.topics, changed.body.areas, changed.body.name], [['sports', 'health'], ['international'], 'Asha K'])
  assert.equal((await call('PUT', '/users/profile', {topics: [], areas: ['national']}, token)).status, 400)
})

test('saved events: add once, list, remove; token and a real event needed', async () => {
  const token = await login('asha@example.com', 'another one')
  assert.equal((await call('POST', '/users/saved/aaa')).status, 401)
  assert.equal((await call('POST', '/users/saved/zzz', null, token)).status, 404)
  await call('POST', '/users/saved/aaa', null, token)
  await call('POST', '/users/saved/bbb', null, token)
  assert.deepEqual((await call('POST', '/users/saved/aaa', null, token)).body, {savedEvents: ['aaa', 'bbb']})
  assert.equal((await call('GET', '/users/saved', null, token)).body.count, 2)
  assert.deepEqual((await call('DELETE', '/users/saved/aaa', null, token)).body, {savedEvents: ['bbb']})
})

test('admin routes: 403 for a user, open for an admin', async () => {
  const token = await login('asha@example.com', 'another one')
  assert.equal((await call('GET', '/users', null, token)).status, 403)
  await call('POST', '/auth/register', {...asha, name: 'Admin', email: 'admin@example.com', password: 'admin password'})
  const admin = [...saved.values()].find(u => u.name === 'Admin')
  admin.role = 'admin' // in real life: changed by hand in Atlas
  const adminToken = await login('admin@example.com', 'admin password')
  const all = await call('GET', '/users', null, adminToken)
  assert.equal(all.body.count, 2)
  assert.ok(all.body.users.every(u => !('password' in u)))
  const id = all.body.users.find(u => u.name === 'Asha K')._id
  assert.equal((await call('GET', `/users/${id}`, null, adminToken)).status, 200)
  assert.equal((await call('PUT', `/users/${id}`, {role: 'king'}, adminToken)).status, 400)
  assert.equal((await call('PUT', `/users/${id}`, {isActive: false}, adminToken)).body.isActive, false)
  assert.equal((await call('POST', '/auth/login', {email: 'asha@example.com', password: 'another one'})).status, 403)
  assert.equal((await call('DELETE', `/users/${id}`, null, adminToken)).status, 200)
  assert.equal((await call('GET', `/users/${id}`, null, adminToken)).status, 404)
})
