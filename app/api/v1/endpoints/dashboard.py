from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.services.dashboard_service import DashboardService
from app.models.user import User
from app.core.permissions import require_role

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

service = DashboardService()


@router.get("/", summary="Get personal financial summary (cached)")
def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Returns aggregated financial data for the authenticated user:
    - total_income, total_expenses, net_balance
    - category_totals, monthly_trends (last 6 months), recent_activity
    """
    return service.get_dashboard(db, str(current_user.id))


@router.get("/admin", summary="[Admin] System-wide financial summary")
def get_admin_dashboard(
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    """Admin-only endpoint returning aggregates across all users."""
    return service.get_admin_dashboard(db)