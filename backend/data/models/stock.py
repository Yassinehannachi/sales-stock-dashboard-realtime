"""
models/stock.py — Stock Data-Access Layer
==========================================
Provides CRUD helpers that operate on the `stock` table.
Each function opens its own connection via `get_db()` and commits
before returning, keeping transactions short and explicit.
"""

from data.models.database import get_db


# ------------- READ -------------

def get_all_stock():
    """
    Fetch every row in the stock table.

    Returns
    -------
    list[dict]
        Example: [{"id": 1, "product_name": "Widget", "quantity": 40}, ...]
    """
    conn = get_db()
    rows = conn.execute("SELECT * FROM stock ORDER BY id").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_stock_by_id(stock_id: int):
    """
    Fetch a single stock row by its primary key.

    Returns
    -------
    dict | None
    """
    conn = get_db()
    row = conn.execute("SELECT * FROM stock WHERE id = ?", (stock_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_stock_by_name(product_name: str):
    """
    Fetch a single stock row by product name (case-insensitive).

    Returns
    -------
    dict | None
    """
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM stock WHERE LOWER(product_name) = LOWER(?)",
        (product_name,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


# ------------- CREATE / UPDATE -------------

def add_stock(product_name: str, quantity: int):
    """
    Insert a new product or increase the quantity if it already exists.

    Parameters
    ----------
    product_name : str
    quantity : int   (must be > 0)

    Returns
    -------
    dict   The inserted / updated row.
    """
    conn = get_db()
    existing = conn.execute(
        "SELECT * FROM stock WHERE LOWER(product_name) = LOWER(?)",
        (product_name,)
    ).fetchone()

    if existing:
        # Product exists → increase quantity
        new_qty = existing["quantity"] + quantity
        conn.execute(
            "UPDATE stock SET quantity = ? WHERE id = ?",
            (new_qty, existing["id"])
        )
        conn.commit()
        row = conn.execute("SELECT * FROM stock WHERE id = ?", (existing["id"],)).fetchone()
    else:
        # New product → insert
        conn.execute(
            "INSERT INTO stock (product_name, quantity) VALUES (?, ?)",
            (product_name, quantity)
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM stock WHERE LOWER(product_name) = LOWER(?)",
            (product_name,)
        ).fetchone()

    conn.close()
    return dict(row)


def update_stock_quantity(stock_id: int, quantity: int):
    """
    Set the quantity for a given stock item (absolute value).

    Returns
    -------
    dict | None   The updated row, or None if id not found.
    """
    conn = get_db()
    conn.execute(
        "UPDATE stock SET quantity = ? WHERE id = ?",
        (quantity, stock_id)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM stock WHERE id = ?", (stock_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def decrease_stock(product_name: str, quantity: int):
    """
    Decrease a product's stock by `quantity` units.
    Called internally when a sale is recorded.

    Returns
    -------
    bool   True if successful, False if insufficient stock.
    """
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM stock WHERE LOWER(product_name) = LOWER(?)",
        (product_name,)
    ).fetchone()

    if not row or row["quantity"] < quantity:
        conn.close()
        return False  # not enough stock

    conn.execute(
        "UPDATE stock SET quantity = quantity - ? WHERE id = ?",
        (quantity, row["id"])
    )
    conn.commit()
    conn.close()
    return True
