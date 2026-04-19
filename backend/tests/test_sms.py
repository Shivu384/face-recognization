import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.models.base import Base
from app.dependencies.auth import get_db


SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


def _register_and_login(client, email="admin@test.com", role="admin"):
    client.post(
        "/api/auth/register",
        json={"email": email, "password": "password123", "role": role},
    )
    res = client.post(
        "/api/auth/login",
        json={"email": email, "password": "password123"},
    )
    return res.json()["access_token"]


@pytest.fixture(scope="function")
def client():
    Base.metadata.create_all(bind=engine)
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# SMS Template tests
# ---------------------------------------------------------------------------

def test_create_template(client):
    """Admin can create an SMS template."""
    token = _register_and_login(client)
    res = client.post(
        "/api/sms/templates",
        json={"name": "welcome", "body": "Welcome to the system!", "category": "general"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["name"] == "welcome"
    assert data["body"] == "Welcome to the system!"
    assert "id" in data


def test_list_templates(client):
    """Admin can list templates."""
    token = _register_and_login(client)
    client.post(
        "/api/sms/templates",
        json={"name": "t1", "body": "body1", "category": "general"},
        headers={"Authorization": f"Bearer {token}"},
    )
    client.post(
        "/api/sms/templates",
        json={"name": "t2", "body": "body2", "category": "attendance"},
        headers={"Authorization": f"Bearer {token}"},
    )
    res = client.get("/api/sms/templates", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert len(res.json()) == 2


def test_delete_template(client):
    """Admin can delete a template."""
    token = _register_and_login(client)
    create_res = client.post(
        "/api/sms/templates",
        json={"name": "to_delete", "body": "bye", "category": "general"},
        headers={"Authorization": f"Bearer {token}"},
    )
    tid = create_res.json()["id"]
    del_res = client.delete(
        f"/api/sms/templates/{tid}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert del_res.status_code == 200
    assert del_res.json()["status"] == "deleted"


def test_template_requires_auth(client):
    """Unauthenticated users cannot manage templates."""
    res = client.get("/api/sms/templates")
    assert res.status_code == 401


def test_student_cannot_create_template(client):
    """Students cannot create templates."""
    token = _register_and_login(client, email="student@test.com", role="student")
    res = client.post(
        "/api/sms/templates",
        json={"name": "nope", "body": "nope", "category": "general"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 403


# ---------------------------------------------------------------------------
# SMS Send tests
# ---------------------------------------------------------------------------

def test_send_sms(client):
    """Admin can send an SMS."""
    token = _register_and_login(client)
    res = client.post(
        "/api/sms/send",
        json={
            "user_id": 1,
            "phone_number": "+1234567890",
            "message": "Test message",
            "category": "general",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["phone_number"] == "+1234567890"
    assert data["message"] == "Test message"
    assert data["status"] in ("delivered", "pending", "failed")


def test_send_sms_requires_admin_or_teacher(client):
    """Students cannot send SMS."""
    token = _register_and_login(client, email="student@test.com", role="student")
    res = client.post(
        "/api/sms/send",
        json={"user_id": 1, "phone_number": "+1234567890", "message": "hi"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 403


# ---------------------------------------------------------------------------
# SMS Notification history tests
# ---------------------------------------------------------------------------

def test_list_notifications(client):
    """Admin can list notification history."""
    token = _register_and_login(client)
    # Send one first
    client.post(
        "/api/sms/send",
        json={"user_id": 1, "phone_number": "+1234567890", "message": "hello"},
        headers={"Authorization": f"Bearer {token}"},
    )
    res = client.get("/api/sms/notifications", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert len(res.json()) >= 1


def test_sms_stats(client):
    """Admin can view SMS stats."""
    token = _register_and_login(client)
    res = client.get("/api/sms/stats", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    data = res.json()
    assert "total_sent" in data
    assert "total_delivered" in data


# ---------------------------------------------------------------------------
# SMS Preferences tests
# ---------------------------------------------------------------------------

def test_get_preferences_empty(client):
    """Preferences return null when not set."""
    token = _register_and_login(client)
    res = client.get("/api/sms/preferences", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200


def test_update_preferences(client):
    """User can update their SMS preferences."""
    token = _register_and_login(client)
    res = client.put(
        "/api/sms/preferences",
        json={
            "phone_number": "+9876543210",
            "attendance_alerts": True,
            "session_reminders": False,
            "absentee_alerts": True,
            "enabled": True,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["phone_number"] == "+9876543210"
    assert data["attendance_alerts"] is True
    assert data["session_reminders"] is False
    assert data["absentee_alerts"] is True


def test_student_can_manage_own_preferences(client):
    """Students can manage their own preferences."""
    token = _register_and_login(client, email="student@test.com", role="student")
    res = client.put(
        "/api/sms/preferences",
        json={"phone_number": "+1111111111", "enabled": True},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert res.json()["phone_number"] == "+1111111111"
