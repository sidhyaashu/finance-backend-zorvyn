from sqlalchemy.orm import Session
from app.repositories.user_repo import UserRepository
from app.models.refresh_token import RefreshToken
from app.core.security import verify_password
from app.core.tokens import create_access_token, create_refresh_token
from app.core.exceptions import AppException

class AuthService:

    def __init__(self):
        self.repo = UserRepository()

    def login(self, db: Session, email: str, password: str):
        user = self.repo.get_by_email(db, email)

        if not user or not verify_password(password, str(user.hashed_password)):
            raise AppException(401, "Invalid credentials")

        if not user.is_active:
            raise AppException(403, "Account is deactivated")

        access_token = create_access_token(str(user.id))
        refresh_token = create_refresh_token(str(user.id))

        db_token = RefreshToken(
            user_id=user.id,
            token=refresh_token
        )
        db.add(db_token)
        db.commit()

        return {
            "access_token": access_token,
            "refresh_token": refresh_token
        }