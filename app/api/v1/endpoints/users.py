from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.schemas.user import UserCreate
from app.services.user_service import UserService

service = UserService()

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/")
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    return service.create_user(db, payload.email, payload.password)