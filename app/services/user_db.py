"""
BharatVerse — app/services/user_db.py
SQLite user database.
Stores: users, sessions, saved items, view history, reviews.

Why SQLite (not MongoDB) for auth:
  - Auth data is highly relational (user → saves → items)
  - SQLite needs zero setup — file-based, ships with Python
  - MongoDB (Phase 5) will handle the cultural content data
  - Both can coexist in the same Flask app

Database file: bharatverse/data/users.db  (auto-created on first run)
"""

import os
import sqlite3
import hashlib
import secrets
import json
from datetime import datetime, timedelta

# Path: bharatverse/data/users.db
_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "data", "users.db"
)


def get_db():
    """Get a SQLite connection with row_factory for dict-like access."""
    os.makedirs(os.path.dirname(_DB_PATH), exist_ok=True)
    conn = sqlite3.connect(_DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")   # better concurrent reads
    return conn


def init_db():
    """Create all tables if they don't exist. Called at Flask startup."""
    conn = get_db()
    c = conn.cursor()

    c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id            TEXT PRIMARY KEY,
            name          TEXT NOT NULL,
            email         TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            avatar_letter TEXT NOT NULL,
            interests     TEXT DEFAULT '[]',
            created_at    TEXT NOT NULL,
            last_login    TEXT
        );

        CREATE TABLE IF NOT EXISTS sessions (
            token      TEXT PRIMARY KEY,
            user_id    TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS saved_items (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     TEXT NOT NULL,
            entity_id   TEXT NOT NULL,
            entity_type TEXT NOT NULL,
            entity_name TEXT NOT NULL,
            saved_at    TEXT NOT NULL,
            UNIQUE(user_id, entity_id, entity_type),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS view_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     TEXT NOT NULL,
            entity_id   TEXT NOT NULL,
            entity_type TEXT NOT NULL,
            entity_name TEXT NOT NULL,
            viewed_at   TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS user_reviews (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     TEXT NOT NULL,
            entity_id   TEXT NOT NULL,
            entity_type TEXT NOT NULL,
            entity_name TEXT NOT NULL,
            rating      INTEGER NOT NULL,
            review_text TEXT NOT NULL,
            sentiment   TEXT,
            created_at  TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE INDEX IF NOT EXISTS idx_sessions_user   ON sessions(user_id);
        CREATE INDEX IF NOT EXISTS idx_saved_user      ON saved_items(user_id);
        CREATE INDEX IF NOT EXISTS idx_history_user    ON view_history(user_id);
        CREATE INDEX IF NOT EXISTS idx_reviews_user    ON user_reviews(user_id);
    """)
    conn.commit()
    conn.close()
    print("   OK  users.db initialised")


# ── Password utils ────────────────────────────────────────────────

def _hash_password(password: str, salt: str = None) -> tuple:
    if not salt:
        salt = secrets.token_hex(16)
    hashed = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), 260000
    ).hex()
    return f"{salt}${hashed}", salt


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, _ = stored_hash.split("$", 1)
        computed, _ = _hash_password(password, salt)
        return secrets.compare_digest(computed, stored_hash)
    except Exception:
        return False


# ── User CRUD ─────────────────────────────────────────────────────

def create_user(name: str, email: str, password: str) -> dict:
    """Register a new user. Returns user dict or raises ValueError."""
    if len(password) < 6:
        raise ValueError("Password must be at least 6 characters")
    if len(name.strip()) < 2:
        raise ValueError("Name must be at least 2 characters")

    user_id      = secrets.token_hex(12)
    password_hash, _ = _hash_password(password)
    avatar_letter    = name.strip()[0].upper()
    now              = datetime.utcnow().isoformat()

    conn = get_db()
    try:
        conn.execute(
            """INSERT INTO users (id, name, email, password_hash, avatar_letter,
                                  interests, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (user_id, name.strip(), email.lower().strip(),
             password_hash, avatar_letter, "[]", now)
        )
        conn.commit()
        return get_user_by_id(user_id)
    except sqlite3.IntegrityError:
        raise ValueError("An account with this email already exists")
    finally:
        conn.close()


def login_user(email: str, password: str) -> dict:
    """Verify credentials. Returns user dict or raises ValueError."""
    conn = get_db()
    row  = conn.execute(
        "SELECT * FROM users WHERE email = ?", (email.lower().strip(),)
    ).fetchone()
    conn.close()

    if not row:
        raise ValueError("No account found with this email")
    if not _verify_password(password, row["password_hash"]):
        raise ValueError("Incorrect password")

    # Update last login
    conn = get_db()
    conn.execute("UPDATE users SET last_login = ? WHERE id = ?",
                 (datetime.utcnow().isoformat(), row["id"]))
    conn.commit()
    conn.close()

    return dict(row)


def get_user_by_id(user_id: str) -> dict | None:
    conn = get_db()
    row  = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_interests(user_id: str, interests: list):
    conn = get_db()
    conn.execute("UPDATE users SET interests = ? WHERE id = ?",
                 (json.dumps(interests), user_id))
    conn.commit()
    conn.close()


# ── Session management ────────────────────────────────────────────

def create_session(user_id: str, days: int = 30) -> str:
    """Create a session token. Returns the token string."""
    token      = secrets.token_urlsafe(32)
    expires_at = (datetime.utcnow() + timedelta(days=days)).isoformat()
    conn = get_db()
    conn.execute(
        "INSERT INTO sessions (token, user_id, expires_at) VALUES (?, ?, ?)",
        (token, user_id, expires_at)
    )
    conn.commit()
    conn.close()
    return token


def get_user_from_token(token: str) -> dict | None:
    """Validate token and return user dict, or None if invalid/expired."""
    if not token:
        return None
    conn  = get_db()
    row   = conn.execute(
        """SELECT u.* FROM users u
           JOIN sessions s ON s.user_id = u.id
           WHERE s.token = ? AND s.expires_at > ?""",
        (token, datetime.utcnow().isoformat())
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def delete_session(token: str):
    conn = get_db()
    conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
    conn.commit()
    conn.close()


# ── Saved items ───────────────────────────────────────────────────

def save_item(user_id, entity_id, entity_type, entity_name):
    conn = get_db()
    try:
        conn.execute(
            """INSERT OR IGNORE INTO saved_items
               (user_id, entity_id, entity_type, entity_name, saved_at)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, entity_id, entity_type, entity_name,
             datetime.utcnow().isoformat())
        )
        conn.commit()
    finally:
        conn.close()


def unsave_item(user_id, entity_id, entity_type):
    conn = get_db()
    conn.execute(
        "DELETE FROM saved_items WHERE user_id=? AND entity_id=? AND entity_type=?",
        (user_id, entity_id, entity_type)
    )
    conn.commit()
    conn.close()


def get_saved_items(user_id) -> list:
    conn  = get_db()
    rows  = conn.execute(
        "SELECT * FROM saved_items WHERE user_id=? ORDER BY saved_at DESC",
        (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def is_saved(user_id, entity_id, entity_type) -> bool:
    conn = get_db()
    row  = conn.execute(
        "SELECT 1 FROM saved_items WHERE user_id=? AND entity_id=? AND entity_type=?",
        (user_id, entity_id, entity_type)
    ).fetchone()
    conn.close()
    return row is not None


# ── View history ──────────────────────────────────────────────────

def log_view(user_id, entity_id, entity_type, entity_name):
    conn = get_db()
    # Delete old entry if exists (move to top)
    conn.execute(
        "DELETE FROM view_history WHERE user_id=? AND entity_id=? AND entity_type=?",
        (user_id, entity_id, entity_type)
    )
    conn.execute(
        """INSERT INTO view_history
           (user_id, entity_id, entity_type, entity_name, viewed_at)
           VALUES (?, ?, ?, ?, ?)""",
        (user_id, entity_id, entity_type, entity_name,
         datetime.utcnow().isoformat())
    )
    # Keep only last 50 entries per user
    conn.execute(
        """DELETE FROM view_history WHERE user_id=? AND id NOT IN (
               SELECT id FROM view_history WHERE user_id=?
               ORDER BY viewed_at DESC LIMIT 50)""",
        (user_id, user_id)
    )
    conn.commit()
    conn.close()


def get_view_history(user_id, limit=20) -> list:
    conn  = get_db()
    rows  = conn.execute(
        "SELECT * FROM view_history WHERE user_id=? ORDER BY viewed_at DESC LIMIT ?",
        (user_id, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── User reviews ──────────────────────────────────────────────────

def save_review(user_id, entity_id, entity_type, entity_name,
                rating, review_text, sentiment=None):
    conn = get_db()
    conn.execute(
        """INSERT INTO user_reviews
           (user_id, entity_id, entity_type, entity_name,
            rating, review_text, sentiment, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (user_id, entity_id, entity_type, entity_name,
         rating, review_text,
         json.dumps(sentiment) if sentiment else None,
         datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()


def get_user_reviews(user_id) -> list:
    conn  = get_db()
    rows  = conn.execute(
        "SELECT * FROM user_reviews WHERE user_id=? ORDER BY created_at DESC",
        (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_entity_reviews(entity_id: str, entity_type: str, limit: int = 20) -> list:
    """Return public reviews for a given entity (no user data exposed)."""
    conn = get_db()
    rows = conn.execute(
        """SELECT entity_name, rating, review_text, sentiment, created_at
           FROM user_reviews
           WHERE entity_id=? AND entity_type=?
           ORDER BY created_at DESC LIMIT ?""",
        (entity_id, entity_type, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Dashboard stats ───────────────────────────────────────────────

def get_dashboard_stats(user_id) -> dict:
    conn   = get_db()
    saved  = conn.execute("SELECT COUNT(*) FROM saved_items   WHERE user_id=?", (user_id,)).fetchone()[0]
    viewed = conn.execute("SELECT COUNT(DISTINCT entity_id) FROM view_history WHERE user_id=? AND entity_type='state'", (user_id,)).fetchone()[0]
    reviews= conn.execute("SELECT COUNT(*) FROM user_reviews  WHERE user_id=?", (user_id,)).fetchone()[0]
    conn.close()
    return {"states_explored": viewed, "items_saved": saved, "reviews_written": reviews}
