from sqlalchemy.orm import Session
from app.models.user import User
from typing import Optional


class UserRepository:

    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

    def get_by_id(self, db: Session, user_id) -> Optional[User]:
        return db.query(User).filter(User.id == user_id).first()

    def get_all(self, db: Session, skip: int = 0, limit: int = 20):
        q = db.query(User)
        total = q.count()
        items = q.order_by(User.created_at.desc()).offset(skip).limit(limit).all()
        return total, items

    def create(self, db: Session, user: User) -> User:
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def update(self, db: Session, user: User, payload: dict) -> User:
        for field, value in payload.items():
            if value is not None:
                setattr(user, field, value)
        db.commit()
        db.refresh(user)
        return user