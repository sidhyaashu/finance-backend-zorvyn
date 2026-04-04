"""
Shared pytest fixtures for all tests.

Uses in-memory SQLite instead of PostgreSQL so no Docker is needed.
UUID primary keys are stored as strings in SQLite.
"""
import pytest
from unittest.mock import patch
import fakeredis
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.db.init_db import init_db
from app.core.constants import ROLE_ADMIN, ROLE_ANALYST, ROLE_VIEWER

# ---------------------------------------------------------------------------
# In-memory SQLite test engine
# ---------------------------------------------------------------------------
SQLALCHEMY_TEST_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Mock Redis and Engine BEFORE importing app
with patch("redis.Redis", return_value=fakeredis.FakeRedis(decode_responses=True)):
    from app.db.session import engine as pg_engine
    with patch("app.db.session.engine", engine):
        from app.db.session import Base
        from app.api.deps import get_db
        from app.main import app
        from app.models.user import User
        from app.models.record import Record
        from app.models.refresh_token import RefreshToken

from app.core.security import hash_password
from app.core.tokens import create_access_token


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    """Create all tables once per test session."""
    init_db(engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db():
    """Per-test DB session that rolls back after each test."""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture()
def client(db):
    """FastAPI TestClient with DB dependency overridden."""
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# User & token helpers
# ---------------------------------------------------------------------------
def _make_user(db, email: str, role: str, name: str = None) -> User:
    user = User(
        email=email,
        hashed_password=hash_password("TestPass123!"),
        role=role,
        name=name or role.capitalize(),
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _auth_header(user: User) -> dict:
    token = create_access_token(str(user.id))
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def admin_user(db):
    return _make_user(db, "admin@test.dev", ROLE_ADMIN)


@pytest.fixture()
def analyst_user(db):
    return _make_user(db, "analyst@test.dev", ROLE_ANALYST)


@pytest.fixture()
def viewer_user(db):
    return _make_user(db, "viewer@test.dev", ROLE_VIEWER)


@pytest.fixture()
def admin_headers(admin_user):
    return _auth_header(admin_user)


@pytest.fixture()
def analyst_headers(analyst_user):
    return _auth_header(analyst_user)


@pytest.fixture()
def viewer_headers(viewer_user):
    return _auth_header(viewer_user)
