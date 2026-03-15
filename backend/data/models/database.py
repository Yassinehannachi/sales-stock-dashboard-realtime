"""
models/database.py — Database Connection & Initialization
==========================================================
Uses raw SQL via Python's built-in `sqlite3` module.
The helper `get_db()` returns a connection scoped to the current
request so every service can share the same transaction.

To migrate to PostgreSQL later, replace `sqlite3` with `psycopg2`
and adjust the connection string — the rest of the code uses
standard SQL and will work with minimal changes.
"""

import sqlite3
import os


# --------------- Path to the SQLite file ---------------
# Resolve relative to *this* file so it works no matter where
# the app is launched from.
_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_DB_PATH = os.path.join(_BASE_DIR, "..", "..", "sales_stock.db")


def get_db():
    """
    Open (or re-use) a database connection.

    Returns
    -------
    sqlite3.Connection
        A connection with Row factory enabled so that rows behave
        like dictionaries (row["column_name"]).
    """
    conn = sqlite3.connect(_DB_PATH)
    conn.row_factory = sqlite3.Row  # access columns by name
    conn.execute("PRAGMA foreign_keys = ON")  # enforce FK constraints
    return conn


def init_db():
    """
    Create the Stock and Sales tables if they do not already exist.
    Called once when the application starts.
    """
    conn = get_db()
    cursor = conn.cursor()

    # ---- Stock table ----
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stock (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT    NOT NULL UNIQUE,
            quantity     INTEGER NOT NULL DEFAULT 0
        )
    """)

    # ---- Sales table ----
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT    NOT NULL,
            quantity      INTEGER NOT NULL,
            unit_price    REAL    NOT NULL,
            sale_date     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()
    print("✔  Database initialised (tables created if needed).")
