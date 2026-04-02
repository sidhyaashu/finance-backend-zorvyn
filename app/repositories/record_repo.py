from sqlalchemy.orm import Session
from app.models.record import Record

class RecordRepository:

    def create(self, db: Session, record: Record):
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    def get_all(self, db: Session):
        return db.query(Record).all()