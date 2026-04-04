"""
Cross-database UUID type.

Uses PostgreSQL's native UUID column when running against Postgres,
and falls back to a CHAR(36) / String column for SQLite (used in tests).
"""
import uuid as _uuid

from sqlalchemy import String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.types import TypeDecorator


class UUID(TypeDecorator):
    """
    Database-agnostic UUID type.
    - PostgreSQL: stored as a native UUID column.
    - SQLite / other: stored as a 36-char string.
    """

    impl = String(36)
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        return dialect.type_descriptor(String(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        if dialect.name == "postgresql":
            return value if isinstance(value, _uuid.UUID) else _uuid.UUID(str(value))
        return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        return _uuid.UUID(str(value))
