"""
Seed the database with sample users and financial records.

Usage (inside Docker or with DATABASE_URL set):
    python -m scripts.seed_data
"""
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal, engine, Base
from app.models.user import User
from app.models.record import Record
from app.core.security import hash_password
from datetime import date, timedelta
import random
import uuid

Base.metadata.create_all(bind=engine)

CATEGORIES = ["Salary", "Rent", "Groceries", "Utilities", "Healthcare", "Entertainment", "Freelance", "Investment"]

def seed():
    db = SessionLocal()
    try:
        print("🌱 Seeding database...")

        # --- Users ---
        users_data = [
            {"email": "admin@finance.dev", "password": "Admin123!", "role": "admin", "name": "Admin User"},
            {"email": "analyst@finance.dev", "password": "Analyst123!", "role": "analyst", "name": "Analyst User"},
            {"email": "viewer@finance.dev", "password": "Viewer123!", "role": "viewer", "name": "Viewer User"},
        ]

        created_users = []
        for ud in users_data:
            existing = db.query(User).filter(User.email == ud["email"]).first()
            if existing:
                print(f"  ⚠️  User {ud['email']} already exists, skipping.")
                created_users.append(existing)
                continue
            user = User(
                email=ud["email"],
                hashed_password=hash_password(ud["password"]),
                role=ud["role"],
                name=ud["name"],
            )
            db.add(user)
            db.flush()
            created_users.append(user)
            print(f"  ✅ Created user: {ud['email']} (role={ud['role']})")

        db.commit()

        # --- Records ---
        today = date.today()
        for user in created_users:
            for i in range(15):
                rec_type = random.choice(["income", "expense"])
                amount = round(random.uniform(50, 5000), 2)
                record = Record(
                    user_id=user.id,
                    amount=amount,
                    type=rec_type,
                    category=random.choice(CATEGORIES),
                    date=today - timedelta(days=random.randint(0, 180)),
                    notes=f"Sample {rec_type} entry #{i+1}",
                )
                db.add(record)
            print(f"  📊 Added 15 records for {user.email}")

        db.commit()
        print("✅ Seeding complete!")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
