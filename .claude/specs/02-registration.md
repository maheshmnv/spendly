# Spec: Registration

## Overview

Implement account creation for Spendly. Currently `/register` only renders a static form (`app.py`) — this step wires that form up to a real `POST /register` handler that validates input, hashes the password, and inserts a new row into the `users` table created in Step 1. This is the entry point that makes every later feature (login, profile, expense tracking) reachable by a real user instead of only the seeded demo account.

---

## Depends on

- Step 1 — Database setup (`database/db.py`: `get_db()`, `init_db()`, `users` table). Already complete.

---

## Routes

- `POST /register` — validate and create a new user account, then redirect to `/login` on success or re-render the form with an error on failure — public
- `GET /register` — unchanged, already implemented

---

## Database changes

No database changes. The existing `users` table (`id`, `name`, `email`, `password_hash`, `created_at`) already has every column registration needs.

---

## Templates

**Create:** none

**Modify:**
- `templates/register.html` — re-populate the `name` and `email` fields with the previously submitted values when validation fails, so the user doesn't have to retype them. The existing `{% if error %}` block already covers error display.

---

## Files to change

- `app.py` — change `register()` to accept `GET` and `POST`; on `POST`, validate input, hash the password, insert the user, and redirect to `/login`; on validation/DB failure, re-render `register.html` with `error` (and the submitted `name`/`email`)
- `templates/register.html` — repopulate `name`/`email` inputs on re-render after an error

---

## Files to create

None

---

## New dependencies

No new dependencies.

---

## Rules for implementation

- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug (`generate_password_hash`)
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Validate: `name` and `email` non-empty, `email` contains `@`, `password` at least 8 characters (matches the existing placeholder text)
- Duplicate email must be caught and shown as a friendly error (`"An account with this email already exists."`) — rely on the `UNIQUE` constraint on `users.email`, don't pre-check-then-insert racily
- Never store or log the plaintext password

---

## Definition of done

- [ ] Submitting the register form with valid data creates a new row in `users` with a hashed (not plaintext) password
- [ ] After successful registration, the browser is redirected to `/login`
- [ ] Submitting with an email that already exists re-renders `/register` with an error and does not create a duplicate row
- [ ] Submitting with a password under 8 characters re-renders `/register` with an error and creates no row
- [ ] Submitting with a missing `name` or `email` re-renders `/register` with an error and creates no row
- [ ] On error, the `name` and `email` fields the user typed are still filled in
- [ ] `GET /register` still renders the form normally
- [ ] App starts and runs (`python app.py`) without errors
