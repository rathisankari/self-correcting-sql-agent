"""
database/setup_db.py
---------------------
Creates the sample SQLite database (store.db) the agent queries.

Run once (or anytime you want to reset the data):
    python database/setup_db.py

If you already have a setup_db.py in your repo, compare against this —
keep whichever schema you're already using consistently across your docs
(04_Database_Design / Database_Design.md) and code.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "store.db")


def create_database():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            city TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            amount REAL NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    """)

    customers = [
        (1, "Arjun Mehta", "Chennai"),
        (2, "Sneha Rao", "Coimbatore"),
        (3, "Vikram Iyer", "Bengaluru"),
        (4, "Priya Nair", "Chennai"),
        (5, "Kiran Das", "Hyderabad"),
    ]

    orders = [
        (101, 1, "2026-07-02", 1250.00, "delivered"),
        (102, 2, "2026-07-05", 899.50, "delivered"),
        (103, 1, "2026-07-10", 430.00, "pending"),
        (104, 3, "2026-06-21", 2100.00, "delivered"),
        (105, 4, "2026-07-15", 560.00, "cancelled"),
        (106, 5, "2026-07-18", 1780.00, "delivered"),
        (107, 2, "2026-07-20", 300.00, "pending"),
        (108, 3, "2026-07-22", 999.00, "delivered"),
    ]

    cur.executemany("INSERT INTO customers VALUES (?, ?, ?)", customers)
    cur.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", orders)

    conn.commit()
    conn.close()
    print(f"Database created at {DB_PATH} with {len(customers)} customers and {len(orders)} orders.")


if __name__ == "__main__":
    create_database()
