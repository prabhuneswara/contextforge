
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "contextforge.db"

ALLOWED_TABLES = {"developers", "projects", "tasks"}


def get_connection():
    conn = sqlite3.connect(
        DB_PATH.resolve().as_uri() + "?mode=ro",
        uri=True
    )
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only = ON")
    return conn


def list_tables():
    return {
        "tables": sorted(ALLOWED_TABLES)
    }


def describe_table(table_name):
    if table_name not in ALLOWED_TABLES:
        return {"error": "Table not allowed"}

    conn = get_connection()

    try:
        rows = conn.execute(
            f"PRAGMA table_info({table_name})"
        ).fetchall()

        return {
            "table": table_name,
            "columns": [dict(row) for row in rows]
        }

    finally:
        conn.close()


def get_table_data(table_name):
    if table_name not in ALLOWED_TABLES:
        return {"error": "Table not allowed"}

    conn = get_connection()

    try:
        rows = conn.execute(
            f"SELECT * FROM {table_name} LIMIT 100"
        ).fetchall()

        return {
            "table": table_name,
            "rows": [dict(row) for row in rows]
        }

    finally:
        conn.close()


def get_task_summary():
    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT status, COUNT(*) AS total
            FROM tasks
            GROUP BY status
        """).fetchall()

        return {
            "summary": [dict(row) for row in rows]
        }

    finally:
        conn.close()


def get_developer_tasks(developer_name):
    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT
                developers.name AS developer,
                tasks.title,
                projects.name AS project,
                tasks.status,
                tasks.priority
            FROM tasks
            JOIN developers
                ON tasks.developer_id = developers.id
            JOIN projects
                ON tasks.project_id = projects.id
            WHERE developers.name = ? COLLATE NOCASE
            LIMIT 100
        """, (developer_name,)).fetchall()

        return {
            "developer": developer_name,
            "tasks": [dict(row) for row in rows]
        }

    finally:
        conn.close()
