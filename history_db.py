import sqlite3
import os
from datetime import datetime

_DB_DIR = os.path.join(os.path.expanduser("~"), ".kanji-catcher")
_DB_PATH = os.path.join(_DB_DIR, "history.db")


def _get_conn() -> sqlite3.Connection:
    os.makedirs(_DB_DIR, exist_ok=True)
    conn = sqlite3.connect(_DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS history (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            original   TEXT NOT NULL,
            katakana   TEXT NOT NULL,
            romaji     TEXT NOT NULL,
            english    TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL
        )
        """
    )
    try:
        conn.execute("ALTER TABLE history ADD COLUMN english TEXT NOT NULL DEFAULT ''")
        conn.commit()
    except sqlite3.OperationalError:
        pass
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_history_original ON history(original)"
    )
    conn.commit()
    return conn


_conn = _get_conn()


def add_entry(original: str, katakana: str, romaji: str, english: str = "") -> int:
    cur = _conn.execute(
        "INSERT INTO history (original, katakana, romaji, english, created_at) VALUES (?, ?, ?, ?, ?)",
        (original, katakana, romaji, english, datetime.now().isoformat(timespec="seconds")),
    )
    _conn.commit()
    return cur.lastrowid


def get_all(search: str = "") -> list[dict]:
    if search:
        like = f"%{search}%"
        rows = _conn.execute(
            "SELECT * FROM history WHERE original LIKE ? OR katakana LIKE ? OR romaji LIKE ? OR english LIKE ? ORDER BY id DESC",
            (like, like, like, like),
        ).fetchall()
    else:
        rows = _conn.execute("SELECT * FROM history ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


def delete_entry(entry_id: int) -> None:
    _conn.execute("DELETE FROM history WHERE id = ?", (entry_id,))
    _conn.commit()


def clear_all() -> None:
    _conn.execute("DELETE FROM history")
    _conn.commit()


def export_csv(path: str) -> int:
    rows = get_all()
    import csv

    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["Original", "Katakana", "Romaji", "English", "Date"])
        for r in rows:
            writer.writerow([r["original"], r["katakana"], r["romaji"], r.get("english", ""), r["created_at"]])
    return len(rows)
