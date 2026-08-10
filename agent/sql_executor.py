"""
agent/sql_executor.py
------------------------
TOOL 2: run_sql_query()

Used in the ACT stage — executes SQL against the database.

IMPORTANT: this function NEVER raises an exception. Every error is caught
and returned as data: (False, "SQL ERROR: ..."). This is what lets the
Agent Loop's OBSERVE stage catch a failure and retry instead of the whole
program crashing — this is the "recover from tool failure" requirement.
"""

from database.connection import get_connection
import sqlite3


def run_sql_query(query: str):
    """
    Executes a SQL query.
    Returns (success: bool, result_or_error).

    success=True  -> result_or_error is {"columns": [...], "rows": [...]}
    success=False -> result_or_error is a human-readable error string
    """
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(query)

        if query.strip().lower().startswith("select"):
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description] if cur.description else []
            conn.close()
            if not rows:
                return False, "Query executed but returned ZERO rows."
            return True, {"columns": columns, "rows": rows}
        else:
            conn.commit()
            conn.close()
            return True, "Statement executed successfully."

    except sqlite3.Error as e:
        return False, f"SQL ERROR: {str(e)}"
