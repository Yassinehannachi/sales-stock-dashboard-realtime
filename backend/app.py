"""
app.py — Main Entry Point
===========================
Real-Time Sales & Stock Intelligence Dashboard — Backend

Start the server:
    pip install -r requirements.txt
    python app.py

The server exposes:
  • REST API endpoints under /api/...
  • WebSocket events via Flask-SocketIO

API Endpoints
─────────────
  Stock
    GET   /api/stock             → list all stock items
    POST  /api/stock/add         → add a product or increase quantity
    PUT   /api/stock/update/<id> → set quantity for a stock item

  Sales
    GET   /api/sales             → list all sales (newest first)
    POST  /api/sales/add         → record a sale (auto-decreases stock)

  KPI
    GET   /api/kpi               → real-time analytics dashboard data

WebSocket Events (emitted to clients)
──────────────────────────────────────
  "sale_added"     — when a new sale is recorded
  "stock_updated"  — when stock quantity changes
  "kpi_refresh"    — on initial client connection

Sample JSON Requests / Responses
────────────────────────────────
  POST /api/stock/add
  Request:  {"product_name": "Widget", "quantity": 50}
  Response: {"message": "Stock added successfully.",
             "stock": {"id": 1, "product_name": "Widget", "quantity": 50}}

  POST /api/sales/add
  Request:  {"product_name": "Widget", "quantity": 3, "unit_price": 12.50}
  Response: {"message": "Sale recorded successfully.",
             "sale": {"id": 1, "product_name": "Widget", "quantity": 3,
                      "unit_price": 12.5, "sale_date": "2026-02-12 10:00:00"}}

  GET /api/kpi
  Response: {"total_revenue": 37.5, "total_sales_count": 1,
             "top_selling_product": "Widget",
             "low_stock_products": []}
"""

import os
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO

from config import Config
from models.database import init_db
from services import stock_service, sales_service, kpi_service
from sockets.realtime import init_socketio, broadcast_sale_added, broadcast_stock_updated

# ──────────────────────────────────────────────
# Application & Extension Setup
# ──────────────────────────────────────────────

# Path to the frontend folder (sibling of backend/)
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR)
app.config.from_object(Config)

# Enable CORS so the frontend (possibly on another origin) can call the API
CORS(app)

# Initialise Flask-SocketIO (uses threading async mode for compatibility)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

# Register WebSocket event handlers
init_socketio(socketio)

# ──────────────────────────────────────────────
# Database — create tables on first run
# ──────────────────────────────────────────────

with app.app_context():
    init_db()

# ══════════════════════════════════════════════
#  Frontend — Serve index.html & static assets
# ══════════════════════════════════════════════


@app.route("/")
def serve_dashboard():
    """Serve the main dashboard page at the root URL."""
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:path>")
def serve_frontend_files(path):
    """Serve CSS, JS, and other static files from the frontend folder."""
    return send_from_directory(FRONTEND_DIR, path)


# ══════════════════════════════════════════════
#  REST API — Stock
# ══════════════════════════════════════════════


@app.route("/api/stock", methods=["GET"])
def api_get_stock():
    """Return every product in the stock table."""
    items = stock_service.list_stock()
    return jsonify(items), 200


@app.route("/api/stock/add", methods=["POST"])
def api_add_stock():
    """Add a new product or increase the quantity of an existing one.

    Expected JSON body:
        {"product_name": "Widget", "quantity": 50}
    """
    data = request.get_json(force=True)
    product_name = data.get("product_name", "")
    quantity = data.get("quantity", 0)
    body, status = stock_service.add_product(product_name, quantity)

    # If the product was successfully added / updated, broadcast the change
    if status == 201:
        broadcast_stock_updated(body.get("stock", {}))

    return jsonify(body), status


@app.route("/api/stock/update/<int:stock_id>", methods=["PUT"])
def api_update_stock(stock_id):
    """Set the absolute quantity for an existing stock item.

    Expected JSON body:
        {"quantity": 25}
    """
    data = request.get_json(force=True)
    quantity = data.get("quantity", 0)
    body, status = stock_service.update_product(stock_id, quantity)

    if status == 200:
        broadcast_stock_updated(body.get("stock", {}))

    return jsonify(body), status


# ══════════════════════════════════════════════
#  REST API — Sales
# ══════════════════════════════════════════════


@app.route("/api/sales", methods=["GET"])
def api_get_sales():
    """Return all sales, newest first."""
    items = sales_service.list_sales()
    return jsonify(items), 200


@app.route("/api/sales/add", methods=["POST"])
def api_add_sale():
    """Record a new sale.  Automatically decreases the product's stock.

    Expected JSON body:
        {"product_name": "Widget", "quantity": 3, "unit_price": 12.50}
    """
    data = request.get_json(force=True)
    product_name = data.get("product_name", "")
    quantity = data.get("quantity", 0)
    unit_price = data.get("unit_price", 0)
    body, status = sales_service.create_sale(product_name, quantity, unit_price)

    if status == 201:
        broadcast_sale_added(body.get("sale", {}))

    return jsonify(body), status


# ══════════════════════════════════════════════
#  REST API — KPIs
# ══════════════════════════════════════════════


@app.route("/api/kpi", methods=["GET"])
def api_get_kpi():
    """Return computed KPI data for the dashboard cards."""
    kpis = kpi_service.compute_kpis()
    return jsonify(kpis), 200


# ══════════════════════════════════════════════
#  Delete Stock
# ══════════════════════════════════════════════


@app.route("/api/stock/delete/<int:stock_id>", methods=["DELETE"])
def api_delete_stock(stock_id):
    """Remove a product from the stock table entirely."""
    from models.stock import get_stock_by_id
    from models.database import get_db

    product = get_stock_by_id(stock_id)
    if not product:
        return jsonify({"error": "Product not found."}), 404

    db = get_db()
    db.execute("DELETE FROM stock WHERE id = ?", (stock_id,))
    db.commit()

    broadcast_stock_updated({"id": stock_id, "deleted": True})
    return jsonify({"message": f"Product #{stock_id} deleted."}), 200


# ══════════════════════════════════════════════
#  Entry Point
# ══════════════════════════════════════════════

if __name__ == "__main__":
    port = int(os.environ.get("PORT", Config.PORT))
    host = os.environ.get("HOST", Config.HOST)
    debug = os.environ.get("DEBUG", str(Config.DEBUG)).lower() == "true"

    print(f"\n{'═' * 50}")
    print(f"  StockPulse Dashboard — Backend")
    print(f"  http://{host}:{port}")
    print(f"{'═' * 50}\n")

    socketio.run(app, host=host, port=port, debug=debug)
