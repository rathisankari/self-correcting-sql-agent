"""
tests/test_sql_executor.py
-----------------------------
Proves the "recover from tool failure" requirement by calling
run_sql_query() with deliberately broken queries and confirming the
program never crashes — it always returns an error value instead.

Run:
    python -m pytest tests/test_sql_executor.py -v

(or run directly: python tests/test_sql_executor.py)
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from agent.sql_executor import run_sql_query


def test_nonexistent_column():
    success, result = run_sql_query("SELECT non_existent_column FROM orders")
    assert success is False
    assert "SQL ERROR" in result


def test_nonexistent_table():
    success, result = run_sql_query("SELECT * FROM nonexistent_table")
    assert success is False
    assert "SQL ERROR" in result


def test_zero_rows():
    success, result = run_sql_query("SELECT * FROM orders WHERE order_id = 999999")
    assert success is False
    assert "ZERO rows" in result


def test_valid_query_succeeds():
    success, result = run_sql_query("SELECT * FROM customers")
    assert success is True
    assert "rows" in result


if __name__ == "__main__":
    # Allows running this file directly without pytest, useful for a quick
    # demo-video moment showing the tool never crashes.
    tests = [
        ("Non-existent column", test_nonexistent_column),
        ("Non-existent table", test_nonexistent_table),
        ("Zero rows", test_zero_rows),
        ("Valid query", test_valid_query_succeeds),
    ]
    for name, fn in tests:
        fn()
        print(f"PASSED: {name} — program did not crash")
    print("\nAll failure-recovery tests passed.")
