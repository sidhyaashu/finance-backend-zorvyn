"""
Integration tests for /api/v1/records endpoints.
"""
import pytest
from datetime import date


BASE = "/api/v1/records"


def _create_payload(**overrides):
    defaults = {
        "amount": 1500.00,
        "type": "income",
        "category": "Salary",
        "date": str(date.today()),
        "notes": "Monthly salary",
    }
    return {**defaults, **overrides}


# ---------------------------------------------------------------------------
# CREATE
# ---------------------------------------------------------------------------
class TestCreateRecord:
    def test_analyst_can_create(self, client, analyst_headers):
        resp = client.post(BASE + "/", json=_create_payload(), headers=analyst_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["type"] == "income"
        assert data["amount"] == 1500.0
        assert data["category"] == "Salary"

    def test_admin_can_create(self, client, admin_headers):
        resp = client.post(BASE + "/", json=_create_payload(type="expense", amount=200), headers=admin_headers)
        assert resp.status_code == 200

    def test_viewer_cannot_create(self, client, viewer_headers):
        resp = client.post(BASE + "/", json=_create_payload(), headers=viewer_headers)
        assert resp.status_code == 403

    def test_unauthenticated_cannot_create(self, client):
        resp = client.post(BASE + "/", json=_create_payload())
        assert resp.status_code == 401  # missing Authorization header (OAuth2 returns 401)

    def test_invalid_type_rejected(self, client, analyst_headers):
        payload = _create_payload(type="invalid")
        resp = client.post(BASE + "/", json=payload, headers=analyst_headers)
        assert resp.status_code == 422

    def test_negative_amount_rejected(self, client, analyst_headers):
        payload = _create_payload(amount=-100)
        resp = client.post(BASE + "/", json=payload, headers=analyst_headers)
        assert resp.status_code == 422


# ---------------------------------------------------------------------------
# READ / FILTER
# ---------------------------------------------------------------------------
class TestGetRecords:
    def test_get_own_records(self, client, analyst_headers, analyst_user, db):
        # Create a record first
        client.post(BASE + "/", json=_create_payload(), headers=analyst_headers)
        resp = client.get(BASE + "/", headers=analyst_headers)
        assert resp.status_code == 200
        body = resp.json()
        assert "items" in body
        assert body["total"] >= 1

    def test_viewer_can_get_records(self, client, viewer_headers):
        resp = client.get(BASE + "/", headers=viewer_headers)
        assert resp.status_code == 200

    def test_filter_by_type(self, client, analyst_headers):
        client.post(BASE + "/", json=_create_payload(type="income"), headers=analyst_headers)
        client.post(BASE + "/", json=_create_payload(type="expense", amount=100), headers=analyst_headers)
        resp = client.get(BASE + "/?type=income", headers=analyst_headers)
        assert resp.status_code == 200
        for item in resp.json()["items"]:
            assert item["type"] == "income"

    def test_viewer_cannot_get_all(self, client, viewer_headers):
        resp = client.get(BASE + "/all", headers=viewer_headers)
        assert resp.status_code == 403

    def test_admin_can_get_all(self, client, admin_headers):
        resp = client.get(BASE + "/all", headers=admin_headers)
        assert resp.status_code == 200


# ---------------------------------------------------------------------------
# UPDATE
# ---------------------------------------------------------------------------
class TestUpdateRecord:
    def test_analyst_can_update_own(self, client, analyst_headers):
        create_resp = client.post(BASE + "/", json=_create_payload(), headers=analyst_headers)
        record_id = create_resp.json()["id"]
        update_resp = client.put(f"{BASE}/{record_id}", json={"amount": 2000.0}, headers=analyst_headers)
        assert update_resp.status_code == 200
        assert update_resp.json()["amount"] == 2000.0

    def test_analyst_cannot_update_others(self, client, analyst_headers, admin_headers):
        create_resp = client.post(BASE + "/", json=_create_payload(), headers=admin_headers)
        record_id = create_resp.json()["id"]
        update_resp = client.put(f"{BASE}/{record_id}", json={"amount": 9999}, headers=analyst_headers)
        assert update_resp.status_code == 403

    def test_admin_can_update_any(self, client, analyst_headers, admin_headers):
        create_resp = client.post(BASE + "/", json=_create_payload(), headers=analyst_headers)
        record_id = create_resp.json()["id"]
        update_resp = client.put(f"{BASE}/{record_id}", json={"notes": "Updated by admin"}, headers=admin_headers)
        assert update_resp.status_code == 200


# ---------------------------------------------------------------------------
# DELETE
# ---------------------------------------------------------------------------
class TestDeleteRecord:
    def test_analyst_can_delete_own(self, client, analyst_headers):
        create_resp = client.post(BASE + "/", json=_create_payload(), headers=analyst_headers)
        record_id = create_resp.json()["id"]
        del_resp = client.delete(f"{BASE}/{record_id}", headers=analyst_headers)
        assert del_resp.status_code == 200
        # Should not appear in list anymore
        list_resp = client.get(BASE + "/", headers=analyst_headers)
        ids = [r["id"] for r in list_resp.json()["items"]]
        assert record_id not in ids

    def test_viewer_cannot_delete(self, client, analyst_headers, viewer_headers):
        create_resp = client.post(BASE + "/", json=_create_payload(), headers=analyst_headers)
        record_id = create_resp.json()["id"]
        del_resp = client.delete(f"{BASE}/{record_id}", headers=viewer_headers)
        assert del_resp.status_code == 403
