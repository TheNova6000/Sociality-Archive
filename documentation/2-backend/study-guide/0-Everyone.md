# Backend study guide: read this first

> **Guide.** *What:* What all six must know. *Use it when* you prepare for the presentation. *Watch out:* read this and your own part, with the code open beside it.

## How to study (about one hour)

1. Read this part once.
2. Read your own part with your code file open. Find every line in the file.
3. Close the guide and explain your file aloud. Where you get stuck, read the **Why** column again.
4. Do your demo steps once.

Don't learn sentences by heart. If you know **why** a line is there, you can answer any question about it.

## 1. The project in 30 seconds

> "Many papers report the same happening. Sociality puts those articles together into one **event**. Our backend is an Express API. It reads the news from MongoDB Atlas, and users can register, log in, choose tags and save stories."

## 2. Who explains what

| Person | Part | Files in `backend/src` |
|---|---|---|
| 1 | Server and routes | `server.js`, `routes/` |
| 2 | Register and login | `authController.js`, `User.js` |
| 3 | Token, roles, saved stories | both files in `middlewares/`, "Saved events" in `userController.js` |
| 4 | Managing users, tags | the rest of `userController.js` |
| 5 | Events and filters | `eventController.js`, `Event.js` |
| 6 | Articles, search, calendar | `articleController.js`, `Article.js` |

## 3. One request, from start to end

Think of a restaurant:

| Step | File | In the restaurant |
|---|---|---|
| 1 | `server.js` | the building: open the door, find the right section |
| 2 | `routes/` | the menu: this URL means this dish |
| 3 | `middlewares/` | the guard: may you come in? |
| 4 | `controllers/` | the cook: does the work |
| 5 | `models/` | the store room: gets things from MongoDB |
| 6 | JSON answer | the plate that comes back |

## 4. Why did we build it this way?

| We use | Why | Without it |
|---|---|---|
| **MVC folders** | each file has one job, so you know where to look | one huge file that nobody can read |
| **Express** | gives us routes and middleware | we would compare every URL by hand |
| **MongoDB** | an event has lists of different length; they fit in one document | several SQL tables, joined for each story |
| **Atlas** | the database is online, the same for everybody | it would exist on one laptop only |
| **Mongoose** | a schema checks the data before saving | wrong data could be saved, like a user without email |
| **JWT** | the server knows who is asking, without asking for the password again | log in for each click |
| **bcryptjs** | passwords are saved as a hash | whoever sees the database sees all passwords |
| **dotenv** | secrets are in `.env`, not in the code | the password is visible to everybody who gets the code |

## 5. Patterns you see in every controller

```js
const getUserById = async (req, res) => {
  try {
    const user = await User.findById(req.params.id).select('-password')
    if (!user) {
      return res.status(404).json({message: 'User not found'})
    }
    res.status(200).json(user)
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}
```

| Code | Why | Without it |
|---|---|---|
| `async` / `await` | the database needs time; we wait for the result | `user` would be a promise, not a user |
| `try` / `catch` | the database can fail | the user gets no clear message |
| `if (!user)` | the id may not exist | we would answer 200 with `null` |
| `return` before `res` | stop here | the code goes on and tries to answer twice, which is an error |

| Where data comes in | Example |
|---|---|
| `req.params` | `/users/5` → `req.params.id` is `5` |
| `req.query` | `/events?page=2` → `req.query.page` is `2` |
| `req.body` | the JSON sent with POST or PUT |
| `req.user` | id and role from the token |

## 6. Status codes, and why not always 200?

The code tells the website what happened, before it reads the text.

| Code | Meaning | Example |
|---|---|---|
| 200 / 201 | fine / created | news list / new account |
| 400 | **you** sent something wrong | no email |
| 401 | I don't know who you are | no token |
| 403 | you are not allowed | normal user opens the user list |
| 404 | it does not exist | unknown event |
| 500 | **our** side failed | database error |

## 7. All URLs

| Method | URL | Who may use it | Person |
|---|---|---|---|
| POST | `/api/auth/register` | everybody | 2 |
| POST | `/api/auth/login` | everybody | 2 |
| GET | `/api/users/profile` | logged in | 4 |
| PUT | `/api/users/profile` | logged in | 4 |
| PUT | `/api/users/change-password` | logged in | 4 |
| DELETE | `/api/users/profile` | logged in | 4 |
| GET | `/api/users/saved` | logged in | 3 |
| POST | `/api/users/saved/:eventId` | logged in | 3 |
| DELETE | `/api/users/saved/:eventId` | logged in | 3 |
| GET | `/api/users` | admin | 4 |
| GET | `/api/users/:id` | admin | 4 |
| PUT | `/api/users/:id` | admin | 4 |
| DELETE | `/api/users/:id` | admin | 4 |
| GET | `/api/events` | everybody | 5 |
| GET | `/api/events/latest` | everybody | 5 |
| GET | `/api/events/filters` | everybody | 5 |
| GET | `/api/events/:id` | everybody | 5 |
| GET | `/api/articles` | everybody | 6 |
| GET | `/api/articles/search` | everybody | 6 |
| GET | `/api/articles/calendar/:month` | everybody | 6 |
| GET | `/api/articles/stats` | everybody | 6 |

## 8. The demo as a story

1. Without an account: everybody can read the news.
2. Sign up and choose tags, like Tech and India.
3. Your Feed: the button Tech shows only tech news, the button India only news from India.
4. Save a story and show it on the account page.
5. Log in as a second user with other tags: other buttons, other saved stories.

**Before it:** internet on, `npm start` in `backend`, wait for `Server running`, then `npm run dev` in `website`. One account needs `role: admin` in Atlas.

## 9. Questions anybody may get

**Why do you need authentication?** News is public and needs no login. But tags and saved stories belong to one person, so the server must know who is asking.

**Where does the news come from?** A Python program collects the articles, groups them and saves them in Atlas. The backend only reads them.

**What is REST?** The URL names the thing (`/users`), the method says what to do: GET read, POST create, PUT change, DELETE remove.

**Where is the V of MVC?** We send JSON. The React website shows it.

**What would you improve?** Confirm the email, "forgot password", and comments under stories.

**Who wrote the code?** Say it honestly: with the help of an AI assistant. Then show that you understand it.

**You don't know an answer?** Say: "I am not sure, but I would look in this file," and open it.
