"""sale_repository.py
Repository abstraction for sales table operations.
"""

from data.models.database import get_db


class SaleRepository:
    """Encapsulates all sales-related persistence operations."""

    def list_all(self):
        conn = get_db()
        rows = conn.execute("SELECT * FROM sales ORDER BY sale_date DESC").fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def add(self, product_name: str, quantity: int, unit_price: float):
        conn = get_db()
        conn.execute(
            "INSERT INTO sales (product_name, quantity, unit_price) VALUES (?, ?, ?)",
            (product_name, quantity, unit_price),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM sales ORDER BY id DESC LIMIT 1").fetchone()
        conn.close()
        return dict(row)
