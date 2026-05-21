"""
database.py — SQLite storage for chat sessions, mood logs, and journal entries.
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path("serenity.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            role        TEXT NOT NULL,
            content     TEXT NOT NULL,
            emotion     TEXT,
            sentiment   TEXT,
            mood_score  REAL,
            timestamp   TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS journal_entries (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT,
            content     TEXT NOT NULL,
            emotion     TEXT,
            mood_score  REAL,
            timestamp   TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS mood_logs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            mood_score  REAL NOT NULL,
            emotion     TEXT,
            note        TEXT,
            timestamp   TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def save_message(role, content, emotion=None, sentiment=None, mood_score=None):
    conn = get_conn()
    conn.execute(
        "INSERT INTO messages (role, content, emotion, sentiment, mood_score, timestamp) VALUES (?,?,?,?,?,?)",
        (role, content, emotion, sentiment, mood_score, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_messages(limit=50):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM messages ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return list(reversed([dict(r) for r in rows]))


def log_mood(mood_score, emotion, note=""):
    conn = get_conn()
    conn.execute(
        "INSERT INTO mood_logs (mood_score, emotion, note, timestamp) VALUES (?,?,?,?)",
        (mood_score, emotion, note, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_mood_history(days=30):
    conn = get_conn()
    rows = conn.execute(
        """SELECT mood_score, emotion, timestamp FROM mood_logs
           WHERE timestamp >= datetime('now', ?)
           ORDER BY timestamp ASC""",
        (f"-{days} days",),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def save_journal(title, content, emotion=None, mood_score=None):
    conn = get_conn()
    conn.execute(
        "INSERT INTO journal_entries (title, content, emotion, mood_score, timestamp) VALUES (?,?,?,?,?)",
        (title, content, emotion, mood_score, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_journals():
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM journal_entries ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_session_stats():
    conn = get_conn()

    total = conn.execute("SELECT COUNT(*) as n FROM mood_logs").fetchone()["n"]

    avg_row = conn.execute("SELECT AVG(mood_score) as a FROM mood_logs").fetchone()
    avg_mood = avg_row["a"] if avg_row["a"] else 5.0

    dom_row = conn.execute(
        "SELECT emotion, COUNT(*) as cnt FROM mood_logs GROUP BY emotion ORDER BY cnt DESC LIMIT 1"
    ).fetchone()
    dominant = dom_row["emotion"] if dom_row else "—"

    conn.close()
    return {"total_sessions": total, "avg_mood": avg_mood, "dominant_emotion": dominant}
