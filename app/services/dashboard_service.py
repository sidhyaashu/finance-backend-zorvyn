import json
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.models.record import Record
from app.cache.redis import redis_client
from app.cache.cache_keys import dashboard_key
from app.core.constants import DASHBOARD_CACHE_TTL, RECORD_TYPE_INCOME, RECORD_TYPE_EXPENSE
from datetime import datetime, timezone
from collections import defaultdict


class DashboardService:

    def get_dashboard(self, db: Session, user_id: str) -> dict:
        cache_key = dashboard_key(user_id)

        cached = redis_client.get(cache_key)
        if cached:
            if isinstance(cached, bytes):
                cached = cached.decode("utf-8")
            return json.loads(cached)

        result = self._compute(db, user_id)
        redis_client.set(cache_key, json.dumps(result), ex=DASHBOARD_CACHE_TTL)
        return result

    def get_admin_dashboard(self, db: Session) -> dict:
        """System-wide aggregate across all users (not cached individually)."""
        return self._compute(db, user_id=None)

    # ------------------------------------------------------------------ #
    def _compute(self, db: Session, user_id=None) -> dict:
        base_q = db.query(Record).filter(Record.is_deleted == False)
        if user_id:
            base_q = base_q.filter(Record.user_id == user_id)

        # --- Income / Expense totals ---
        income_q = base_q.filter(Record.type == "income")
        expense_q = base_q.filter(Record.type == "expense")

        total_income = float(db.query(func.sum(Record.amount)).filter(
            Record.is_deleted == False,
            *([] if not user_id else [Record.user_id == user_id]),
            Record.type == RECORD_TYPE_INCOME
        ).scalar() or 0)

        total_expenses = float(db.query(func.sum(Record.amount)).filter(
            Record.is_deleted == False,
            *([] if not user_id else [Record.user_id == user_id]),
            Record.type == RECORD_TYPE_EXPENSE
        ).scalar() or 0)

        net_balance = round(total_income - total_expenses, 2)

        # --- Category totals ---
        cat_rows = (
            db.query(Record.category, Record.type, func.sum(Record.amount).label("total"))
            .filter(Record.is_deleted == False,
                    *([Record.user_id == user_id] if user_id else []))
            .group_by(Record.category, Record.type)
            .all()
        )
        # Net per category (income positive, expense negative)
        cat_map: dict = defaultdict(float)
        for row in cat_rows:
            cat = row.category or "Uncategorized"
            amt = float(row.total or 0)
            cat_map[cat] += amt if row.type == RECORD_TYPE_INCOME else -amt

        category_totals = [
            {"category": cat, "total": round(total, 2)}
            for cat, total in cat_map.items()
        ]

        # --- Monthly trends (last 6 months) ---
        now = datetime.now(timezone.utc)
        monthly_trends = []
        for i in range(5, -1, -1):  # 5 months ago → current
            month_offset = (now.month - 1 - i) % 12 + 1
            year_offset = now.year - ((i - now.month + 1) // 12 if i >= now.month else 0)
            label = f"{year_offset:04d}-{month_offset:02d}"

            q_month = db.query(Record.type, func.sum(Record.amount)).filter(
                Record.is_deleted == False,
                extract("year", Record.date) == year_offset,
                extract("month", Record.date) == month_offset,
                *([Record.user_id == user_id] if user_id else [])
            ).group_by(Record.type).all()

            t_income = 0.0
            t_expense = 0.0
            for rtype, rsum in q_month:
                if rtype == RECORD_TYPE_INCOME:
                    t_income = float(rsum or 0)
                else:
                    t_expense = float(rsum or 0)

            monthly_trends.append({
                "month": label,
                "total_income": t_income,
                "total_expenses": t_expense,
                "net": round(t_income - t_expense, 2),
            })

        # --- Recent activity (last 5 records) ---
        recent = (
            base_q.order_by(Record.date.desc(), Record.created_at.desc())
            .limit(5)
            .all()
        )
        recent_activity = [
            {
                "id": str(r.id),
                "amount": float(r.amount),
                "type": r.type,
                "category": r.category or "Uncategorized",
                "date": str(r.date),
            }
            for r in recent
        ]

        return {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_balance": net_balance,
            "category_totals": category_totals,
            "monthly_trends": monthly_trends,
            "recent_activity": recent_activity,
        }