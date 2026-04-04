from sqlalchemy.orm import Session
from app.repositories.user_repo import UserRepository
from app.models.user import User
from app.core.exceptions import AppException
from app.core.security import hash_password
from app.core.constants import VALID_ROLES
from app.utils.response import paginated_response
from typing import Optional


class UserService:

    def __init__(self):
        self.repo = UserRepository()

    def create_user(self, db: Session, email: str, password: str, name: Optional[str] = None) -> User:
        existing = self.repo.get_by_email(db, email)
        if existing:
            raise AppException(400, "Email already registered")
        hashed = hash_password(password)
        user = User(email=email, hashed_password=hashed, name=name)
        return self.repo.create(db, user)

    def get_user(self, db: Session, user_id: str) -> User:
        user = self.repo.get_by_id(db, user_id)
        if not user:
            raise AppException(404, "User not found")
        return user

    def list_users(self, db: Session, page: int = 1, page_size: int = 20) -> dict:
        skip = (page - 1) * page_size
        total, users = self.repo.get_all(db, skip=skip, limit=page_size)
        return paginated_response(users, total, page, page_size)

    def update_role(self, db: Session, user_id: str, new_role: str) -> User:
        if new_role not in VALID_ROLES:
            raise AppException(400, f"Invalid role. Must be one of: {', '.join(VALID_ROLES)}")
        user = self.repo.get_by_id(db, user_id)
        if not user:
            raise AppException(404, "User not found")
        return self.repo.update(db, user, {"role": new_role})

    def update_status(self, db: Session, user_id: str, is_active: bool) -> User:
        user = self.repo.get_by_id(db, user_id)
        if not user:
            raise AppException(404, "User not found")
        return self.repo.update(db, user, {"is_active": is_active})