"""Stock service layer with dependency injection and domain events."""


class StockService:
    """Coordinates stock validation, persistence and event publication."""

    def __init__(self, stock_repository, event_bus):
        self.stock_repository = stock_repository
        self.event_bus = event_bus

    def list_stock(self):
        return self.stock_repository.list_all()

    def add_product(self, product_name: str, quantity: int):
        if not product_name or not product_name.strip():
            return {"error": "product_name is required."}, 400
        if quantity is None or quantity <= 0:
            return {"error": "quantity must be a positive integer."}, 400

        item = self.stock_repository.add_or_increase(product_name.strip(), quantity)
        self.event_bus.publish("stock.updated", {"stock": item})
        return {"message": "Stock added successfully.", "stock": item}, 201

    def update_product(self, stock_id: int, quantity: int):
        if quantity is None or quantity < 0:
            return {"error": "quantity must be a non-negative integer."}, 400

        item = self.stock_repository.update_quantity(stock_id, quantity)
        if item is None:
            return {"error": "Stock item not found."}, 404

        self.event_bus.publish("stock.updated", {"stock": item})
        return {"message": "Stock updated successfully.", "stock": item}, 200

    def delete_product(self, stock_id: int):
        product = self.stock_repository.get_by_id(stock_id)
        if not product:
            return {"error": "Product not found."}, 404

        self.stock_repository.delete_by_id(stock_id)
        self.event_bus.publish("stock.updated", {"stock": {"id": stock_id, "deleted": True}})
        return {"message": f"Product #{stock_id} deleted."}, 200
