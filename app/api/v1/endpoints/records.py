from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.api.deps import get_current_user, get_db
from app.schemas.record import RecordCreate, RecordUpdate, RecordResponse
from app.services.record_service import RecordService
from app.models.user import User
from app.core.permissions import require_min_role, require_role

service = RecordService()

router = APIRouter(prefix="/records", tags=["Records"])


@router.post("/", response_model=RecordResponse, summary="Create a financial record")
def create_record(
    payload: RecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_min_role("analyst")),
):
    """Analysts and Admins can create records. Viewers cannot."""
    return service.create_record(db, current_user, payload)


@router.get("/all", summary="[Admin] All records across all users")
def get_all_records(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    """Admin-only: returns every non-deleted record across all users, paginated."""
    return service.get_all_records(db, page=page, page_size=page_size)


@router.get("/", summary="List own records with optional filters")
def get_records(
    record_type: Optional[str] = Query(None, alias="type", description="income or expense"),
    category: Optional[str] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """All authenticated users can view their own records."""
    return service.get_records(
        db, current_user,
        record_type=record_type,
        category=category,
        date_from=date_from,
        date_to=date_to,
        page=page,
        page_size=page_size,
    )


@router.put("/{record_id}", response_model=RecordResponse, summary="Update a financial record")
def update_record(
    record_id: str,
    payload: RecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_min_role("analyst")),
):
    """Analysts can update their own records. Admins can update any record."""
    return service.update_record(db, current_user, record_id, payload)


@router.delete("/{record_id}", summary="Soft-delete a financial record")
def delete_record(
    record_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_min_role("analyst")),
):
    """Analysts can delete their own records. Admins can delete any record."""
    return service.delete_record(db, current_user, record_id)
