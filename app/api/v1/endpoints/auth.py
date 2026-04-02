from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.services.auth_service import AuthService
from app.core.tokens import create_access_token
from app.models.refresh_token import RefreshToken
from jose import jwt

router = APIRouter(prefix="/auth", tags=["Auth"])

service = AuthService()


@router.post("/login")
def login(email: str, password: str, db: Session = Depends(get_db)):
    return service.login(db, email, password)


@router.post("/refresh")
def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    payload = jwt.decode(refresh_token, "secret", algorithms=["HS256"])

    user_id = payload.get("sub")

    db_token = db.query(RefreshToken).filter(
        RefreshToken.token == refresh_token,
        RefreshToken.revoked == False
    ).first()

    if not db_token:
        raise Exception("Invalid refresh token")

    new_access_token = create_access_token(user_id)

    return {"access_token": new_access_token}

@router.post("/logout")
def logout(refresh_token: str, db: Session = Depends(get_db)):
    db_token = db.query(RefreshToken).filter(
        RefreshToken.token == refresh_token
    ).first()

    if db_token:
        db_token.revoked = True
        db.commit()

    return {"message": "Logged out"}