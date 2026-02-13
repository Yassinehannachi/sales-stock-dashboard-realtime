"""
services/sales_service.py — Sales Business Logic
==================================================
Handles sale creation with automatic stock deduction.
If inventory is insufficient the sale is rejected.
"""

from models import stock as stock_model
from models import sale as sale_model


def list_sales():
    """Return all sales records (newest first)."""
    return sale_model.get_all_sales()


def create_sale(product_name: str, quantity: int, unit_price: float):
    """
    Record a new sale and decrease stock atomically.

    Business rules
    ---------------
    1. Product must exist in stock.
    2. Available quantity must be >= requested quantity.
    3. Stock is decreased immediately on success.

    Parameters
    ----------
    product_name : str
    quantity : int       (> 0)
    unit_price : float   (> 0)

    Returns
    -------
    tuple(dict, int)

    Sample request body (JSON):
        {
            "product_name": "Widget",
            "quantity": 3,
            "unit_price": 12.50
        }

    Sample success response (201):
        {
            "message": "Sale recorded successfully.",
            "sale": {
                "id": 7,
                "product_name": "Widget",
                "quantity": 3,
                "unit_price": 12.5,
                "sale_date": "2026-02-12 10:45:00"
            }
        }

    Sample error response (400):
        {"error": "Insufficient stock for 'Widget'. Available: 2, Requested: 3."}
    """
    # --- Input validation ---
    if not product_name or not product_name.strip():
        return {"error": "product_name is required."}, 400
    if quantity is None or quantity <= 0:
        return {"error": "quantity must be a positive integer."}, 400
    if unit_price is None or unit_price <= 0:
        return {"error": "unit_price must be a positive number."}, 400

    product_name = product_name.strip()

    # --- Check stock availability ---
    stock_item = stock_model.get_stock_by_name(product_name)
    if stock_item is None:
        return {"error": f"Product '{product_name}' does not exist in stock."}, 404

    if stock_item["quantity"] < quantity:
        return {
            "error": (
                f"Insufficient stock for '{product_name}'. "
                f"Available: {stock_item['quantity']}, Requested: {quantity}."
            )
        }, 400

    # --- Decrease stock ---
    success = stock_model.decrease_stock(product_name, quantity)
    if not success:
        return {"error": "Failed to decrease stock (race condition)."}, 500

    # --- Record the sale ---
    sale = sale_model.add_sale(product_name, quantity, unit_price)

    return {"message": "Sale recorded successfully.", "sale": sale}, 201
