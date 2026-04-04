"""
Unit tests for RecordService business logic.
"""
import pytest
from datetime import date
from app.services.record_service import RecordService
from app.schemas.record import RecordCreate, RecordUpdate, RecordType


service = RecordService()


def _record_payload(**kwargs):
    defaults = dict(
        amount=1000.0,
        type=RecordType.income,
        category="Salary",
        date=date.today(),
        notes="Test record",
    )
    return RecordCreate(**{**defaults, **kwargs})


class TestCreateRecord:
    def test_creates_with_all_fields(self, db, analyst_user):
        payload = _record_payload(type=RecordType.expense, amount=500.0, notes="Coffee")
        record = service.create_record(db, analyst_user, payload)
        assert record.type == "expense"
        assert float(record.amount) == 500.0
        assert record.notes == "Coffee"
        assert str(record.user_id) == str(analyst_user.id)

    def test_income_record_type(self, db, analyst_user):
        payload = _record_payload(type=RecordType.income)
        record = service.create_record(db, analyst_user, payload)
        assert record.type == "income"


class TestGetRecords:
    def test_returns_own_records_only(self, db, analyst_user, admin_user):
        service.create_record(db, analyst_user, _record_payload(amount=100))
        service.create_record(db, admin_user, _record_payload(amount=200))
        result = service.get_records(db, analyst_user)
        for item in result["items"]:
            assert item["user_id"] == str(analyst_user.id)

    def test_filter_by_type(self, db, analyst_user):
        service.create_record(db, analyst_user, _record_payload(type=RecordType.income, amount=500))
        service.create_record(db, analyst_user, _record_payload(type=RecordType.expense, amount=100))
        result = service.get_records(db, analyst_user, record_type="income")
        for item in result["items"]:
            assert item["type"] == "income"

    def test_pagination(self, db, analyst_user):
        for i in range(5):
            service.create_record(db, analyst_user, _record_payload(amount=float(i * 100 + 10)))
        result = service.get_records(db, analyst_user, page=1, page_size=3)
        assert len(result["items"]) == 3
        assert result["total"] == 5


class TestUpdateRecord:
    def test_update_own_record(self, db, analyst_user):
        rec = service.create_record(db, analyst_user, _record_payload())
        update = RecordUpdate(amount=9999.0)
        updated = service.update_record(db, analyst_user, str(rec.id), update)
        assert float(updated.amount) == 9999.0

    def test_cannot_update_others_record(self, db, analyst_user, admin_user):
        from app.core.exceptions import AppException
        rec = service.create_record(db, admin_user, _record_payload())
        with pytest.raises(AppException) as exc:
            service.update_record(db, analyst_user, str(rec.id), RecordUpdate(amount=1))
        assert exc.value.status_code == 403

    def test_admin_can_update_any(self, db, analyst_user, admin_user):
        rec = service.create_record(db, analyst_user, _record_payload())
        updated = service.update_record(db, admin_user, str(rec.id), RecordUpdate(notes="Admin note"))
        assert updated.notes == "Admin note"


class TestDeleteRecord:
    def test_soft_delete(self, db, analyst_user):
        rec = service.create_record(db, analyst_user, _record_payload())
        service.delete_record(db, analyst_user, str(rec.id))
        result = service.get_records(db, analyst_user)
        ids = [r["id"] for r in result["items"]]
        assert str(rec.id) not in ids

    def test_delete_nonexistent_raises_404(self, db, analyst_user):
        from app.core.exceptions import AppException
        import uuid
        with pytest.raises(AppException) as exc:
            service.delete_record(db, analyst_user, str(uuid.uuid4()))
        assert exc.value.status_code == 404
