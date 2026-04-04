from sqlalchemy import Column, DateTime, String, Numeric, Date, ForeignKey, Text, Boolean
from app.db.types import UUID
import uuid
from app.db.session import Base
from datetime import datetime, timezone
from app.core.constants import RECORD_TYPE_INCOME, RECORD_TYPE_EXPENSE


class Record(Base):
    __tablename__ = "records"

    id = Column(UUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(), ForeignKey("users.id"), nullable=False, index=True)
    amount = Column(Numeric(precision=12, scale=2), nullable=False)
    type = Column(String(10), nullable=False)          # RECORD_TYPE_INCOME or RECORD_TYPE_EXPENSE
    category = Column(String(100))
    date = Column(Date, nullable=False)
    notes = Column(Text)                               # optional description
    is_deleted = Column(Boolean, default=False, nullable=False)  # soft delete flag
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))