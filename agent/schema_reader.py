"""
agent/schema_reader.py
------------------------
TOOL 1: get_schema()

Used in the PERCEIVE stage — reads the database's table definitions so
the LLM knows what columns exist before it writes SQL.
"""

from database.connection import get_connection


def get_schema() -> str:
    """Returns all CREATE TABLE statements from the database as plain text."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT sql FROM sqlite_master WHERE type='table'")
    rows = cur.fetchall()
    conn.close()
    return "\n".join(row[0] for row in rows if row[0])
