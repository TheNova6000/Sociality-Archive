# Person 2: Register and login

> **Guide.** *What:* How an account is made and how a user gets a token. *Use it when* you are person 2. *Watch out:* read [0-Everyone.md](0-Everyone.md) first. Accounts you make are saved in the real database.

**Say first:** "I explain how a user registers, how we protect the password, and how login gives a token."

**Remember three things:**

1. We save a **hash**, never the password.
2. Login gives a **token**, so the user need not send the password again.
3. We never trust what the user sends. We check it first.

## Register: `registerUser`, `POST /api/auth/register`

| Code | What it does | Why | Without it |
|---|---|---|---|
| `const {name, email, ...} = req.body` | takes out the fields we want | we ignore everything else, like `role` | somebody could send `role: admin` |
| check name, email, password | 400 if one is missing | clear message, no database needed | a confusing database error |
| `password.length < 8` | 400 if too short | short passwords are easy to guess | `123` would be accepted |
| `topics?.length`, `areas?.length` | at least one tag each | Your Feed needs them | an empty feed |
| `User.findOne({email: ...})` | is this email used? | one account for each email | an unclear error from MongoDB |
| `bcrypt.hash(password, 10)` | makes the hash | a stolen database shows no passwords | everybody's password is readable |
| `new User({...})`, `user.save()` | checks the schema and saves | | nothing is saved |
| `res.status(201)` | "created" | 201 says that something new exists | |

## Login: `loginUser`, `POST /api/auth/login`

| Code | What it does | Why |
|---|---|---|
| `User.findOne(...)` | finds the user; nobody: 400 | |
| `bcrypt.compare(password, user.password)` | hashes the typed password the same way and compares | a hash can't be changed back |
| `if (!user.isActive)` | 403 | an admin switched the account off |
| `jwt.sign({id, role}, JWT_SECRET, ...)` | makes the token | the server knows the user in later requests |
| `expiresIn: '1h'` | valid for one hour | a stolen token does not work forever |

**Picture for the token:** a wristband at a festival. You show your ticket once (the password). After that, the wristband is enough.

## `User.js`: why these rules?

| Field | Rule | Why |
|---|---|---|
| `email` | `unique` | the database refuses a second account, even if two people register at the same moment |
| `email` | `lowercase`, `trim` | `Asha@x.com` and `asha@x.com` are the same person |
| `password` | `required` | holds the hash |
| `role` | `enum`, `default: 'user'` | only `user` or `admin`; everybody starts as `user` |
| `isActive` | `default: true` | switch an account off without deleting it |
| `topics`, `areas` | lists | tags (person 4) |
| `savedEvents` | list of ids | saved stories (person 3) |

## Show it live (Postman)

1. POST `http://localhost:3000/api/auth/register`, Body → raw → JSON:

```json
{"name": "Asha", "email": "asha@example.com", "password": "mypassword1",
 "topics": ["tech", "sports"], "areas": ["national"]}
```

2. Send it again: 400, "Email already registered".
3. Atlas → `users`: show the hash. It starts with `$2`.
4. POST `/api/auth/login` with email and password: copy the token for person 3.

## Questions

**Hashing or encryption?** Encryption can be turned back with a key. A hash can't be turned back at all. We never need the real password, so a hash is safer.

**What does the 10 mean?** How often the work is doubled. It makes hashing slow on purpose: one login doesn't notice, but guessing millions of passwords takes far too long.

**What is a salt?** Random text that bcrypt adds. Two users with the same password get different hashes. It is saved inside the hash.

**Why the same message for a wrong email and a wrong password?** If we said "email not found", anybody could test which emails are registered.

**Why `String(email)`?** Somebody could send `{"$ne": null}` ("not empty") instead of an email. As a text it is harmless. This attack is called NoSQL injection.

**Is the password in the token?** No, only the id, the role and the time.

**How does the first admin get the role?** By hand in Atlas. If people could choose it at sign-up, everybody could be admin.

**Hand over:** "Now we have a token. Next: how the server checks it."
