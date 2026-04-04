import pytest
from app.models.user import User
from app.core.constants import ROLE_VIEWER

class TestAuth:

    def test_login_success(self, client, db):
        # Create a user
        from app.core.security import hash_password
        user = User(
            email="login@test.dev",
            hashed_password=hash_password("Pass123!"),
            role=ROLE_VIEWER,
            is_active=True
        )
        db.add(user)
        db.commit()

        response = client.post("/api/v1/auth/login", json={
            "email": "login@test.dev",
            "password": "Pass123!"
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    def test_login_inactive_user_rejected(self, client, db):
        # Create an inactive user
        from app.core.security import hash_password
        user = User(
            email="inactive@test.dev",
            hashed_password=hash_password("Pass123!"),
            role=ROLE_VIEWER,
            is_active=False
        )
        db.add(user)
        db.commit()

        response = client.post("/api/v1/auth/login", json={
            "email": "inactive@test.dev",
            "password": "Pass123!"
        })
        assert response.status_code == 403
        assert "deactivated" in response.json()["message"].lower()

    def test_refresh_token_json_body(self, client, db):
        # Login to get a refresh token
        from app.core.security import hash_password
        user = User(
            email="refresh@test.dev",
            hashed_password=hash_password("Pass123!"),
            role=ROLE_VIEWER,
            is_active=True
        )
        db.add(user)
        db.commit()

        login_res = client.post("/api/v1/auth/login", json={
            "email": "refresh@test.dev",
            "password": "Pass123!"
        })
        refresh_token = login_res.json()["refresh_token"]

        # Try refreshing via JSON body
        response = client.post("/api/v1/auth/refresh", json={
            "refresh_token": refresh_token
        })
        assert response.status_code == 200
        assert "access_token" in response.json()

    def test_logout_json_body(self, client, db):
        # Login to get a refresh token
        from app.core.security import hash_password
        user = User(
            email="logout@test.dev",
            hashed_password=hash_password("Pass123!"),
            role=ROLE_VIEWER,
            is_active=True
        )
        db.add(user)
        db.commit()

        login_res = client.post("/api/v1/auth/login", json={
            "email": "logout@test.dev",
            "password": "Pass123!"
        })
        refresh_token = login_res.json()["refresh_token"]

        # Try logout via JSON body
        response = client.post("/api/v1/auth/logout", json={
            "refresh_token": refresh_token
        })
        assert response.status_code == 200
        assert "successfully" in response.json()["message"].lower()

        # Try refreshing again with same token (should be revoked)
        refresh_res = client.post("/api/v1/auth/refresh", json={
            "refresh_token": refresh_token
        })
        assert refresh_res.status_code == 401
