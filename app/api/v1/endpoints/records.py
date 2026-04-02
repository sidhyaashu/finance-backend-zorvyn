from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, get_db
from app.schemas.record import RecordCreate
from app.services.record_service import RecordService
from app.models.user import User
from app.core.permissions import require_role

service = RecordService()

router = APIRouter(prefix="/records", tags=["Records"])

@router.post("/")
def create_record(payload: RecordCreate, user_id: str, db: Session = Depends(get_db),current_user: User = Depends(require_role("admin"))):
    return service.create_record(db, user_id, payload)


@router.get("/")
def get_records(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return service.get_records(db, str(current_user.id))
