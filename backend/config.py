"""
config.py — Application Configuration
======================================
Centralizes all configuration settings for the Flask application.
Structured so you can easily switch from SQLite (development) to
PostgreSQL (production) by changing the DATABASE_URI value.
"""

import os


class Config:
    """Base configuration shared across all environments."""

    # Secret key for session management and SocketIO security
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-in-production")

    # --------------- Database ---------------
    # SQLite for local development (file stored next to app.py)
    # To switch to PostgreSQL, set the DATABASE_URI env var:
    #   export DATABASE_URI="postgresql://user:pass@host:5432/dbname"
    DATABASE_URI = os.environ.get(
        "DATABASE_URI",
        "sqlite:///sales_stock.db"  # default: local SQLite file
    )

    # --------------- Server -----------------
    # Cloud platforms (Render / Railway) inject PORT automatically
    PORT = int(os.environ.get("PORT", 5000))
    HOST = "0.0.0.0"  # accept connections from any network interface
    DEBUG = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
