"""
services/kpi_service.py — KPI Analytics Engine
================================================
Computes real-time Key Performance Indicators (KPIs) by querying
the latest state of the database.

KPIs returned:
  • total_revenue        – sum of (quantity × unit_price) across all sales
  • total_sales_count    – number of sale transactions
  • top_selling_product  – product with the highest total sold quantity
  • low_stock_products   – products whose stock quantity is below 5
"""

from data.models.database import get_db


def compute_kpis():
    """
    Calculate all dashboard KPIs from the current database state.

    Returns
    -------
    dict
        Example:
        {
            "total_revenue": 12450.0,
            "total_sales_count": 87,
            "top_selling_product": "Widget",
            "low_stock_products": [
                {"id": 3, "product_name": "Bolt", "quantity": 2}
            ]
        }
    """
    conn = get_db()

    # 1. Total revenue = SUM(quantity * unit_price) across all sales
    row = conn.execute(
        "SELECT COALESCE(SUM(quantity * unit_price), 0) AS total_revenue FROM sales"
    ).fetchone()
    total_revenue = round(row["total_revenue"], 2)

    # 2. Total number of sale transactions
    row = conn.execute("SELECT COUNT(*) AS cnt FROM sales").fetchone()
    total_sales_count = row["cnt"]

    # 3. Top-selling product (by total quantity sold)
    row = conn.execute("""
        SELECT product_name, SUM(quantity) AS total_qty
        FROM sales
        GROUP BY product_name
        ORDER BY total_qty DESC
        LIMIT 1
    """).fetchone()
    top_selling_product = row["product_name"] if row else None

    # 4. Low-stock products (quantity < 5)
    rows = conn.execute(
        "SELECT * FROM stock WHERE quantity < 5 ORDER BY quantity ASC"
    ).fetchall()
    low_stock_products = [dict(r) for r in rows]

    conn.close()

    return {
        "total_revenue": total_revenue,
        "total_sales_count": total_sales_count,
        "top_selling_product": top_selling_product,
        "low_stock_products": low_stock_products,
    }
