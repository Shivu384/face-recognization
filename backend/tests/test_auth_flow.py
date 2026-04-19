import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base
from app.models.user import User
from app.services.auth_service import hash_password

# In-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autoincrement=True, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health_check(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_register_success(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "password": "Password123!", "role": "student"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["role"] == "student"
    assert "id" in data


def test_register_duplicate_email(client, db_session):
    user = User(email="existing@example.com", hashed_password=hash_password("Pass123!"), role="student")
    db_session.add(user)
    db_session.commit()
    
    response = client.post(
        "/api/auth/register",
        json={"email": "existing@example.com", "password": "Pass123!", "role": "student"}
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"].lower()


def test_login_success(client, db_session):
    user = User(email="login@example.com", hashed_password=hash_password("Pass123!"), role="student")
    db_session.add(user)
    db_session.commit()
    
    response = client.post(
        "/api/auth/login",
        json={"email": "login@example.com", "password": "Pass123!"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["user"]["email"] == "login@example.com"


def test_login_invalid_credentials(client):
    response = client.post(
        "/api/auth/login",
        json={"email": "nonexistent@example.com", "password": "wrongpass"}
    )
    assert response.status_code == 401
    assert "invalid" in response.json()["detail"].lower()


def test_login_missing_fields(client):
    response = client.post(
        "/api/auth/login",
        json={"email": "test@example.com"}
    )
    assert response.status_code == 422


def test_me_endpoint_authenticated(client, db_session):
    from app.services.auth_service import create_access_token
    user = User(email="me@example.com", hashed_password=hash_password("Pass123!"), role="admin")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    token = create_access_token(user.id, user.role)
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "me@example.com"


def test_me_endpoint_unauthenticated(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401


def test_validation_error_format(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "invalidemail", "password": "short"}
    )
    assert response.status_code == 422
    data = response.json()
    assert "errors" in data or "detail" in data


def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "service" in data


def test_refresh_token_rotation(client, db_session):
    """Test that refresh token rotation invalidates old refresh token"""
    from app.services.auth_service import create_refresh_token, blacklist_refresh_token
    
    user = User(email="refresh@example.com", hashed_password=hash_password("Pass123!"), role="student")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    # Create initial refresh token
    refresh_token, jti = create_refresh_token(user.id, user.role)
    
    # Blacklist it (simulating refresh endpoint behavior)
    blacklist_refresh_token(jti)
    
    # Try to use it again - should fail
    from app.services.auth_service import is_refresh_blacklisted
    assert is_refresh_blacklisted(jti) is True


def test_admin_role_guard(client, db_session):
    """Test that admin-only endpoints reject non-admin users"""
    from app.services.auth_service import create_access_token
    
    # Create student user
    user = User(email="student@example.com", hashed_password=hash_password("Pass123!"), role="student")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    token = create_access_token(user.id, user.role)
    response = client.get(
        "/api/auth/admin-only",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 403


def test_expired_token_rejection(client, db_session):
    """Test that expired tokens are rejected"""
    from app.services.auth_service import create_access_token
    from datetime import datetime, timezone, timedelta
    import jwt
    from app.config import settings
    
    user = User(email="expired@example.com", hashed_password=hash_password("Pass123!"), role="student")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    # Create expired token
    now = datetime.now(timezone.utc)
    expire = now - timedelta(minutes=10)  # Already expired
    payload = {
        "sub": user.id,
        "role": user.role,
        "type": "access",
        "exp": expire,
        "iat": now - timedelta(minutes=20),
    }
    expired_token = jwt.encode(payload, settings.jwt_secret, algorithm="HS256")
    
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"}
    )
    assert response.status_code == 401
