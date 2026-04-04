from sqlalchemy import String, Column, Boolean, DateTime
from datetime import datetime, timezone
from app.db.types import UUID
import uuid
from app.db.session import Base
from app.core.constants import ROLE_VIEWER


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String(150))                         # optional display name
    hashed_password = Column(String, nullable=False)
    role = Column(String(20), default=ROLE_VIEWER)        # viewer | analyst | admin
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))