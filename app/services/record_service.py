from sqlalchemy.orm import Session
from app.repositories.record_repo import RecordRepository
from app.models.record import Record
from app.models.user import User
from app.core.exceptions import AppException
from app.core.permissions import ROLE_HIERARCHY
from app.utils.response import paginated_response
import json
from app.cache.redis import redis_client
from app.cache.cache_keys import user_records_key, dashboard_key
from typing import Optional
from datetime import date


class RecordService:

    def __init__(self):
        self.repo = RecordRepository()

    def create_record(self, db: Session, current_user: User, payload):
        record = Record(
            user_id=current_user.id,
            amount=payload.amount,
            type=payload.type.value,
            category=payload.category,
            date=payload.date,
            notes=payload.notes,
        )
        created = self.repo.create(db, record)
        # Invalidate caches
        redis_client.delete(user_records_key(str(current_user.id)))
        redis_client.delete(dashboard_key(str(current_user.id)))
        return created

    def get_records(
        self,
        db: Session,
        current_user: User,
        record_type: Optional[str] = None,
        category: Optional[str] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        page: int = 1,
        page_size: int = 20,
    ):
        skip = (page - 1) * page_size
        total, records = self.repo.get_with_filters(
            db,
            user_id=current_user.id,
            record_type=record_type,
            category=category,
            date_from=date_from,
            date_to=date_to,
            skip=skip,
            limit=page_size,
        )
        items = [self._serialize(r) for r in records]
        return paginated_response(items, total, page, page_size)

    def get_all_records(self, db: Session, page: int = 1, page_size: int = 20):
        """Admin-only: all records across all users."""
        skip = (page - 1) * page_size
        total, records = self.repo.get_all(db, skip=skip, limit=page_size)
        items = [self._serialize(r) for r in records]
        return paginated_response(items, total, page, page_size)

    def update_record(self, db: Session, current_user: User, record_id: str, payload):
        record = self.repo.get_by_id(db, record_id)
        if not record:
            raise AppException(404, "Record not found")

        # Ownership: non-admins can only edit their own records
        user_level = ROLE_HIERARCHY.get(str(current_user.role), 0)
        if str(record.user_id) != str(current_user.id) and user_level < ROLE_HIERARCHY["admin"]:
            raise AppException(403, "You do not have permission to edit this record")

        update_data = payload.model_dump(exclude_none=True)
        if "type" in update_data and hasattr(update_data["type"], "value"):
            update_data["type"] = update_data["type"].value

        updated = self.repo.update(db, record, update_data)
        # Invalidate caches
        redis_client.delete(user_records_key(str(record.user_id)))
        redis_client.delete(dashboard_key(str(record.user_id)))
        return updated

    def delete_record(self, db: Session, current_user: User, record_id: str):
        record = self.repo.get_by_id(db, record_id)
        if not record:
            raise AppException(404, "Record not found")

        user_level = ROLE_HIERARCHY.get(str(current_user.role), 0)
        if str(record.user_id) != str(current_user.id) and user_level < ROLE_HIERARCHY["admin"]:
            raise AppException(403, "You do not have permission to delete this record")

        self.repo.soft_delete(db, record)
        redis_client.delete(user_records_key(str(record.user_id)))
        redis_client.delete(dashboard_key(str(record.user_id)))
        return {"message": "Record deleted"}

    @staticmethod
    def _serialize(r: Record) -> dict:
        return {
            "id": str(r.id),
            "user_id": str(r.user_id),
            "amount": float(r.amount),
            "type": r.type,
            "category": r.category,
            "date": str(r.date),
            "notes": r.notes,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "updated_at": r.updated_at.isoformat() if r.updated_at else None,
        }