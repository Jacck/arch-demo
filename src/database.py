"""SQLite data layer - implements data_primary: sqlite."""
import sqlite3
import json
from pathlib import Path
from typing import Optional
from contextlib import contextmanager

DB_PATH = Path(__file__).parent.parent / "events.db"


def get_connection() -> sqlite3.Connection:
    """Get a database connection."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def get_db():
    """Context manager for database connections."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Initialize the database schema."""
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                event_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                payload TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS idempotency_keys (
                key TEXT PRIMARY KEY,
                response TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def store_event(event_id: str, timestamp: str, payload: dict) -> None:
    """Store an event in the database."""
    with get_db() as conn:
        conn.execute(
            "INSERT INTO events (event_id, timestamp, payload) VALUES (?, ?, ?)",
            (event_id, timestamp, json.dumps(payload))
        )


def get_event(event_id: str) -> Optional[dict]:
    """Retrieve an event by ID."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM events WHERE event_id = ?", (event_id,)
        ).fetchone()
        if row:
            return {
                "event_id": row["event_id"],
                "timestamp": row["timestamp"],
                "payload": json.loads(row["payload"])
            }
        return None


def store_idempotency_key(key: str, response: dict, created_at: str) -> None:
    """Store an idempotency key."""
    with get_db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO idempotency_keys (key, response, created_at) VALUES (?, ?, ?)",
            (key, json.dumps(response), created_at)
        )


def get_idempotency_key(key: str) -> Optional[dict]:
    """Retrieve a stored response by idempotency key."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT response FROM idempotency_keys WHERE key = ?", (key,)
        ).fetchone()
        if row:
            return json.loads(row["response"])
        return None
