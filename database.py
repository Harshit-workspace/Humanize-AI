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


# =========================================================
# PASSWORD HASHING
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


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

def initialize_database():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT,
                salt TEXT,
                password_salt TEXT,
                password_hash TEXT,
                created_at TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_text TEXT NOT NULL,
                ai_probability REAL NOT NULL,
                prediction TEXT NOT NULL,
                rewritten_text TEXT,
                created_at TEXT NOT NULL,
                user_id INTEGER
            )
        """)

        user_columns = [
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        ]

        if "email" not in user_columns:
            conn.execute(
                "ALTER TABLE users ADD COLUMN email TEXT"
            )

        if "salt" not in user_columns:
            conn.execute(
                "ALTER TABLE users ADD COLUMN salt TEXT"
            )

        if "password_salt" not in user_columns:
            conn.execute(
                "ALTER TABLE users ADD COLUMN password_salt TEXT"
            )

        if "password_hash" not in user_columns:
            conn.execute(
                "ALTER TABLE users ADD COLUMN password_hash TEXT"
            )

        if "created_at" not in user_columns:
            conn.execute(
                "ALTER TABLE users ADD COLUMN created_at TEXT"
            )

        analysis_columns = [
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(analyses)"
            ).fetchall()
        ]

        if "user_id" not in analysis_columns:
            conn.execute(
                "ALTER TABLE analyses ADD COLUMN user_id INTEGER"
            )

        conn.commit()


# =========================================================
# REGISTER USER
# =========================================================

def register_user(username, email, password):

    username = username.strip()
    email = email.strip()

    if not username or not email or not password:
        return False, "All fields are required."

    salt, password_hash = hash_password(password)

    try:

        with get_connection() as conn:

            existing = conn.execute("""
                SELECT id
                FROM users
                WHERE username = ? OR email = ?
            """, (username, email)).fetchone()

            if existing:
                return False, "Username or email already exists."

            columns = [
                row["name"]
                for row in conn.execute(
                    "PRAGMA table_info(users)"
                ).fetchall()
            ]

            data = {}

            if "username" in columns:
                data["username"] = username

            if "email" in columns:
                data["email"] = email

            if "salt" in columns:
                data["salt"] = salt

            if "password_salt" in columns:
                data["password_salt"] = salt

            if "password_hash" in columns:
                data["password_hash"] = password_hash

            if "created_at" in columns:
                data["created_at"] = datetime.now().isoformat(
                    timespec="seconds"
                )

            # Handle old databases that require a legacy password column.
            if "password" in columns:
                data["password"] = password

            names = list(data.keys())
            placeholders = ", ".join(["?"] * len(names))
            column_names = ", ".join(names)

            conn.execute(
                f"INSERT INTO users ({column_names}) VALUES ({placeholders})",
                tuple(data[name] for name in names)
            )

            conn.commit()

        return True, "Account created successfully."

    except sqlite3.Error as error:
        return False, str(error)


# =========================================================
# LOGIN
# =========================================================

def authenticate_user(username_or_email, password):

    username_or_email = username_or_email.strip()

    with get_connection() as conn:

        user = conn.execute("""
            SELECT *
            FROM users
            WHERE username = ? OR email = ?
        """, (
            username_or_email,
            username_or_email
        )).fetchone()

        if user is None:
            return False, None

        columns = user.keys()

        stored_hash = (
            user["password_hash"]
            if "password_hash" in columns
            else None
        )

        salt = None

        if "salt" in columns and user["salt"]:
            salt = user["salt"]

        elif "password_salt" in columns and user["password_salt"]:
            salt = user["password_salt"]

        if salt and stored_hash:

            _, candidate_hash = hash_password(
                password,
                salt
            )

            if secrets.compare_digest(
                candidate_hash,
                stored_hash
            ):

                return True, {
                    "id": user["id"],
                    "username": user["username"],
                    "email": user["email"]
                }

        # Legacy SHA-256 support
        if stored_hash and not salt:

            legacy_hash = hashlib.sha256(
                password.encode("utf-8")
            ).hexdigest()

            if secrets.compare_digest(
                legacy_hash,
                stored_hash
            ):

                new_salt, new_hash = hash_password(password)

                if "salt" in columns:
                    conn.execute("""
                        UPDATE users
                        SET salt = ?, password_hash = ?
                        WHERE id = ?
                    """, (
                        new_salt,
                        new_hash,
                        user["id"]
                    ))

                elif "password_salt" in columns:
                    conn.execute("""
                        UPDATE users
                        SET password_salt = ?, password_hash = ?
                        WHERE id = ?
                    """, (
                        new_salt,
                        new_hash,
                        user["id"]
                    ))

                conn.commit()

                return True, {
                    "id": user["id"],
                    "username": user["username"],
                    "email": user["email"]
                }

        # Legacy plaintext support
        if "password" in columns:

            if user["password"] == password:

                new_salt, new_hash = hash_password(password)

                if "salt" in columns:
                    conn.execute("""
                        UPDATE users
                        SET salt = ?, password_hash = ?
                        WHERE id = ?
                    """, (
                        new_salt,
                        new_hash,
                        user["id"]
                    ))

                elif "password_salt" in columns:
                    conn.execute("""
                        UPDATE users
                        SET password_salt = ?, password_hash = ?
                        WHERE id = ?
                    """, (
                        new_salt,
                        new_hash,
                        user["id"]
                    ))

                conn.commit()

                return True, {
                    "id": user["id"],
                    "username": user["username"],
                    "email": user["email"]
                }

    return False, None


# =========================================================
# SAVE ANALYSIS
# =========================================================

def save_analysis(
    original_text,
    prediction,
    score,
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
            float(score),
            prediction,
            rewritten_text,
            datetime.now().isoformat(timespec="seconds")
        ))

        conn.commit()


# =========================================================
# HISTORY
# =========================================================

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

        return [
            {
                "id": row["id"],
                "created_at": row["created_at"],
                "prediction": row["prediction"],
                "score": row["ai_probability"],
                "text": row["original_text"],
                "improved_text": row["rewritten_text"] or ""
            }
            for row in rows
        ]


# =========================================================
# USER STATISTICS
# =========================================================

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


# =========================================================
# DELETE HISTORY
# =========================================================

def delete_history_item(record_id, user_id=None):

    with get_connection() as conn:

        if user_id is None:

            conn.execute("""
                DELETE FROM analyses
                WHERE id = ?
            """, (record_id,))

        else:

            conn.execute("""
                DELETE FROM analyses
                WHERE id = ? AND user_id = ?
            """, (record_id, user_id))

        conn.commit()
