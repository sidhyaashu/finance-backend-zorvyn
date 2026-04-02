from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.models.record import Record
from app.schemas.record import RecordCreate
from app.core.exceptions import AppException

router = APIRouter(prefix="/records", tags=["Records"])

@router.post("/")
def create_record(payload: RecordCreate, user_id: str, db: Session = Depends(get_db)):
    record = Record(
        user_id=user_id,
        amount=payload.amount,
        category=payload.category,
        date=payload.date
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/")
def get_records(db: Session = Depends(get_db)):
    records = db.query(Record).all()
    if not records:
        raise AppException(404, "No records found")
    return records