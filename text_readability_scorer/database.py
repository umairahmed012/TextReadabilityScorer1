"""SQLite database operations for analysis history."""
import os
import sqlite3
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

if os.environ.get("VERCEL") == "1":
    DATABASE_PATH = Path("/tmp/analysis_history.db")
else:
    DATABASE_PATH = BASE_DIR / "data" / "analysis_history.db"


def get_connection():
    """Create a database connection with rows returned as dictionaries."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """Create the history table if it does not already exist."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_text TEXT NOT NULL,
                word_count INTEGER NOT NULL,
                sentence_count INTEGER NOT NULL,
                flesch_reading_ease REAL,
                flesch_kincaid_grade REAL,
                readability_classification TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def save_analysis(analysis):
    """Save an analysis and return its database ID."""
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO analyses (
                original_text,
                word_count,
                sentence_count,
                flesch_reading_ease,
                flesch_kincaid_grade,
                readability_classification,
                created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                analysis["original_text"],
                analysis["statistics"]["word_count"],
                analysis["statistics"]["sentence_count"],
                analysis["scores"].get("flesch_reading_ease"),
                analysis["scores"].get("flesch_kincaid_grade"),
                analysis["classification"]["name"],
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        return cursor.lastrowid


def get_all_analyses():
    """Return all saved analyses, newest first."""
    with get_connection() as connection:
        return [dict(row) for row in connection.execute(
            "SELECT * FROM analyses ORDER BY created_at DESC, id DESC"
        ).fetchall()]


def get_analysis(analysis_id):
    """Return one saved summary record."""
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM analyses WHERE id = ?", (analysis_id,)
        ).fetchone()
        return dict(row) if row else None


def delete_analysis(analysis_id):
    """Delete one analysis record."""
    with get_connection() as connection:
        connection.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))


def clear_all_analyses():
    """Delete every analysis record."""
    with get_connection() as connection:
        connection.execute("DELETE FROM analyses")
