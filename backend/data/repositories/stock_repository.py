"""stock_repository.py
Repository abstraction for stock table operations.
"""

from data.models.database import get_db


class StockRepository:
    """Encapsulates all stock-related persistence operations."""

    def list_all(self):
        conn = get_db()
        rows = conn.execute("SELECT * FROM stock ORDER BY id").fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_by_id(self, stock_id: int):
        conn = get_db()
        row = conn.execute("SELECT * FROM stock WHERE id = ?", (stock_id,)).fetchone()
        conn.close()
        return dict(row) if row else None

    def get_by_name(self, product_name: str):
        conn = get_db()
        row = conn.execute(
            "SELECT * FROM stock WHERE LOWER(product_name) = LOWER(?)",
            (product_name,),
        ).fetchone()
        conn.close()
        return dict(row) if row else None

    def add_or_increase(self, product_name: str, quantity: int):
        conn = get_db()
        existing = conn.execute(
            "SELECT * FROM stock WHERE LOWER(product_name) = LOWER(?)",
            (product_name,),
        ).fetchone()

        if existing:
            new_qty = existing["quantity"] + quantity
            conn.execute(
                "UPDATE stock SET quantity = ? WHERE id = ?",
                (new_qty, existing["id"]),
            )
            conn.commit()
            row = conn.execute(
                "SELECT * FROM stock WHERE id = ?",
                (existing["id"],),
            ).fetchone()
        else:
            conn.execute(
                "INSERT INTO stock (product_name, quantity) VALUES (?, ?)",
                (product_name, quantity),
            )
            conn.commit()
            row = conn.execute(
                "SELECT * FROM stock WHERE LOWER(product_name) = LOWER(?)",
                (product_name,),
            ).fetchone()

        conn.close()
        return dict(row)

    def update_quantity(self, stock_id: int, quantity: int):
        conn = get_db()
        conn.execute(
            "UPDATE stock SET quantity = ? WHERE id = ?",
            (quantity, stock_id),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM stock WHERE id = ?", (stock_id,)).fetchone()
        conn.close()
        return dict(row) if row else None

    def decrease(self, product_name: str, quantity: int):
        conn = get_db()
        row = conn.execute(
            "SELECT * FROM stock WHERE LOWER(product_name) = LOWER(?)",
            (product_name,),
        ).fetchone()

        if not row or row["quantity"] < quantity:
            conn.close()
            return False

        conn.execute(
            "UPDATE stock SET quantity = quantity - ? WHERE id = ?",
            (quantity, row["id"]),
        )
        conn.commit()
        conn.close()
        return True

    def delete_by_id(self, stock_id: int):
        conn = get_db()
        conn.execute("DELETE FROM stock WHERE id = ?", (stock_id,))
        conn.commit()
        conn.close()
