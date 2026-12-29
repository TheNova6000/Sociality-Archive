# Backend folders (sir's style) [generality]

> **Guide.** *What:* Which backend folder holds what. *Use it when* you add a route, model or service. *Watch out:* controllers do not touch the database directly.

> **Replaced on 2026-12-29:** the backend was rewritten in the style of the course (JWT, bcryptjs, controllers use the models directly). The code described here is in `data/old/backend-mvc-atlas-2026-12-29/`. Today: [study guide](../2-backend/study-guide/0-Everyone.md).

2026-12-24. The real backend (`backend/src`) was moved from flat files into the folder layout the course uses. Asked for by the owner's teacher.
**Nothing the API answers changed**: only where the code lives.

```
src/server.js            start: connect to Atlas, load the articles for search, listen
src/app.js               build Express: app.locals, routes, then 404 + error middlewares
src/config/db.js         Atlas connection from .env            (was connect.js)
src/routes/              URL + method -> controller function, no logic
  authRoutes.js   /api/auth/...           dayRoutes.js    /api/days/:day, /api/days/:day/events
  eventRoutes.js  /api/events, /:id       searchRoutes.js /api/search
  infoRoutes.js   /api/latest, /api/months/:month, /api/labels, /api/stats
src/controllers/         read req, ask the model, send res      (were the route bodies in app.js and auth.js)
  authController.js  dayController.js  eventController.js  searchController.js  infoController.js
src/models/              Mongoose: one schema per collection, then the functions that use them
  Article.js  Event.js  Stat.js       schemas of the archive (written by the analysis, only read here)
  User.js  Session.js                 schemas of accounts (the only writes)
  archive.js   reads events + articles
  accounts.js  users + sessions
  store.js     both together = req.app.locals.store
src/middlewares/         authMiddleware.js (JSON only, requireLogin -> req.user), errorMiddleware.js (404, errors)
src/services/            search.js (the C++ program), records.js (analysis files -> records), importer.js (records -> Atlas)
src/utils/               validate.js, errors.js, days.js, topics.js, password.js, session.js
src/scripts/import.js    npm run import
```

**How controllers reach the database.** The sir's examples `require` the Mongoose model inside the controller.
Here the tests need a stand-in database (`test/fakeStore.js`), so `app.js` puts
`store`, `search`, `links`, `now`, `secure` on `app.locals`, and every controller reads `req.app.locals.store`.
This is Express's own place for app-wide values, and it keeps the tests running without Atlas.
**Only Mongoose** (owner, 2026-12-24): the `mongodb` driver was removed from package.json; every query goes through a model.
Archive schemas use `strict: false`, because the Python analysis adds fields (support, bundles, timeline, drift...) the API passes on untouched;
`.lean()` returns plain objects, the same shape as the local files. `versionKey: false` so no `__v` is added; `autoIndex: false`,
indexes are built on purpose (`setUpAccounts` for users/sessions, `importRecords` for the archive), as before.

**Since 2026-12-29 Atlas only.** The local mode (`--local`, `memoryStore`) is gone from `src`; the study guide per person is in `../2-backend/study-guide/`.

**Checks.** 16/16 backend tests before and after. The old code (backup `data/backend-src-2026-12-24-before-restructure/`)
and the new code ran side by side on the same local data: 28 requests (lists, filters, one story, days, calendar,
search, every 400/404 case) gave byte-identical answers, and the account flow (register, me, rename, 415, broken JSON, wrong password, delete) matched.
