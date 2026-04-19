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
# Chat message tests
# ---------------------------------------------------------------------------

def test_send_greeting(client):
    """Chatbot responds to a greeting."""
    token = _register_and_login(client)
    res = client.post(
        "/api/chatbot/message",
        json={"message": "Hello"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert "session_id" in data
    assert data["user_message"]["role"] == "user"
    assert data["bot_response"]["role"] == "assistant"
    assert "hello" in data["bot_response"]["content"].lower()


def test_send_help_command(client):
    """Chatbot responds to help requests."""
    token = _register_and_login(client)
    res = client.post(
        "/api/chatbot/message",
        json={"message": "help"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert "help" in data["bot_response"]["content"].lower() or "attendance" in data["bot_response"]["content"].lower()


def test_attendance_status_query(client):
    """Chatbot responds to attendance status query."""
    token = _register_and_login(client)
    res = client.post(
        "/api/chatbot/message",
        json={"message": "What is my attendance?"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert "attendance" in data["bot_response"]["content"].lower()


def test_profile_query(client):
    """Chatbot returns user profile info."""
    token = _register_and_login(client)
    res = client.post(
        "/api/chatbot/message",
        json={"message": "Show my profile"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert "admin@test.com" in data["bot_response"]["content"]


def test_goodbye_message(client):
    """Chatbot responds to goodbye."""
    token = _register_and_login(client)
    res = client.post(
        "/api/chatbot/message",
        json={"message": "Goodbye"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert "bye" in res.json()["bot_response"]["content"].lower() or "goodbye" in res.json()["bot_response"]["content"].lower()


def test_session_continuity(client):
    """Messages in the same session are preserved."""
    token = _register_and_login(client)
    # First message creates a session
    r1 = client.post(
        "/api/chatbot/message",
        json={"message": "Hello"},
        headers={"Authorization": f"Bearer {token}"},
    )
    session_id = r1.json()["session_id"]

    # Second message in same session
    r2 = client.post(
        "/api/chatbot/message",
        json={"message": "My attendance", "session_id": session_id},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r2.status_code == 200
    assert r2.json()["session_id"] == session_id


# ---------------------------------------------------------------------------
# Chat session tests
# ---------------------------------------------------------------------------

def test_list_sessions(client):
    """User can list their chat sessions."""
    token = _register_and_login(client)
    client.post(
        "/api/chatbot/message",
        json={"message": "Hello"},
        headers={"Authorization": f"Bearer {token}"},
    )
    res = client.get("/api/chatbot/sessions", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert len(res.json()) >= 1


def test_get_session_with_messages(client):
    """User can retrieve a session with its messages."""
    token = _register_and_login(client)
    msg_res = client.post(
        "/api/chatbot/message",
        json={"message": "Hello"},
        headers={"Authorization": f"Bearer {token}"},
    )
    session_id = msg_res.json()["session_id"]

    res = client.get(
        f"/api/chatbot/sessions/{session_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["id"] == session_id
    assert len(data["messages"]) == 2  # user + bot


def test_delete_session(client):
    """User can delete their chat session."""
    token = _register_and_login(client)
    msg_res = client.post(
        "/api/chatbot/message",
        json={"message": "Hello"},
        headers={"Authorization": f"Bearer {token}"},
    )
    session_id = msg_res.json()["session_id"]

    del_res = client.delete(
        f"/api/chatbot/sessions/{session_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert del_res.status_code == 200
    assert del_res.json()["status"] == "deleted"


def test_get_nonexistent_session(client):
    """Getting a nonexistent session returns 404."""
    token = _register_and_login(client)
    res = client.get(
        "/api/chatbot/sessions/99999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 404


def test_chatbot_requires_auth(client):
    """Unauthenticated users cannot use the chatbot."""
    res = client.post("/api/chatbot/message", json={"message": "Hello"})
    assert res.status_code == 401


# ---------------------------------------------------------------------------
# FAQ tests
# ---------------------------------------------------------------------------

def test_create_faq(client):
    """Admin can create a FAQ entry."""
    token = _register_and_login(client)
    res = client.post(
        "/api/chatbot/faqs",
        json={
            "question": "How do I register my face?",
            "answer": "Go to the Register Face page and follow the instructions.",
            "category": "registration",
            "keywords": "register,face,how",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["question"] == "How do I register my face?"
    assert "id" in data


def test_list_faqs(client):
    """Any authenticated user can list FAQs."""
    admin_token = _register_and_login(client)
    client.post(
        "/api/chatbot/faqs",
        json={"question": "Q1", "answer": "A1", "category": "general"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    student_token = _register_and_login(client, email="student@test.com", role="student")
    res = client.get("/api/chatbot/faqs", headers={"Authorization": f"Bearer {student_token}"})
    assert res.status_code == 200
    assert len(res.json()) >= 1


def test_delete_faq(client):
    """Admin can delete a FAQ."""
    token = _register_and_login(client)
    create_res = client.post(
        "/api/chatbot/faqs",
        json={"question": "Q", "answer": "A"},
        headers={"Authorization": f"Bearer {token}"},
    )
    faq_id = create_res.json()["id"]
    del_res = client.delete(
        f"/api/chatbot/faqs/{faq_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert del_res.status_code == 200
    assert del_res.json()["status"] == "deleted"


def test_student_cannot_create_faq(client):
    """Students cannot create FAQs."""
    token = _register_and_login(client, email="student@test.com", role="student")
    res = client.post(
        "/api/chatbot/faqs",
        json={"question": "Q", "answer": "A"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 403


def test_faq_matching_in_chatbot(client):
    """Chatbot matches FAQ entries based on keywords."""
    token = _register_and_login(client)
    # Create FAQ
    client.post(
        "/api/chatbot/faqs",
        json={
            "question": "How do I register my face?",
            "answer": "Navigate to the Register Face page in the sidebar.",
            "keywords": "register,face,how",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    # Ask a matching question
    res = client.post(
        "/api/chatbot/message",
        json={"message": "How do I register my face?"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert "register" in res.json()["bot_response"]["content"].lower()
