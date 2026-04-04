"""
init_db.py — Programmatic database initialisation helper.

Alembic handles schema migrations in production.
This module is used by the entrypoint script and the test suite
to create tables when Alembic is not available (e.g., fresh SQLite
in-memory databases during testing).

Usage:
    from app.db.init_db import init_db
    init_db()
"""

from app.db.session import engine, Base

# Import all models so SQLAlchemy's metadata is fully populated
# before create_all() is called.
import app.db.base  # noqa: F401


def init_db(target_engine=None) -> None:
    """Create all tables that don't already exist.

    Safe to call multiple times — SQLAlchemy uses CREATE TABLE IF NOT EXISTS
    semantics under the hood.
    """
    bind_engine = target_engine or engine
    Base.metadata.create_all(bind=bind_engine)
