import sqlite3
from pathlib import Path
from datetime import datetime
import hashlib
import secrets


DB_PATH = Path(__file__).with_name("humantext.db")


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_connection():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# =========================================================
# PASSWORD SECURITY
# =========================================================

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


def verify_password(password, salt, stored_hash):

    _, calculated_hash = hash_password(
        password,
        salt
    )

    return secrets.compare_digest(
        calculated_hash,
        stored_hash
    )


# =========================================================
# INITIALIZE DATABASE
# =========================================================

def initialize_database():

    with get_connection() as conn:

        # Existing analysis table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_text TEXT NOT NULL,
                ai_probability REAL NOT NULL,
                prediction TEXT NOT NULL,
                rewritten_text TEXT,
                created_at TEXT NOT NULL
            )
        """)

        # New users table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.commit()


# =========================================================
# REGISTER USER
# =========================================================

def register_user(username, email, password):

    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        return False, "All fields are required."

    if len(username) < 3:
        return False, "Username must be at least 3 characters."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    salt, password_hash = hash_password(password)

    try:

        with get_connection() as conn:

            conn.execute("""
                INSERT INTO users
                (username, email, password_salt,
                 password_hash, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                username,
                email,
                salt,
                password_hash,
                datetime.now().isoformat(timespec="seconds")
            ))

            conn.commit()

        return True, "Account created successfully."

    except sqlite3.IntegrityError:

        return False, "Username or email already exists."


# =========================================================
# LOGIN USER
# =========================================================

def authenticate_user(username_or_email, password):

    identifier = username_or_email.strip()

    if not identifier or not password:
        return False, None

    with get_connection() as conn:

        user = conn.execute("""
            SELECT id, username, email,
                   password_salt, password_hash
            FROM users
            WHERE username = ? OR email = ?
        """, (
            identifier,
            identifier.lower()
        )).fetchone()

    if user is None:
        return False, None

    valid = verify_password(
        password,
        user["password_salt"],
        user["password_hash"]
    )

    if not valid:
        return False, None

    return True, {
        "id": user["id"],
        "username": user["username"],
        "email": user["email"]
    }


# =========================================================
# SAVE ANALYSIS
# =========================================================

def save_analysis(
    original_text,
    prediction,
    score,
    rewritten_text=""
):

    # The redesigned main.py passes score as a percentage.
    # Store it as a decimal probability in the database.

    try:
        probability = float(score) / 100.0
    except (ValueError, TypeError):
        probability = 0.0

    probability = max(
        0.0,
        min(1.0, probability)
    )

    with get_connection() as conn:

        conn.execute("""
            INSERT INTO analyses
            (original_text, ai_probability, prediction,
             rewritten_text, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            original_text,
            probability,
            str(prediction),
            rewritten_text,
            datetime.now().isoformat(timespec="seconds")
        ))

        conn.commit()


# =========================================================
# GET HISTORY
# =========================================================

def get_history(limit=100):

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT id, original_text, created_at,
                   prediction, ai_probability,
                   rewritten_text
            FROM analyses
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

    return [
        {
            "id": row["id"],
            "text": row["original_text"],
            "created_at": row["created_at"],
            "prediction": row["prediction"],
            "score": round(row["ai_probability"] * 100, 2),
            "improved_text": row["rewritten_text"] or ""
        }
        for row in rows
    ]


# =========================================================
# DELETE HISTORY ITEM
# =========================================================

def delete_history_item(record_id):

    with get_connection() as conn:

        conn.execute(
            "DELETE FROM analyses WHERE id = ?",
            (record_id,)
        )

        conn.commit()
