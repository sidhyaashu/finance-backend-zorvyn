from fastapi import Depends, HTTPException
from app.api.deps import get_current_user
from app.models.user import User


def require_role(required_role: str):
    def role_checker(current_user: User = Depends(get_current_user)):

        user_role = str(current_user.role)

        if user_role != required_role:
            raise HTTPException(status_code=403, detail="Forbidden")

        return current_user

    return role_checker