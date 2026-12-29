# Plan 014: pages, accounts and the calendar

> **Guide.** *What:* A plan written before its test, with the result added. *Use it when* you check what was promised and what came out. *Watch out:* locked: this line was added on 2026-12-25, nothing below was changed.

Date: 2026-12-21. Written before building. Decisions by Sri Krishna: react-router; email and password; last year's Sociality look mixed with the calm layout; recommendations later.

## What we learned first
| Finding | Source | What we do |
|---|---|---|
| If Argon2id isn't available, use scrypt with N = 2^17, r = 8, p = 1 **or** N = 2^16, r = 8, p = 2 | [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) | Node's built-in scrypt, N = 2^16, r = 8, p = 2 (64 MB per check, kinder to the laptop), random salt per user |
| Session tokens need at least 128 bits from a secure random generator; store a hash of the token, not the token | [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) | 32 random bytes; the database keeps only its SHA-256 |
| Cookies: HttpOnly is mandatory; Secure over HTTPS; SameSite as extra defence; sessions must expire | same | `HttpOnly; SameSite=Lax; Path=/`, Secure outside this laptop, 7 days |
| Login errors must be the same whether the email or the password was wrong; lock the **account** after repeated failures; passwords at least 8, allow at least 64 characters | [OWASP Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) | One message; 5 failures lock it for 15 minutes; 8 to 128 characters |
| React Router 8.5.5 is current; declarative mode = `<BrowserRouter>` + `<Routes>` | [reactrouter.com](https://reactrouter.com/start/declarative/installation) | Declarative mode |

Also: the website only sends JSON, so a form on another site can't log someone out or change their account.

## Pages
| Address | Page |
|---|---|
| `/` | Today: three columns, yesterday / today / tomorrow |
| `/day/2026-12-20` | The same three columns around any day |
| `/calendar` | A month, with the number of articles each day |
| `/search?q=` | Search, through the C++ program |
| `/events/:id` | An event and its articles |
| `/login`, `/register`, `/account` | Accounts. Account page: name, email, change password, log out, delete account |

Days are Indian days (IST), stored in UTC.

## Pass marks
1. API tests: register, log in, see account, log out; afterwards the old cookie no longer works.
2. A wrong password and an unknown email get the **same** answer. The 6th try after 5 failures is refused even with the right password.
3. The database never holds a password or a raw token.
4. Articles for a day include 00:00 IST and exclude 00:00 IST of the next day.
5. Every existing API test still passes. The website builds without errors.
6. Run against Atlas: every page loads, by hand on this laptop.

## Results (2026-12-21)
| Mark | Result |
|---|---|
| 1. Register, account, log out, old cookie dead | **Pass**: test, and once more by hand on Atlas |
| 2. Same answer for wrong password / unknown email; lock after 5 | **Pass**: both get `401 email or password is wrong`; 6th try refused (429), allowed again after 15 min |
| 3. No password or raw token stored | **Pass**: test reads the stored users and sessions |
| 4. Day edges at 00:00 IST | **Pass** |
| 5. Old tests still pass, site builds | **Pass**: 12 of 12 API tests; `vite build` clean |
| 6. Every page loads on Atlas | **Partly**: all addresses answer 200 and the API answers through the website; the pages haven't been looked at in a browser yet (the browser extension wasn't connected) |

Found while checking: 20 Dec has 1,825 articles, but the first version stopped at 300 and still said "All 300". Fixed: the day list now comes 50 at a time with a total, and the page has "Show more".

The atlas round trip used a throwaway account that was deleted afterwards. Users left: 0, sessions left: 0. Sessions expire by themselves (TTL index).

Known gaps: the archive in Atlas ends on 20 Dec (the last import), so "today" (21 Dec) is empty until the next import. Domains, timelines and recommendations come later (plan steps 3 to 5).

## How to run it
1. `cd backend && npm start` (the API, port 3000, needs `.env`)
2. `cd website && npm run dev`, then open http://127.0.0.1:5173
