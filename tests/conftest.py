import os

os.environ.setdefault(
    "DATABASE_URL", "postgresql+psycopg2://wareapi:wareapi@localhost:5432/wareapi_test"
)
os.environ.setdefault("STORAGE_BACKEND", "local")
os.environ.setdefault("LOCAL_MEDIA_ROOT", "./test_media")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.database import Base, get_db
from app.main import app
from app.models import User, UserRole
from app.security import hash_password

settings = get_settings()
engine = create_engine(settings.database_url, future=True)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


@pytest.fixture(autouse=True)
def _reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(db_session):
    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def admin_user(db_session):
    user = User(email="admin@example.com", password_hash=hash_password("adminpass123"), role=UserRole.admin)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def staff_user(db_session):
    user = User(
        email="staff@example.com", password_hash=hash_password("staffpass123"), role=UserRole.warehouse_staff
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def admin_token(client, admin_user):
    resp = client.post("/auth/login", json={"email": "admin@example.com", "password": "adminpass123"})
    assert resp.status_code == 200
    return resp.json()["access_token"]


@pytest.fixture
def staff_token(client, staff_user):
    resp = client.post("/auth/login", json={"email": "staff@example.com", "password": "staffpass123"})
    assert resp.status_code == 200
    return resp.json()["access_token"]


@pytest.fixture
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
def staff_headers(staff_token):
    return {"Authorization": f"Bearer {staff_token}"}
