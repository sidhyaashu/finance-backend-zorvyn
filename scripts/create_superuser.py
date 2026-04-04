"""
Create an admin (superuser) account from the command line.

Usage:
    python -m scripts.create_superuser --email admin@example.com --password MyPass123!
"""
import sys
import os
import argparse

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal, engine, Base
from app.models.user import User
from app.core.security import hash_password

Base.metadata.create_all(bind=engine)


def create_superuser(email: str, password: str, name: str = "Super Admin"):
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            print(f"❌ User with email '{email}' already exists.")
            return

        user = User(
            email=email,
            hashed_password=hash_password(password),
            role="admin",
            name=name,
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"✅ Admin user created: {email} (id={user.id})")
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a superuser (admin) account")
    parser.add_argument("--email", required=True, help="Admin email address")
    parser.add_argument("--password", required=True, help="Admin password (min 6 chars)")
    parser.add_argument("--name", default="Super Admin", help="Display name")
    args = parser.parse_args()

    create_superuser(args.email, args.password, args.name)
