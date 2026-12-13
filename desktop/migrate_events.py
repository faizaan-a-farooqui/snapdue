"""Import events from the legacy SQLite database into the Express JSON store."""
import hashlib
import json
import sqlite3
import tempfile
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_DIR / "data" / "events.db"
JSON_PATH = PROJECT_DIR / "data" / "events.json"
TAGS = {"academic", "recreational", "cocurricular", "none"}


def migrate() -> int:
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Legacy database not found: {DB_PATH}")
    if JSON_PATH.exists():
        raise FileExistsError(f"Refusing to overwrite existing event data: {JSON_PATH}")

    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT id, title, time, summary, tag, raw_text, text_hash, created_at "
            "FROM events ORDER BY id"
        ).fetchall()

    events = []
    for row in rows:
        raw_text = row["raw_text"] or ""
        tag = row["tag"] if row["tag"] in TAGS else "none"
        events.append({
            "id": str(row["id"]),
            "title": row["title"],
            "time": row["time"],
            "summary": row["summary"] or "",
            "tag": tag,
            "rawText": raw_text,
            "textHash": row["text_hash"] or hashlib.sha256(raw_text.encode()).hexdigest(),
            "createdAt": row["created_at"],
        })

    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=JSON_PATH.parent,
            prefix=".events-",
            suffix=".tmp",
            delete=False,
        ) as file:
            temporary_path = Path(file.name)
            json.dump(events, file, indent=2)
        temporary_path.replace(JSON_PATH)
    except Exception:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise
    return len(events)


if __name__ == "__main__":
    print(f"Imported {migrate()} events into {JSON_PATH}")
