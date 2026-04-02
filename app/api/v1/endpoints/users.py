from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.models.user import User
from app.schemas.user import UserCreate
from app.core.exceptions import AppException

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/")
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise AppException(400, "Email already exists")

    user = User(
        email=payload.email,
        hashed_password=payload.password
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user