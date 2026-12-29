# Person 1: Server and routes

> **Guide.** *What:* How the server starts and how a URL finds its function. *Use it when* you are person 1. *Watch out:* read [0-Everyone.md](0-Everyone.md) first.

**Say first:** "I explain how our server starts, connects to MongoDB Atlas, and sends each request to the right function."

**Remember three things:**

1. Express reads `server.js` from **top to bottom**, so the order matters.
2. First the database, then the server.
3. A route file only says *which URL calls which function*. It does no work itself.

## `server.js`, line by line

| Code | What it does | Why | Without it |
|---|---|---|---|
| `require('dotenv').config(...)` | reads `.env` into `process.env` | secrets stay out of the code | no database address, no connection |
| `dns.setServers(...)` | uses the DNS servers from `.env`, if there are any | on some laptops Node can't find the address of Atlas | on those laptops: `querySrv ECONNREFUSED`; on all others nothing changes |
| `const app = express()` | makes the app | everything else is added to it | nothing to start |
| `app.use(express.json())` | turns the JSON text into `req.body` | a request arrives as plain text | `req.body` is `undefined`, login fails |
| `app.use('/api/auth', authRoutes)` | URLs that start so go to that file | one file for each topic | all routes in one long file |
| the 404 part | answers when no route matched | the user gets a clear message | Express sends its own HTML page |
| `(err, req, res, next)` | catches errors like broken JSON | one place for them; we write them in our log | the user sees an error page with details |
| `mongoose.connect(...)` | connects to Atlas | the models need it | every query waits and then fails |
| `app.listen(PORT, ...)` | starts to accept requests | it stands inside `.then`, so the database is ready | the first users would get errors |

## Why this order?

```
1. express.json()     first: the controllers need req.body
2. the routes
3. 404                after all routes: it matches everything
4. error handler      last: it catches what went wrong before
```

If the 404 stood first, **every** page would be "Route not found".

## `routes/`: why split them?

```js
router.get('/', getAllEvents)
router.get('/latest', getLatestEvent)
router.get('/filters', getFilters)
router.get('/:id', getEventById)
```

`server.js` gives the first half (`/api/events`), this file the second (`/latest`). Together: `/api/events/latest`.

**Why is `/:id` last?** `:id` accepts any word. If it stood first, `/latest` would be read as an id, and the answer would be "Event not found".

## Show it live

1. `npm start`: show the two lines `MongoDB connected` and `Server running`.
2. `http://localhost:3000/api/events`: JSON from Atlas.
3. `http://localhost:3000/api/hello`: 404.

## Questions

**What is DNS?** The phone book of the internet: it turns a name like `cluster.mongodb.net` into an address. The setting is optional; without `DNS_SERVERS` in `.env` this line does nothing.

**What is middleware?** A function between the request and the answer. It either answers itself or calls `next()` to go on.

**Which middlewares do you use?** Built-in: `express.json()`. Our own: `authenticateToken` and `authorizeRoles` (person 3).

**How does Express know the error handler?** It has four parameters. That is why `next` stands there, although we don't use it.

**What are `.then` and `.catch`?** `connect` gives a promise, a result that comes later. `.then` runs if it worked, `.catch` if not.

**What does `process.env.PORT || 3000` mean?** Use the port from `.env`; if there is none, 3000. A hosting company often gives its own port.

**Why the folder `src`?** Our code stays apart from `node_modules`, which npm makes.

**Hand over:** "The server runs. Next: how a user registers and logs in."
