# Person 4: Managing users and tags (CRUD)

> **Guide.** *What:* Reading, changing and deleting users, and the tags of a user. *Use it when* you are person 4. *Watch out:* read [0-Everyone.md](0-Everyone.md) first. Delete only test accounts in the demo.

**Say first:** "I explain the CRUD operations on users: what each user can do, how the tags work, and what only an admin can do."

**Remember three things:**

1. **My** account uses the id from the **token**. The **admin** uses the id from the **URL**.
2. We list exactly which fields may be changed.
3. The password never leaves the server, not even as a hash.

## CRUD

| Letter | Method | Mongoose | Function |
|---|---|---|---|
| **C**reate | POST | `save()` | `registerUser` (person 2) |
| **R**ead | GET | `find()`, `findById()` | `getAllUsers`, `getUserById`, `getProfile` |
| **U**pdate | PUT | `findByIdAndUpdate()` | `updateUser`, `updateProfile` |
| **D**elete | DELETE | `findByIdAndDelete()` | `deleteUser`, `deleteProfile` |

## Two groups, and why?

| | My account | All users |
|---|---|---|
| Who | every logged-in user | only admin |
| Functions | `getProfile`, `updateProfile`, `changePassword`, `deleteProfile` | `getAllUsers`, `getUserById`, `updateUser`, `deleteUser` |
| Which id | `req.user.id` | `req.params.id` |
| Why | you can reach only yourself | an admin must choose a user |

## `updateUser`, line by line

```js
const {name, role, isActive} = req.body
const user = await User.findByIdAndUpdate(
  req.params.id,
  {name, role, isActive},
  {returnDocument: 'after', runValidators: true},
).select('-password')
```

| Code | What it does | Why | Without it |
|---|---|---|---|
| `{name, role, isActive}` | only these fields can change | we decide, not the sender | with all of `req.body`, somebody could write a password without hashing |
| `returnDocument: 'after'` | gives back the **changed** user; new name of `{new: true}` | the website shows the new state | we would get the old user |
| `runValidators: true` | checks the schema rules | Mongoose checks them only when saving, not when updating | `role: "king"` would be accepted |
| `.select('-password')` | everything except the password | even a hash is nobody's business | the hash goes to the browser |

## `changePassword`: why so many steps?

1. Load the user, because we need the saved hash.
2. `bcrypt.compare` with the current password. **Why?** If you leave your laptop open, nobody can lock you out by changing it.
3. `bcrypt.hash` the new one, then `save()`.

## Tags: from sign-up to Your Feed

```js
topics: ['tech', 'sports'],
areas: ['national']
```

| Step | Function | What happens |
|---|---|---|
| Choose | `registerUser` | saves the first tags |
| Read | `getProfile` | the website makes one button for each tag |
| Click | `getAllEvents` (person 5) | shows the news with this one tag |
| Change | `updateProfile` | saves the new lists |

| Question | Answer |
|---|---|
| Why two lists? | Tech says **what** the news is about, national says **where** it is from |
| Why in the database, not in the browser? | the same tags on every device after login |
| Why `topics?.length === 0`? | an empty list is refused. `?.` allows that `topics` was not sent at all |
| What if I send only my name? | the other fields are `undefined`, and Mongoose leaves them as they were |

## Show it live (Postman)

1. GET `/api/users/profile` with a token.
2. PUT `/api/users/profile` with `{"topics": ["war"], "areas": ["international"]}`. Reload Your Feed: other buttons.
3. As admin: GET `/api/users`.
4. As admin: PUT `/api/users/<id>` with `{"isActive": false}`. That user can no longer log in: 403.
5. As admin: DELETE `/api/users/<id>` of a test account.

## Questions

**Why switch off and not delete?** Switching off can be undone, deleting can't.

**The user is switched off but still has a token?** It works until it runs out, at most one hour. This is a weak point; we could check `isActive` in the middleware.

**Why does `/profile` stand before `/:id`?** Else Express would read "profile" as an id.

**PUT or PATCH?** PUT replaces, PATCH changes a part. PATCH would be more exact here; we use PUT as we learned it.

**What happens with `/users/abc`?** It is not a valid MongoDB id, so `catch` answers 500. A 400 would be better.

**Hand over:** "That was the users. Next: the news itself."
