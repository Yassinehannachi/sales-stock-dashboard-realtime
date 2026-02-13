"""
services/stock_service.py — Stock Business Logic
==================================================
Thin service layer that wraps the data-access functions in
`models.stock` and adds any validation / formatting needed
by the REST endpoints.
"""

from models import stock as stock_model


def list_stock():
    """Return all stock items as a list of dicts."""
    return stock_model.get_all_stock()


def add_product(product_name: str, quantity: int):
    """
    Add a new product or increase existing product stock.

    Parameters
    ----------
    product_name : str   (required, non-empty)
    quantity : int       (must be > 0)

    Returns
    -------
    tuple(dict, int)
        (response_body, http_status_code)

    Sample success response:
        {"message": "Stock added successfully.", "stock": {...}}, 201
    """
    # --- Input validation ---
    if not product_name or not product_name.strip():
        return {"error": "product_name is required."}, 400
    if quantity is None or quantity <= 0:
        return {"error": "quantity must be a positive integer."}, 400

    item = stock_model.add_stock(product_name.strip(), quantity)
    return {"message": "Stock added successfully.", "stock": item}, 201


def update_product(stock_id: int, quantity: int):
    """
    Set the absolute quantity for a stock item.

    Returns
    -------
    tuple(dict, int)

    Sample error response:
        {"error": "Stock item not found."}, 404
    """
    if quantity is None or quantity < 0:
        return {"error": "quantity must be a non-negative integer."}, 400

    item = stock_model.update_stock_quantity(stock_id, quantity)
    if item is None:
        return {"error": "Stock item not found."}, 404

    return {"message": "Stock updated successfully.", "stock": item}, 200
