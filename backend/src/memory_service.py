import os
import re
import sqlite3
import logging
from datetime import datetime
from typing import Optional, Dict, Any, List

logger = logging.getLogger("memory_service")

# Path to SQLite database file in the backend directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "bharat_memory.db")


def get_db_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    """Connect to SQLite database and configure row factory."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def sanitize_text(text: str) -> str:
    """Sanitize sensitive financial information from text before persistence.
    Redacts OTPs, PINs, passwords, full account numbers, and card numbers.
    """
    if not text:
        return ""
    # Redact Card Numbers with hyphens or spaces (e.g. 4532-7123-8910-1112)
    text = re.sub(r'\b\d{4}[ -]\d{4}[ -]\d{4}[ -]\d{4}\b', '[REDACTED_CARD]', text)
    # Redact Card Numbers (15-16 contiguous digits)
    text = re.sub(r'\b\d{15,16}\b', '[REDACTED_CARD]', text)
    # Redact Full Account Numbers (9 to 14 or 17-18 contiguous digits)
    text = re.sub(r'\b\d{9,14}\b', '[REDACTED_ACCOUNT]', text)
    text = re.sub(r'\b\d{17,18}\b', '[REDACTED_ACCOUNT]', text)
    # Redact explicit OTP, PIN, password, passcode, cvv labels with values
    text = re.sub(r'(?i)\b(otp|pin|password|passcode|cvv)\b\s*[:=]?\s*\w+', r'\1: [REDACTED]', text)
    # Redact standalone 4-6 digit numerical codes (frequently OTPs or PINs)
    text = re.sub(r'\b\d{4,6}\b', '[REDACTED_CODE]', text)
    return text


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
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS escalations (
                id TEXT PRIMARY KEY,
                name TEXT,
                issue TEXT,
                checks_done TEXT,
                urgency TEXT,
                language TEXT,
                follow_up TEXT,
                status TEXT DEFAULT 'OPEN',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS call_analytics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                outcome TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()
        conn.close()
        logger.info(f"Initialized memory database at {db_path}")
    except Exception as e:
        logger.error(f"Failed to initialize memory database: {e}")
        raise


def create_escalation_record(
    name: str = "",
    issue: str = "",
    checks_done: str = "",
    urgency: str = "MEDIUM",
    language: str = "en",
    follow_up: str = "phone",
    db_path: str = DB_PATH,
) -> Dict[str, Any]:
    """Create a new escalation record in SQLite with status='OPEN' and unique reference ID.

    Generates reference ID format: BFS-YYYYMMDD-HHMMSS
    Returns dict containing reference id and status.
    """
    init_db(db_path)
    ref_id = f"BFS-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

    clean_name = sanitize_text(name.strip())
    clean_issue = sanitize_text(issue.strip())
    clean_checks = sanitize_text(checks_done.strip())
    clean_urgency = urgency.strip().upper() if urgency else "MEDIUM"
    clean_lang = language.strip() if language else "en"
    clean_followup = follow_up.strip() if follow_up else "phone"

    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO escalations (id, name, issue, checks_done, urgency, language, follow_up, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'OPEN', CURRENT_TIMESTAMP)
        """,
        (ref_id, clean_name, clean_issue, clean_checks, clean_urgency, clean_lang, clean_followup),
    )
    conn.commit()
    conn.close()
    logger.info(f"Created escalation record {ref_id} with status OPEN")
    return {
        "id": ref_id,
        "status": "OPEN",
        "name": clean_name,
        "issue": clean_issue,
        "checks_done": clean_checks,
        "urgency": clean_urgency,
        "language": clean_lang,
        "follow_up": clean_followup,
    }


def get_open_escalations(db_path: str = DB_PATH) -> List[Dict[str, Any]]:
    """Retrieve all open escalations ordered by newest first."""
    try:
        init_db(db_path)
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, name, issue, checks_done, urgency, language, follow_up, status, created_at
            FROM escalations
            WHERE status = 'OPEN'
            ORDER BY created_at DESC
            """
        )
        rows = cursor.fetchall()
        conn.close()
        return [
            {
                "id": row["id"],
                "name": row["name"],
                "issue": row["issue"],
                "checks_done": row["checks_done"],
                "urgency": row["urgency"],
                "language": row["language"],
                "follow_up": row["follow_up"],
                "status": row["status"],
                "created_at": row["created_at"],
            }
            for row in rows
        ]
    except Exception as e:
        logger.error(f"Error fetching open escalations: {e}")
        return []


def print_open_escalations(db_path: str = DB_PATH) -> None:
    """Print all open escalations to console for demo purposes."""
    records = get_open_escalations(db_path)
    print(f"\n=== OPEN ESCALATIONS ({len(records)} found) ===")
    for rec in records:
        print(f"ID: {rec['id']} | Urgency: {rec['urgency']} | Status: {rec['status']} | Created: {rec['created_at']}")
        print(f"Name: {rec['name']} | Language: {rec['language']} | Follow-up: {rec['follow_up']}")
        print(f"Issue: {rec['issue']}")
        print(f"Checks Done: {rec['checks_done']}")
        print("-" * 50)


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


def record_call_outcome(outcome: str, db_path: str = DB_PATH) -> bool:
    """Record a call outcome ('success' or 'failed') into call_analytics table."""
    clean_outcome = outcome.strip().lower() if outcome else ""
    if clean_outcome not in ("success", "failed"):
        logger.warning(f"Invalid call outcome: {outcome}")
        return False
    try:
        init_db(db_path)
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO call_analytics (outcome) VALUES (?)",
            (clean_outcome,)
        )
        conn.commit()
        conn.close()
        logger.info(f"Recorded call outcome: {clean_outcome}")
        return True
    except Exception as e:
        logger.error(f"Failed to record call outcome '{outcome}': {e}")
        return False


def get_call_stats(db_path: str = DB_PATH) -> Dict[str, Any]:
    """Retrieve call statistics from call_analytics table.

    Returns:
        { "total": int, "success": int, "failed": int, "success_rate": float }
    """
    try:
        init_db(db_path)
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT outcome, COUNT(*) as count FROM call_analytics GROUP BY outcome")
        rows = cursor.fetchall()
        conn.close()

        counts = {row["outcome"]: row["count"] for row in rows}
        success = counts.get("success", 0)
        failed = counts.get("failed", 0)
        total = success + failed
        success_rate = round((success / total) * 100, 2) if total > 0 else 0.0

        return {
            "total": total,
            "success": success,
            "failed": failed,
            "success_rate": success_rate
        }
    except Exception as e:
        logger.error(f"Error fetching call stats: {e}")
        return {
            "total": 0,
            "success": 0,
            "failed": 0,
            "success_rate": 0.0
        }


# Auto-initialize database schema on import
init_db()

