from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from jose import jwt, JWTError

from app.api.deps import get_db
from app.services.auth_service import AuthService
from app.core.tokens import create_access_token, SECRET_KEY, ALGORITHM
from app.models.refresh_token import RefreshToken
from app.schemas.auth import LoginRequest, TokenResponse, AccessTokenResponse, RefreshRequest, LogoutRequest
from sqlalchemy import false

router = APIRouter(prefix="/auth", tags=["Auth"])

service = AuthService()


@router.post("/login", response_model=TokenResponse, summary="Login and receive JWT tokens")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """
    Authenticate with email + password.
    Returns a short-lived access token (15 min) and a long-lived
    refresh token (7 days, stored server-side for revocation).
    """
    return service.login(db, payload.email, payload.password)


@router.post("/refresh", response_model=AccessTokenResponse, summary="Exchange refresh token for new access token")
def refresh_token(payload: RefreshRequest, db: Session = Depends(get_db)):
    """
    Pass the refresh token in the **JSON body** (not as a query param) so it
    is never exposed in server logs or browser history.
    """
    token = payload.refresh_token
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")

    user_id = decoded.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    db_token = db.query(RefreshToken).filter(
        RefreshToken.token == token,
        RefreshToken.revoked == false(),
    ).first()

    if not db_token:
        raise HTTPException(status_code=401, detail="Refresh token not found or already revoked")

    new_access_token = create_access_token(str(user_id))
    return {"access_token": new_access_token}


@router.post("/logout", summary="Revoke refresh token (logout)")
def logout(payload: LogoutRequest, db: Session = Depends(get_db)):
    """Marks the refresh token as revoked so it can no longer be used."""
    db_token = db.query(RefreshToken).filter(
        RefreshToken.token == payload.refresh_token
    ).first()

    if db_token:
        setattr(db_token, "revoked", True)
        db.commit()

    return {"message": "Logged out successfully"}