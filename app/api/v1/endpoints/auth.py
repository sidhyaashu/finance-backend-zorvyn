from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.services.auth_service import AuthService
from app.core.tokens import create_access_token, SECRET_KEY, ALGORITHM
from app.models.refresh_token import RefreshToken
from jose import jwt
from sqlalchemy import false

router = APIRouter(prefix="/auth", tags=["Auth"])

service = AuthService()


@router.post("/login")
def login(email: str, password: str, db: Session = Depends(get_db)):
    return service.login(db, email, password)


@router.post("/refresh")
def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
    except:
        raise HTTPException(401, "Invalid token")

    user_id = payload.get("sub")

    if not user_id:
        raise HTTPException(401, "Invalid token")

    user_id = str(user_id)

    db_token = db.query(RefreshToken).filter(
        RefreshToken.token == refresh_token,
        RefreshToken.revoked == false()
    ).first()

    if not db_token:
        raise HTTPException(401, "Invalid refresh token")

    new_access_token = create_access_token(user_id)

    return {"access_token": new_access_token}


@router.post("/logout")
def logout(refresh_token: str, db: Session = Depends(get_db)):
    db_token = db.query(RefreshToken).filter(
        RefreshToken.token == refresh_token
    ).first()

    if db_token:
        setattr(db_token, "revoked", True)  # safe assignment
        db.commit()

    return {"message": "Logged out"}