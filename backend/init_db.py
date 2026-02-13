"""
init_db.py — Database Initializer with Sample Data
====================================================
Academic Project: Real-Time Sales & Stock BI Dashboard

This standalone script:
  1. Creates the SQLite database file (backend/sales_stock.db)
  2. Creates the Stock and Sales tables
  3. Inserts realistic sample data for local testing

Usage:
    cd backend
    python init_db.py

The generated database is fully compatible with the Flask backend
(models/database.py uses the same file path and table schema).

NOTE: Uses only the built-in `sqlite3` module — no external deps.
"""

import sqlite3
import os
from datetime import datetime, timedelta

# --------------- Database path ---------------
# Same path used by models/database.py so Flask picks it up directly.
_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_DB_PATH = os.path.join(_BASE_DIR, "sales_stock.db")


def create_tables(cursor):
    """Create the Stock and Sales tables if they don't already exist."""

    # ── Stock table ──
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stock (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT    NOT NULL UNIQUE,
            quantity      INTEGER NOT NULL DEFAULT 0
        )
    """)

    # ── Sales table ──
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT    NOT NULL,
            quantity      INTEGER NOT NULL,
            unit_price    REAL    NOT NULL,
            sale_date     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    print("  ✔  Tables created (stock, sales).")


def insert_sample_stock(cursor):
    """
    Insert sample stock products.
    Uses INSERT OR IGNORE so the script can be re-run safely
    without duplicating rows.
    """

    products = [
        ("Laptop",    20),
        ("Mouse",     100),
        ("Keyboard",  50),
        ("Monitor",   15),
        ("Printer",   5),
        ("USB Cable", 200),
    ]

    cursor.executemany(
        "INSERT OR IGNORE INTO stock (product_name, quantity) VALUES (?, ?)",
        products,
    )

    print(f"  ✔  Stock: {len(products)} products inserted.")


def insert_sample_sales(cursor):
    """
    Insert sample sale transactions with realistic dates
    spread over the last 7 days.
    """

    now = datetime.now()

    sales = [
        # (product_name, quantity, unit_price, sale_date)
        ("Laptop",   2,  2500.00, (now - timedelta(days=6)).strftime("%Y-%m-%d %H:%M:%S")),
        ("Mouse",    10, 25.00,   (now - timedelta(days=5)).strftime("%Y-%m-%d %H:%M:%S")),
        ("Keyboard", 5,  80.00,   (now - timedelta(days=3)).strftime("%Y-%m-%d %H:%M:%S")),
        ("Monitor",  1,  400.00,  (now - timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")),
        ("Printer",  1,  600.00,  (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")),
    ]

    cursor.executemany(
        "INSERT INTO sales (product_name, quantity, unit_price, sale_date) VALUES (?, ?, ?, ?)",
        sales,
    )

    print(f"  ✔  Sales: {len(sales)} transactions inserted.")


def main():
    """Entry point — create DB, tables, and seed data."""

    print(f"\n📦  Initializing database at: {_DB_PATH}\n")

    conn = sqlite3.connect(_DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")

    # Step 1 — Tables
    create_tables(cursor)

    # Step 2 — Sample stock
    insert_sample_stock(cursor)

    # Step 3 — Sample sales
    insert_sample_sales(cursor)

    conn.commit()
    conn.close()

    print("\n✅  Database initialized successfully with sample data!\n")


if __name__ == "__main__":
    main()
