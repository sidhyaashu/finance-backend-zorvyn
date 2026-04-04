from fastapi import Depends, HTTPException
from app.api.deps import get_current_user
from app.models.user import User
from app.core.constants import ROLE_VIEWER, ROLE_ANALYST, ROLE_ADMIN

# Role hierarchy: higher number = more privilege
ROLE_HIERARCHY = {
    ROLE_VIEWER: 0,
    ROLE_ANALYST: 1,
    ROLE_ADMIN: 2,
}


def require_role(required_role: str):
    """Exact role match check (backward-compat)."""
    def role_checker(current_user: User = Depends(get_current_user)):
        if not current_user.is_active:
            raise HTTPException(status_code=403, detail="Account is inactive")
        if str(current_user.role) != required_role:
            raise HTTPException(status_code=403, detail="Forbidden")
        return current_user
    return role_checker


def require_min_role(min_role: str):
    """Passes if the user's role is >= min_role in the hierarchy."""
    def role_checker(current_user: User = Depends(get_current_user)):
        if not current_user.is_active:
            raise HTTPException(status_code=403, detail="Account is inactive")
        user_level = ROLE_HIERARCHY.get(str(current_user.role), -1)
        required_level = ROLE_HIERARCHY.get(min_role, 99)
        if user_level < required_level:
            raise HTTPException(
                status_code=403,
                detail=f"Requires at least '{min_role}' role"
            )
        return current_user
    return role_checker