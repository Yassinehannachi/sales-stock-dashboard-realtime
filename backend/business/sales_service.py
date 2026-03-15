"""Sales service layer with dependency injection and domain events."""


class SalesService:
    """Coordinates sales validation, stock changes and event publication."""

    def __init__(self, stock_repository, sale_repository, event_bus):
        self.stock_repository = stock_repository
        self.sale_repository = sale_repository
        self.event_bus = event_bus

    def list_sales(self):
        return self.sale_repository.list_all()

    def create_sale(self, product_name: str, quantity: int, unit_price: float):
        if not product_name or not product_name.strip():
            return {"error": "product_name is required."}, 400
        if quantity is None or quantity <= 0:
            return {"error": "quantity must be a positive integer."}, 400
        if unit_price is None or unit_price <= 0:
            return {"error": "unit_price must be a positive number."}, 400

        product_name = product_name.strip()
        stock_item = self.stock_repository.get_by_name(product_name)
        if stock_item is None:
            return {"error": f"Product '{product_name}' does not exist in stock."}, 404

        if stock_item["quantity"] < quantity:
            return {
                "error": (
                    f"Insufficient stock for '{product_name}'. "
                    f"Available: {stock_item['quantity']}, Requested: {quantity}."
                )
            }, 400

        success = self.stock_repository.decrease(product_name, quantity)
        if not success:
            return {"error": "Failed to decrease stock (race condition)."}, 500

        sale = self.sale_repository.add(product_name, quantity, unit_price)
        self.event_bus.publish("sale.created", {"sale": sale})
        return {"message": "Sale recorded successfully.", "sale": sale}, 201
