from sqlalchemy.orm import Session
from app.repositories.record_repo import RecordRepository
from app.models.record import Record
from app.models.user import User
from app.core.exceptions import AppException

class RecordService:

    def __init__(self):
        self.repo = RecordRepository()

    def create_record(self, db: Session, user_id, payload):
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise AppException(404, "User not found")

        record = Record(
            user_id=user_id,
            amount=payload.amount,
            category=payload.category,
            date=payload.date
        )

        return self.repo.create(db, record)

    def get_records(self, db: Session):
        records = self.repo.get_all(db)
        if not records:
            raise AppException(404, "No records found")
        return records