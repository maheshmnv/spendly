# Spec: Login and Logout

## Overview

Wire up real authentication: `POST /login` verifies a submitted email/password against the `users` table and starts a Flask session; `GET /logout` ends it. This is Step 3 of the roadmap, sitting directly on top of Step 1 (database) and Step 2 (registration) — without it, accounts created via `/register` have no way to actually sign in, and the still-stubbed private routes (`/profile`, `/expenses/*`) have no notion of "who is asking." This step also introduces a small `login_required` guard so those existing stub routes become properly protected, and updates the nav bar to reflect whether a session is active.

---

## Depends on

- Step 1 — Database setup (`database/db.py`: `get_db()`, `users` table with `password_hash`)
- Step 2 — Registration (`POST /register`, so real accounts exist to log into; the seeded demo user `demo@spendly.com` / `demo123` also works)

---

## Routes

- `POST /login` — verify credentials, start a session, redirect to `/profile` — public
- `GET /login` — unchanged, already implemented
- `GET /logout` — clear the session, redirect to `/` — logged-in (safe to hit while logged out too; it's a no-op then)
- `GET /profile`, `GET /expenses/add`, `GET /expenses/<int:id>/edit`, `GET /expenses/<int:id>/delete` — no behavior change to their existing stub bodies, but now guarded by `login_required`: unauthenticated requests redirect to `/login` instead of returning the stub text — logged-in

---

## Database changes

No database changes. `users.password_hash` (already populated by registration/seeding) is all authentication needs — no session table; sessions are Flask's signed-cookie sessions.

---

## Templates

**Create:** none

**Modify:**
- `templates/login.html` — repopulate the `email` field with the previously submitted value when login fails (matching the pattern already used in `register.html`)
- `templates/base.html` — nav links become conditional on `session.user_id` (Flask exposes `session` to Jinja automatically): show "Profile" / "Log out" when logged in, "Sign in" / "Get started" when not

---

## Files to change

- `app.py`:
  - Set `app.secret_key` (required for sessions) — read from `SECRET_KEY` env var with a dev-only fallback string
  - Add a `login_required` decorator that redirects to `/login` when `session` has no `user_id`
  - Change `login()` to accept `GET`/`POST`; on `POST`, validate, look up the user by (normalized, lowercased) email, verify the password with `werkzeug.security.check_password_hash`, and either set `session["user_id"]` and redirect to `/profile`, or re-render `login.html` with a generic error and the submitted email
  - Change `logout()` to `session.pop("user_id", None)` and redirect to `/`
  - Apply `@login_required` to `profile`, `add_expense`, `edit_expense`, `delete_expense`
- `templates/login.html` — repopulate `email` on error
- `templates/base.html` — conditional nav

---

## Files to create

None

---

## New dependencies

No new dependencies. Flask's built-in `session` and `werkzeug.security.check_password_hash` cover everything.

---

## Rules for implementation

- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords verified with werkzeug (`check_password_hash`) — never compare plaintext or re-hash to compare
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Login failure must show one generic message ("Invalid email or password.") regardless of whether the email doesn't exist or the password is wrong — never reveal which
- `login_required` must not leak any information about protected routes to logged-out users beyond the redirect to `/login`
- `app.secret_key` must come from an environment variable in real deployment; the in-code fallback is dev-only and must be clearly commented as such

---

## Definition of done

- [ ] Logging in with the seeded demo credentials (`demo@spendly.com` / `demo123`) redirects to `/profile` and establishes a session
- [ ] Logging in with a correct email but wrong password shows "Invalid email or password.", sets no session, and creates no crash
- [ ] Logging in with an email that doesn't exist shows the exact same generic error
- [ ] On login failure, the `email` field is repopulated; the password field is not
- [ ] After a successful login, the nav bar shows "Profile" / "Log out" instead of "Sign in" / "Get started"
- [ ] Visiting `/profile`, `/expenses/add`, `/expenses/<id>/edit`, or `/expenses/<id>/delete` while logged out redirects to `/login`
- [ ] Visiting those same routes while logged in returns their existing stub text (unchanged behavior otherwise)
- [ ] Clicking "Log out" clears the session, redirects to `/`, and the nav reverts to "Sign in" / "Get started"
- [ ] `GET /login` still renders the plain login form with no errors
- [ ] App starts and runs (`python app.py`) without errors
