"""
database/connection.py
------------------------
Single place that knows how to open a connection to store.db.
Keeps the DB path defined once instead of scattered across modules.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "store.db")


def get_connection():
    """Returns a new sqlite3 connection to the sample database."""
    return sqlite3.connect(DB_PATH)
