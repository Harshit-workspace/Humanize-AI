
import sqlite3
from pathlib import Path
from datetime import datetime
import hashlib
import secrets

DB_PATH = Path(__file__).with_name("humantext.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()

    return salt, hashed


def initialize_database():
    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                original_text TEXT NOT NULL,
                ai_probability REAL NOT NULL,
                prediction TEXT NOT NULL,
                rewritten_text TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        # Upgrade an existing analyses table if needed
        columns = [
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(analyses)"
            ).fetchall()
        ]

        if "user_id" not in columns:
            conn.execute(
                "ALTER TABLE analyses ADD COLUMN user_id INTEGER"
            )

        conn.commit()


def register_user(username, password):
    username = username.strip()

    if not username or not password:
        return False, "Username and password are required."

    salt, password_hash = hash_password(password)

    try:
        with get_connection() as conn:
            conn.execute("""
                INSERT INTO users
                (username, salt, password_hash, created_at)
                VALUES (?, ?, ?, ?)
            """, (
                username,
                salt,
                password_hash,
                datetime.now().isoformat(timespec="seconds")
            ))

            conn.commit()

        return True, "Account created successfully."

    except sqlite3.IntegrityError:
        return False, "Username already exists."


def authenticate_user(username, password):
    username = username.strip()

    with get_connection() as conn:
        user = conn.execute("""
            SELECT id, username, salt, password_hash
            FROM users
            WHERE username = ?
        """, (username,)).fetchone()

    if user is None:
        return None

    _, candidate_hash = hash_password(
        password,
        user["salt"]
    )

    if secrets.compare_digest(
        candidate_hash,
        user["password_hash"]
    ):
        return {
            "id": user["id"],
            "username": user["username"]
        }

    return None


def save_analysis(
    original_text,
    ai_probability,
    prediction,
    rewritten_text="",
    user_id=None
):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO analyses
            (user_id, original_text, ai_probability,
             prediction, rewritten_text, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            original_text,
            float(ai_probability),
            prediction,
            rewritten_text,
            datetime.now().isoformat(timespec="seconds")
        ))

        conn.commit()


def get_history(limit=100, user_id=None):
    with get_connection() as conn:

        if user_id is None:
            rows = conn.execute("""
                SELECT id, created_at, prediction,
                       ai_probability, original_text,
                       rewritten_text
                FROM analyses
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()

        else:
            rows = conn.execute("""
                SELECT id, created_at, prediction,
                       ai_probability, original_text,
                       rewritten_text
                FROM analyses
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT ?
            """, (user_id, limit)).fetchall()

        return [dict(row) for row in rows]


def get_user_statistics(user_id):
    with get_connection() as conn:

        row = conn.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN prediction = 'AI' THEN 1 ELSE 0 END)
                    AS ai_count,
                SUM(CASE WHEN prediction = 'Human' THEN 1 ELSE 0 END)
                    AS human_count
            FROM analyses
            WHERE user_id = ?
        """, (user_id,)).fetchone()

        return {
            "total": row["total"] or 0,
            "ai_count": row["ai_count"] or 0,
            "human_count": row["human_count"] or 0
        }


def delete_history_item(record_id, user_id=None):
    with get_connection() as conn:

        if user_id is None:
            conn.execute(
                "DELETE FROM analyses WHERE id = ?",
                (record_id,)
            )

        else:
            conn.execute("""
                DELETE FROM analyses
                WHERE id = ? AND user_id = ?
            """, (record_id, user_id))

        conn.commit()
