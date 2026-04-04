from pydantic import BaseModel
from typing import List


class CategoryTotal(BaseModel):
    category: str
    total: float


class MonthlyTrend(BaseModel):
    month: str
    total_income: float
    total_expenses: float
    net: float


class RecentRecord(BaseModel):
    id: str
    amount: float
    type: str
    category: str
    date: str


class DashboardResponse(BaseModel):
    total_income: float
    total_expenses: float
    net_balance: float
    category_totals: List[CategoryTotal]
    monthly_trends: List[MonthlyTrend]
    recent_activity: List[RecentRecord]
