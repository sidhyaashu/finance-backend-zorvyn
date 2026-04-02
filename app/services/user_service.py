from sqlalchemy.orm import Session
from app.repositories.user_repo import UserRepository
from app.models.user import User
from app.core.exceptions import AppException
from app.core.security import hash_password

class UserService:

    def __init__(self):
        self.repo = UserRepository()

    def create_user(self, db: Session, email: str, password: str):
        existing = self.repo.get_by_email(db, email)
        if existing:
            raise AppException(400, "Email already exists")

        hashed_password = hash_password(password)

        user = User(email=email, hashed_password=hashed_password)
        return self.repo.create(db, user)