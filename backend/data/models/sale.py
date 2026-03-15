"""
models/sale.py — Sales Data-Access Layer
=========================================
Provides helpers for inserting and querying the `sales` table.
"""

from data.models.database import get_db


def get_all_sales():
    """
    Return every sale record, newest first.

    Returns
    -------
    list[dict]
        Example:
        [{"id": 1, "product_name": "Widget", "quantity": 3,
          "unit_price": 12.5, "sale_date": "2026-02-12 09:30:00"}, ...]
    """
    conn = get_db()
    rows = conn.execute("SELECT * FROM sales ORDER BY sale_date DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def add_sale(product_name: str, quantity: int, unit_price: float):
    """
    Insert a new sale record.

    Parameters
    ----------
    product_name : str
    quantity : int
    unit_price : float

    Returns
    -------
    dict   The newly created sale row.
    """
    conn = get_db()
    conn.execute(
        "INSERT INTO sales (product_name, quantity, unit_price) VALUES (?, ?, ?)",
        (product_name, quantity, unit_price)
    )
    conn.commit()
    # Retrieve the row we just inserted
    row = conn.execute(
        "SELECT * FROM sales ORDER BY id DESC LIMIT 1"
    ).fetchone()
    conn.close()
    return dict(row)
