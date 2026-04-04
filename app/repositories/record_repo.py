from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.record import Record
from typing import Optional
from datetime import date


class RecordRepository:

    def create(self, db: Session, record: Record) -> Record:
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    def get_by_id(self, db: Session, record_id) -> Optional[Record]:
        return db.query(Record).filter(
            Record.id == record_id,
            Record.is_deleted == False
        ).first()

    def get_by_user(self, db: Session, user_id) -> list:
        return db.query(Record).filter(
            Record.user_id == user_id,
            Record.is_deleted == False
        ).all()

    def get_with_filters(
        self,
        db: Session,
        user_id,
        record_type: Optional[str] = None,
        category: Optional[str] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        skip: int = 0,
        limit: int = 20,
    ):
        q = db.query(Record).filter(
            Record.user_id == user_id,
            Record.is_deleted == False
        )
        if record_type:
            q = q.filter(Record.type == record_type)
        if category:
            q = q.filter(Record.category.ilike(f"%{category}%"))
        if date_from:
            q = q.filter(Record.date >= date_from)
        if date_to:
            q = q.filter(Record.date <= date_to)

        total = q.count()
        items = q.order_by(Record.date.desc()).offset(skip).limit(limit).all()
        return total, items

    def get_all(self, db: Session, skip: int = 0, limit: int = 20):
        """Admin view: all non-deleted records."""
        q = db.query(Record).filter(Record.is_deleted == False)
        total = q.count()
        items = q.order_by(Record.date.desc()).offset(skip).limit(limit).all()
        return total, items

    def update(self, db: Session, record: Record, payload: dict) -> Record:
        for field, value in payload.items():
            if value is not None:
                setattr(record, field, value)
        db.commit()
        db.refresh(record)
        return record

    def soft_delete(self, db: Session, record: Record) -> None:
        setattr(record, "is_deleted", True)
        db.commit()