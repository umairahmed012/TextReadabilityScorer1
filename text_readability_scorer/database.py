"""Database operations for analysis history.

Two backends, chosen automatically:
- If the DATABASE_URL environment variable is set (as provided by
  Vercel's Neon Postgres integration), history is stored in that
  hosted Postgres database, so it persists between serverless requests.
- Otherwise history is stored in a local SQLite file, which is what
  happens when running on your own computer.

Both backends use the same table and the same function signatures,
so the rest of the app does not need to know which one is active.
"""

import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

if os.environ.get("VERCEL") == "1":
    DATABASE_PATH = Path("/tmp/analysis_history.db")
else:
    DATABASE_PATH = BASE_DIR / "data" / "analysis_history.db"


def _database_url():
    """Return the hosted Postgres URL, or None to use local SQLite."""
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        return None
    # Some providers hand out the older postgres:// scheme, which the
    # Postgres driver no longer accepts.
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    return url


def _create_table(cursor, postgres):
    """Create the history table if it does not already exist."""
    if postgres:
        # Serverless instances can run this at the same moment, and
        # concurrent CREATE TABLE IF NOT EXISTS statements can still
        # collide on the SERIAL sequence. A transaction-scoped
        # advisory lock serializes table creation safely.
        cursor.execute(
            "SELECT pg_advisory_xact_lock(hashtext('analyses_table_creation'))"
        )
    id_column = "SERIAL PRIMARY KEY" if postgres else "INTEGER PRIMARY KEY AUTOINCREMENT"
    score_column = "DOUBLE PRECISION" if postgres else "REAL"
    cursor.execute(
        f"""
        CREATE TABLE IF NOT EXISTS analyses (
            id {id_column},
            original_text TEXT NOT NULL,
            word_count INTEGER NOT NULL,
            sentence_count INTEGER NOT NULL,
            flesch_reading_ease {score_column},
            flesch_kincaid_grade {score_column},
            readability_classification TEXT NOT NULL,
            created_at TEXT NOT NULL,
            owner_id TEXT
        )
        """
    )
    # Migration for databases created before private history existed.
    if postgres:
        cursor.execute(
            "ALTER TABLE analyses ADD COLUMN IF NOT EXISTS owner_id TEXT"
        )
    else:
        columns = [row[1] for row in cursor.execute("PRAGMA table_info(analyses)")]
        if "owner_id" not in columns:
            cursor.execute("ALTER TABLE analyses ADD COLUMN owner_id TEXT")


@contextmanager
def _cursor():
    """Yield (cursor, placeholder) for whichever backend is active.

    The placeholder is "%s" for Postgres and "?" for SQLite. The table
    is created if needed on every use, so a failed first attempt at
    startup does not leave the app permanently without a table.
    """
    url = _database_url()
    if url:
        import psycopg2
        from psycopg2.extras import RealDictCursor

        connection = psycopg2.connect(url, connect_timeout=5)
        try:
            cursor = connection.cursor(cursor_factory=RealDictCursor)
            _create_table(cursor, postgres=True)
            yield cursor, "%s"
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
    else:
        DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(DATABASE_PATH)
        connection.row_factory = sqlite3.Row
        try:
            cursor = connection.cursor()
            _create_table(cursor, postgres=False)
            yield cursor, "?"
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


def _as_dict(row):
    """Convert a database row to a plain dict with a string date."""
    record = dict(row)
    # created_at is stored as text, but keep this guard so templates and
    # the PDF export always receive a displayable string.
    if not isinstance(record.get("created_at"), str):
        record["created_at"] = str(record.get("created_at"))
    return record


def init_db():
    """Create the history table if it does not already exist."""
    with _cursor():
        pass


def save_analysis(analysis, owner_id=None):
    """Save an analysis and return its database ID."""
    values = (
        analysis["original_text"],
        analysis["statistics"]["word_count"],
        analysis["statistics"]["sentence_count"],
        analysis["scores"].get("flesch_reading_ease"),
        analysis["scores"].get("flesch_kincaid_grade"),
        analysis["classification"]["name"],
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        owner_id,
    )
    with _cursor() as (cursor, placeholder):
        placeholders = ", ".join([placeholder] * len(values))
        returning = " RETURNING id" if placeholder == "%s" else ""
        cursor.execute(
            f"""
            INSERT INTO analyses (
                original_text,
                word_count,
                sentence_count,
                flesch_reading_ease,
                flesch_kincaid_grade,
                readability_classification,
                created_at,
                owner_id
            ) VALUES ({placeholders}){returning}
            """,
            values,
        )
        if placeholder == "%s":
            return cursor.fetchone()["id"]
        return cursor.lastrowid


def get_all_analyses(owner_id=None):
    """Return saved analyses, newest first, scoped to one visitor."""
    with _cursor() as (cursor, placeholder):
        if owner_id is None:
            cursor.execute(
                "SELECT * FROM analyses ORDER BY created_at DESC, id DESC"
            )
            return [_as_dict(row) for row in cursor.fetchall()]
        cursor.execute(
            f"SELECT * FROM analyses WHERE owner_id = {placeholder} "
            "ORDER BY created_at DESC, id DESC",
            (owner_id,),
        )
        return [_as_dict(row) for row in cursor.fetchall()]


def get_analysis(analysis_id):
    """Return one saved summary record, or None if it does not exist."""
    with _cursor() as (cursor, placeholder):
        cursor.execute(
            f"SELECT * FROM analyses WHERE id = {placeholder}",
            (analysis_id,),
        )
        row = cursor.fetchone()
        return _as_dict(row) if row else None


def delete_analysis(analysis_id, owner_id=None):
    """Delete one analysis record."""
    with _cursor() as (cursor, placeholder):
        if owner_id is None:
            cursor.execute(
                f"DELETE FROM analyses WHERE id = {placeholder}",
                (analysis_id,),
            )
        else:
            cursor.execute(
                f"DELETE FROM analyses WHERE id = {placeholder} "
                f"AND owner_id = {placeholder}",
                (analysis_id, owner_id),
            )


def clear_all_analyses(owner_id=None):
    """Delete analysis records, scoped to one visitor when given."""
    with _cursor() as (cursor, placeholder):
        if owner_id is None:
            cursor.execute("DELETE FROM analyses")
        else:
            cursor.execute(
                f"DELETE FROM analyses WHERE owner_id = {placeholder}",
                (owner_id,),
            )
