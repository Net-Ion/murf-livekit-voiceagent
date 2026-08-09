"""SQLite Memory Service for Bharat Finance Saathi.

Provides persistent storage for non-sensitive user profile data:
- user_id
- name
- language_preference
- schemes_checked
- eligibility_answers
- last_interaction timestamp
"""

import os
import sqlite3
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger("memory_service")

# Path to SQLite database file in the backend directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "bharat_memory.db")


def get_db_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    """Connect to SQLite database and configure row factory."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str = DB_PATH) -> None:
    """Initialize the SQLite database schema if not present."""
    try:
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                language_preference TEXT DEFAULT 'hi',
                schemes_checked TEXT DEFAULT '',
                eligibility_answers TEXT DEFAULT '',
                last_interaction TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()
        conn.close()
        logger.info(f"Initialized memory database at {db_path}")
    except Exception as e:
        logger.error(f"Failed to initialize memory database: {e}")
        raise


def lookup_user(user_id: str, db_path: str = DB_PATH) -> Optional[Dict[str, Any]]:
    """Look up a user's saved memory record by user_id.

    Returns dict with user details if found, or None if user does not exist.
    """
    if not user_id:
        return None
    try:
        init_db(db_path)
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT user_id, name, language_preference, schemes_checked, eligibility_answers, last_interaction FROM users WHERE user_id = ?",
            (user_id.strip(),),
        )
        row = cursor.fetchone()
        conn.close()
        if row:
            return {
                "user_id": row["user_id"],
                "name": row["name"],
                "language_preference": row["language_preference"],
                "schemes_checked": row["schemes_checked"],
                "eligibility_answers": row["eligibility_answers"],
                "last_interaction": row["last_interaction"],
            }
        return None
    except Exception as e:
        logger.error(f"Error looking up user_id {user_id}: {e}")
        return None


def save_user_memory(
    user_id: str,
    name: str = "",
    language_preference: str = "hi",
    schemes_checked: str = "",
    eligibility_answers: str = "",
    db_path: str = DB_PATH,
) -> bool:
    """Save or update non-sensitive user memory after explicit consent.

    Returns True if saved successfully, False otherwise.
    """
    if not user_id or not user_id.strip():
        logger.warning("Cannot save user memory without a valid user_id")
        return False
    try:
        init_db(db_path)
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO users (user_id, name, language_preference, schemes_checked, eligibility_answers, last_interaction)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(user_id) DO UPDATE SET
                name = COALESCE(NULLIF(excluded.name, ''), users.name),
                language_preference = COALESCE(NULLIF(excluded.language_preference, ''), users.language_preference),
                schemes_checked = CASE
                    WHEN excluded.schemes_checked != '' AND users.schemes_checked != '' AND users.schemes_checked NOT LIKE '%' || excluded.schemes_checked || '%'
                    THEN users.schemes_checked || ', ' || excluded.schemes_checked
                    WHEN excluded.schemes_checked != '' THEN excluded.schemes_checked
                    ELSE users.schemes_checked
                END,
                eligibility_answers = CASE
                    WHEN excluded.eligibility_answers != '' THEN excluded.eligibility_answers
                    ELSE users.eligibility_answers
                END,
                last_interaction = CURRENT_TIMESTAMP
            """,
            (
                user_id.strip(),
                name.strip(),
                language_preference.strip(),
                schemes_checked.strip(),
                eligibility_answers.strip(),
            ),
        )
        conn.commit()
        conn.close()
        logger.info(f"Successfully saved user memory for user_id: {user_id}")
        return True
    except Exception as e:
        logger.error(f"Error saving memory for user_id {user_id}: {e}")
        return False


def is_memory_enabled(db_path: str = DB_PATH) -> bool:
    """Check if memory database is connected and operational."""
    try:
        init_db(db_path)
        return os.path.exists(db_path)
    except Exception:
        return False


# Auto-initialize database schema on import
init_db()
