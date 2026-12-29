# Person 3: Token, roles and saved stories

> **Guide.** *What:* The two middlewares that protect routes, and saved stories as the example. *Use it when* you are person 3. *Watch out:* read [0-Everyone.md](0-Everyone.md) first; learn 401 and 403 well.

**Say first:** "I explain how the server knows who you are, what you are allowed to do, and how a user saves stories."

**Remember three things:**

1. **Authentication** = who are you? **Authorization** = what may you do?
2. The token says **who**, the URL says **what**.
3. 401 = I don't know you. 403 = you may not.

## How a route is protected

```js
router.get('/', authenticateToken, authorizeRoles(['admin']), getAllUsers)
```

Read from left to right, like doors: token, role, then the work. If one door stays closed, the next ones are never reached.

**Why middleware and not a check in each controller?** Eleven routes need a login. We write the check once and use it eleven times.

## `authenticateToken.js`: who are you?

The website sends: `Authorization: Bearer eyJhbGci...`

| Code | What it does | Why |
|---|---|---|
| `req.header('Authorization')` | takes the header | the token travels there |
| `authHeader?.split(' ')[1]` | splits at the space, takes the second part | we want the token without the word "Bearer" |
| `?.` | stops if there is no header | without it, a request with no header gives an error 500 instead of a clear 401 |
| `if (!token)` → 401 | no token | we don't know who it is |
| `jwt.verify(token, JWT_SECRET, ...)` | is it from us, and still valid? | anybody can write a token, but only we know the secret |
| expired → 401 | log in again | the user was known, but the time is over |
| false → 403 | refused | somebody changed or invented it |
| `req.user = payload` | keeps id and role | the next functions need them |
| `next()` | go on | without it the request hangs forever |

## `roleAuthorization.js`: what may you do?

`authorizeRoles(['admin'])` **returns** the middleware.

**Why a function that returns a function?** So we can choose the roles for each route: `['admin']` here, `['admin', 'user']` somewhere else. One file for all cases.

## What is inside a token?

`header.payload.signature`

| Part | Contains |
|---|---|
| header | how it was signed |
| payload | `{id, role, iat, exp}`: who, role, made when, valid until |
| signature | made with our secret. Change one letter of the payload, and it no longer fits |

## Saved stories: the token in use

| Method and URL | Function | Does |
|---|---|---|
| GET `/api/users/saved` | `getSavedEvents` | shows my list |
| POST `/api/users/saved/:eventId` | `saveEvent` | adds one |
| DELETE `/api/users/saved/:eventId` | `removeSavedEvent` | removes one |

**`saveEvent`, step by step:**

| Code | What it does | Why |
|---|---|---|
| `Event.findById(req.params.eventId)` | does the story exist? | else we would save an id that leads nowhere |
| `req.user.id` | whose list | from the token, so nobody can change another person's list |
| `{$addToSet: {savedEvents: ...}}` | adds the id, never twice | with `$push`, two clicks would save it twice |
| `{$pull: {savedEvents: ...}}` | (in `removeSavedEvent`) takes it out | no need to load and rewrite the list |

`getSavedEvents` then uses `Event.find({_id: {$in: user.savedEvents}})`: all events whose id is in my list.

**Why save only the id and not the whole story?** A copy gets old when new articles arrive. With the id we always show the newest state.

## Show it live (Postman)

1. GET `/api/users/profile` without a token: 401.
2. Authorization → Bearer Token → paste it: your profile.
3. Change one letter of the token: 403.
4. GET `/api/users` as a normal user: 403. As admin: all users.
5. On the website: press Save on a story, then open the account page.

## Questions

**Can people read the payload?** Yes, but not change it. So we never put a password in it.

**How does logout work?** The website deletes the token. The server keeps no list of tokens.

**What is the weak point?** A stolen token works until it runs out. That is why it lasts only one hour.

**An admin changed my role. Why don't I see it?** The role is written in the token. Log in again to get a new one.

**Where is the token kept?** In the browser's `localStorage`. The website adds it to each request.

**A saved story is gone. Why?** The daily update can give a story a new id. `find` returns only what exists, so the list skips it.

**Hand over:** "The door is guarded. Next: what is behind it."
