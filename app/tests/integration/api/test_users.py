"""
Integration tests for /api/v1/users endpoints.
"""
import pytest


BASE = "/api/v1/users"


class TestRegister:
    def test_register_success(self, client):
        resp = client.post(BASE + "/", json={"email": "new@test.dev", "password": "Pass123!", "name": "New User"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["email"] == "new@test.dev"
        assert data["role"] == "viewer"
        assert "id" in data

    def test_duplicate_email_rejected(self, client):
        payload = {"email": "dup@test.dev", "password": "Pass123!"}
        client.post(BASE + "/", json=payload)
        resp = client.post(BASE + "/", json=payload)
        assert resp.status_code == 400

    def test_short_password_rejected(self, client):
        resp = client.post(BASE + "/", json={"email": "short@test.dev", "password": "123"})
        assert resp.status_code == 422

    def test_invalid_email_rejected(self, client):
        resp = client.post(BASE + "/", json={"email": "not-an-email", "password": "Pass123!"})
        assert resp.status_code == 422


class TestGetMe:
    def test_get_my_profile(self, client, viewer_headers, viewer_user):
        resp = client.get(BASE + "/me", headers=viewer_headers)
        assert resp.status_code == 200
        assert resp.json()["email"] == viewer_user.email

    def test_unauthenticated_forbidden(self, client):
        resp = client.get(BASE + "/me")
        assert resp.status_code == 401  # missing Authorization header (OAuth2 returns 401)


class TestAdminUserManagement:
    def test_admin_can_list_users(self, client, admin_headers):
        resp = client.get(BASE + "/", headers=admin_headers)
        assert resp.status_code == 200
        body = resp.json()
        assert "items" in body

    def test_viewer_cannot_list_users(self, client, viewer_headers):
        resp = client.get(BASE + "/", headers=viewer_headers)
        assert resp.status_code == 403

    def test_admin_can_update_role(self, client, admin_headers, viewer_user):
        resp = client.patch(f"{BASE}/{viewer_user.id}/role", json={"role": "analyst"}, headers=admin_headers)
        assert resp.status_code == 200
        assert resp.json()["role"] == "analyst"

    def test_invalid_role_rejected(self, client, admin_headers, viewer_user):
        resp = client.patch(f"{BASE}/{viewer_user.id}/role", json={"role": "superuser"}, headers=admin_headers)
        assert resp.status_code == 422

    def test_admin_can_deactivate_user(self, client, admin_headers, viewer_user):
        resp = client.patch(f"{BASE}/{viewer_user.id}/status", json={"is_active": False}, headers=admin_headers)
        assert resp.status_code == 200
        assert resp.json()["is_active"] is False

    def test_analyst_cannot_update_role(self, client, analyst_headers, viewer_user):
        resp = client.patch(f"{BASE}/{viewer_user.id}/role", json={"role": "analyst"}, headers=analyst_headers)
        assert resp.status_code == 403
