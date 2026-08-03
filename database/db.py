"""SQLite data layer for Spendly.

Implements the three functions declared by the Step 1 spec:
    - get_db()   opens a connection with Row access + foreign keys on
    - init_db()  creates the users and expenses tables if missing
    - seed_db()  inserts the demo user and 8 sample expenses (idempotent)

Uses only the standard library sqlite3 module plus werkzeug.security for
password hashing (already a transitive dep via Flask).
"""

from __future__ import annotations

import os
import sqlite3
from typing import Optional

from werkzeug.security import generate_password_hash


# --------------------------------------------------------------------------- #
# Path resolution                                                             #
# --------------------------------------------------------------------------- #

# database/db.py lives at <repo_root>/database/db.py, so the repo root is two
# levels up from this file. Resolving from __file__ (not CWD) keeps the path
# stable regardless of how the app is launched (flask run, pytest, scripts).
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(_REPO_ROOT, "spendly.db")


# --------------------------------------------------------------------------- #
# Connection helper                                                           #
# --------------------------------------------------------------------------- #

def get_db(db_path: Optional[str] = None) -> sqlite3.Connection:
    """Open a SQLite connection with Row access and foreign keys enforced.

    The foreign_keys pragma is per-connection in SQLite, so this must be set
    every time get_db() is called — not just once at module load.
    """
    conn = sqlite3.connect(db_path or DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# --------------------------------------------------------------------------- #
# Schema                                                                      #
# --------------------------------------------------------------------------- #

_DDL = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL,
    email         TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS expenses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL,
    amount      REAL    NOT NULL,
    category    TEXT    NOT NULL,
    date        TEXT    NOT NULL,
    description TEXT,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);
"""


def init_db(db_path: Optional[str] = None) -> None:
    """Create both tables if they do not already exist.

    Safe to call on every boot — uses CREATE TABLE IF NOT EXISTS and runs
    inside a single transaction so partial failures don't leave the DB
    half-initialized.
    """
    conn = get_db(db_path)
    try:
        conn.executescript(_DDL)
        conn.commit()
    finally:
        conn.close()


# --------------------------------------------------------------------------- #
# Seed data                                                                   #
# --------------------------------------------------------------------------- #

# Fixed category list per spec §10. Categories live on expenses as plain TEXT;
# there is no categories table by design (see plan).
CATEGORIES = (
    "Food",
    "Transport",
    "Bills",
    "Health",
    "Entertainment",
    "Shopping",
    "Other",
)

# Demo user (spec §5.C).
_DEMO_USER = {
    "name": "Demo User",
    "email": "demo@spendly.com",
    "password": "demo123",
}

# Eight sample expenses (spec §5.C): all linked to the demo user, spread
# across the current month, covering every category with one repeat (Food).
_DEMO_EXPENSES = (
    # (amount, category,        date,        description)
    (12.50, "Food",          "2026-08-01", "Lunch at cafe"),
    (4.20,  "Transport",     "2026-08-02", "Bus pass top-up"),
    (75.00, "Bills",         "2026-08-03", "Internet bill"),
    (22.40, "Health",        "2026-08-05", "Pharmacy"),
    (15.00, "Entertainment", "2026-08-07", "Movie ticket"),
    (49.99, "Shopping",      "2026-08-10", "New t-shirt"),
    (8.75,  "Food",          "2026-08-12", "Groceries"),
    (5.00,  "Other",         "2026-08-15", "Misc"),
)


def seed_db(db_path: Optional[str] = None) -> None:
    """Insert the demo user and 8 sample expenses.

    Idempotent: if the users table already has any rows, the function
    returns immediately without inserting or modifying anything. This
    satisfies spec §11 ("seed_db must prevent duplicate inserts") and
    spec §12 ("inserts demo data only once").
    """
    conn = get_db(db_path)
    try:
        existing = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if existing > 0:
            return

        conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (
                _DEMO_USER["name"],
                _DEMO_USER["email"],
                generate_password_hash(_DEMO_USER["password"]),
            ),
        )
        user_id = conn.execute(
            "SELECT id FROM users WHERE email = ?",
            (_DEMO_USER["email"],),
        ).fetchone()["id"]

        conn.executemany(
            "INSERT INTO expenses (user_id, amount, category, date, description) "
            "VALUES (?, ?, ?, ?, ?)",
            [
                (user_id, amount, category, date, description)
                for amount, category, date, description in _DEMO_EXPENSES
            ],
        )

        conn.commit()
    finally:
        conn.close()
