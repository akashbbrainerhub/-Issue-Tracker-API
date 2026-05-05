import os
import sys
from pathlib import Path

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_issue_tracker.db")
os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ.setdefault("ALGORITHM", "HS256")
os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "30")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def admin_payload():
    return {
        "username": "adminuser",
        "email": "admin@example.com",
        "password": "admin123",
    }


@pytest.fixture
def user_payload():
    return {
        "username": "testuser",
        "email": "test@example.com",
        "password": "user12345",
    }


@pytest.fixture
def issue_payload():
    return {
        "title": "Login page error",
        "description": "Login button returns 500",
        "priority": "high",
        "status": "open",
    }


@pytest.fixture
def admin(client, admin_payload):
    response = client.post("/users/register", json=admin_payload)
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def normal_user(client, admin, user_payload):
    response = client.post("/users/register", json=user_payload)
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def admin_headers(admin):
    return {"Authorization": f"Bearer {admin['access_token']}"}


@pytest.fixture
def created_issue(client, admin_headers, normal_user, issue_payload):
    response = client.post(
        "/issues/",
        json=issue_payload | {"assignee_id": normal_user["user_id"]},
        headers=admin_headers,
    )
    assert response.status_code == 201
    return response.json()


def test_register_user(client, admin_payload):
    response = client.post("/users/register", json=admin_payload)

    assert response.status_code == 201
    data = response.json()
    assert data["username"] == admin_payload["username"]
    assert data["token_type"] == "bearer"
    assert data["access_token"]


def test_login_user(client, admin, admin_payload):
    response = client.post(
        "/users/login",
        json={
            "username": admin_payload["username"],
            "password": admin_payload["password"],
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["username"] == admin_payload["username"]
    assert data["token_type"] == "bearer"
    assert data["access_token"]


def test_add_issue(client, admin, admin_headers, normal_user, issue_payload):
    response = client.post(
        "/issues/",
        json=issue_payload | {"assignee_id": normal_user["user_id"]},
        headers=admin_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["id"]
    assert data["title"] == issue_payload["title"]
    assert data["description"] == issue_payload["description"]
    assert data["priority"] == issue_payload["priority"]
    assert data["status"] == issue_payload["status"]
    assert data["created_by"] == admin["user_id"]
    assert data["assigned_to"] == normal_user["user_id"]
    assert data["created_at"]


def test_get_all_issues(client, admin_headers, created_issue):
    response = client.get("/issues/", headers=admin_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["issues"][0]["id"] == created_issue["id"]
    assert data["issues"][0]["title"] == created_issue["title"]
