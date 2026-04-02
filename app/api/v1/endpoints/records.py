from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.schemas.record import RecordCreate
from app.services.record_service import RecordService

service = RecordService()

router = APIRouter(prefix="/records", tags=["Records"])

@router.post("/")
def create_record(payload: RecordCreate, user_id: str, db: Session = Depends(get_db)):
    return service.create_record(db, user_id, payload)


@router.get("/")
def get_records(db: Session = Depends(get_db)):
    return service.get_records(db)