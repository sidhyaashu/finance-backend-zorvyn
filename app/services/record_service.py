from sqlalchemy.orm import Session
from app.repositories.record_repo import RecordRepository
from app.models.record import Record
from app.models.user import User
from app.core.exceptions import AppException
import json
from app.cache.redis import redis_client
from app.cache.cache_keys import user_records_key
from app.cache.cache_keys import dashboard_key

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

        created_record = self.repo.create(db, record)

        redis_client.delete(user_records_key(str(user_id)))
        redis_client.delete(dashboard_key(str(user_id)))

        return created_record

    def get_records(self, db: Session, user_id: str):

        cache_key = user_records_key(user_id)

        cached = redis_client.get(cache_key)
        if cached:
            return json.loads(str(cached))

        records = self.repo.get_by_user(db, user_id)

        result = [
            {
                "id": str(r.id),
                "amount": float(r.amount),
                "category": r.category
            }
            for r in records
        ]

        redis_client.set(cache_key, json.dumps(result), ex=60)

        return result