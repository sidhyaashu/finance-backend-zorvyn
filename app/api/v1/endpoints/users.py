from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.schemas.user import UserCreate, UserResponse, UserUpdateRole, UserUpdateStatus
from app.services.user_service import UserService
from app.models.user import User
from app.core.permissions import require_role

service = UserService()

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=UserResponse, summary="Register a new user")
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    """Public endpoint. Default role is 'viewer'."""
    return service.create_user(db, payload.email, payload.password, payload.name)


@router.get("/me", response_model=UserResponse, summary="Get current user profile")
def get_me(current_user: User = Depends(get_current_user)):
    """Any authenticated user can fetch their own profile."""
    return current_user


@router.get("/", summary="[Admin] List all users")
def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    result = service.list_users(db, page=page, page_size=page_size)
    result["items"] = [UserResponse.model_validate(u).model_dump() for u in result["items"]]
    return result


@router.patch("/{user_id}/role", response_model=UserResponse, summary="[Admin] Update user role")
def update_role(
    user_id: str,
    payload: UserUpdateRole,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    if user_id == str(current_user.id):
        raise HTTPException(status_code=400, detail="Cannot change your own role")
    return service.update_role(db, user_id, payload.role.value)


@router.patch("/{user_id}/status", response_model=UserResponse, summary="[Admin] Toggle user active status")
def update_status(
    user_id: str,
    payload: UserUpdateStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    if user_id == str(current_user.id):
        raise HTTPException(status_code=400, detail="Cannot suspend/activate your own account")
    return service.update_status(db, user_id, payload.is_active)