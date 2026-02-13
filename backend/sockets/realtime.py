"""
sockets/realtime.py — WebSocket Event Handlers
================================================
Registers SocketIO events and exposes helper functions that the
REST endpoints call to broadcast updates to every connected client.

Events emitted to clients:
  • "sale_added"     — payload includes the new sale + refreshed KPIs
  • "stock_updated"  — payload includes the updated stock item + refreshed KPIs
  • "kpi_refresh"    — payload with latest KPIs (sent on connect too)
"""

from services import kpi_service


# Will be set by `init_socketio()` in app.py
_socketio = None


def init_socketio(socketio):
    """
    Bind the SocketIO instance so this module can emit events.
    Also registers the connection handler.
    """
    global _socketio
    _socketio = socketio

    @socketio.on("connect")
    def handle_connect():
        """
        When a new client connects, immediately send them the
        current KPI snapshot so their dashboard is up-to-date.
        """
        kpis = kpi_service.compute_kpis()
        socketio.emit("kpi_refresh", kpis)
        print("→  Client connected – sent initial KPIs.")

    @socketio.on("disconnect")
    def handle_disconnect():
        print("←  Client disconnected.")


# --------------- Broadcast helpers ---------------
# Called by REST endpoint handlers after DB mutations.

def broadcast_sale_added(sale: dict):
    """
    Notify all connected clients that a new sale was recorded.
    Includes the sale data and a fresh KPI snapshot.
    """
    if _socketio is None:
        return
    kpis = kpi_service.compute_kpis()
    _socketio.emit("sale_added", {
        "sale": sale,
        "kpis": kpis,
    })
    print(f"⚡  Broadcast 'sale_added' for {sale.get('product_name')}")


def broadcast_stock_updated(stock_item: dict):
    """
    Notify all connected clients that stock was modified.
    Includes the updated stock item and a fresh KPI snapshot.
    """
    if _socketio is None:
        return
    kpis = kpi_service.compute_kpis()
    _socketio.emit("stock_updated", {
        "stock": stock_item,
        "kpis": kpis,
    })
    print(f"⚡  Broadcast 'stock_updated' for {stock_item.get('product_name')}")
