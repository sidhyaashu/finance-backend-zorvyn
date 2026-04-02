from sqlalchemy.orm import Session
from app.models.record import Record

class RecordRepository:

    def create(self, db: Session, record: Record):
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    def get_by_user(self, db: Session, user_id):
        return db.query(Record).filter(Record.user_id == user_id).all()