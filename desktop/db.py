import hashlib
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "events.db"
EDITABLE = {"title", "time", "summary", "tag"}


@contextmanager
def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    with _conn() as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                title      TEXT NOT NULL,
                time       TEXT,
                summary    TEXT,
                tag        TEXT NOT NULL,
                raw_text   TEXT,
                text_hash  TEXT UNIQUE,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def add_event(title, time, summary, tag, raw_text):
    """Returns the new id, or None if this exact OCR text was already saved."""
    text_hash = hashlib.sha256(raw_text.encode()).hexdigest()
    try:
        with _conn() as c:
            cur = c.execute(
                "INSERT INTO events (title, time, summary, tag, raw_text, text_hash) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (title, time, summary, tag, raw_text, text_hash),
            )
            return cur.lastrowid
    except sqlite3.IntegrityError:
        return None


def list_events():
    with _conn() as c:
        rows = c.execute(
            "SELECT id, title, time, summary, tag, created_at FROM events "
            "ORDER BY time IS NULL, time"
        ).fetchall()
    return [dict(r) for r in rows]


def update_event(event_id, fields: dict):
    fields = {k: v for k, v in fields.items() if k in EDITABLE}
    if not fields:
        return
    sets = ", ".join(f"{k} = ?" for k in fields)
    with _conn() as c:
        c.execute(f"UPDATE events SET {sets} WHERE id = ?", (*fields.values(), event_id))


def delete_event(event_id):
    with _conn() as c:
        c.execute("DELETE FROM events WHERE id = ?", (event_id,))