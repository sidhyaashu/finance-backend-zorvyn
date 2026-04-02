import json
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.record import Record
from app.cache.redis import redis_client
from app.cache.cache_keys import dashboard_key


class DashboardService:

    def get_dashboard(self, db: Session, user_id: str):

        cache_key = dashboard_key(user_id)

        cached = redis_client.get(cache_key)
        if cached:
            if isinstance(cached, bytes):
                cached = cached.decode("utf-8")
            return json.loads(str(cached))

        total = db.query(func.sum(Record.amount)).filter(
            Record.user_id == user_id
        ).scalar() or 0

        result = {
            "total_balance": float(total)
        }

        redis_client.set(cache_key, json.dumps(result), ex=120)

        return result