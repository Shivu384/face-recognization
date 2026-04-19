import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.models.base import Base
from app.dependencies.auth import get_db


# Create in-memory SQLite database for testing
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


@pytest.fixture(scope="function")
def client():
    Base.metadata.create_all(bind=engine)
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()


def test_health_check(client):
    """Test health endpoint returns 200"""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_register_user(client):
    """Test user registration"""
    response = client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "password": "password123", "role": "student"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["role"] == "student"
    assert "id" in data


def test_register_duplicate_email(client):
    """Test registering with duplicate email fails"""
    client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "password": "password123", "role": "student"},
    )
    response = client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "password": "password456", "role": "student"},
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"].lower()


def test_login_success(client):
    """Test successful login"""
    # Register user first
    client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "password": "password123", "role": "student"},
    )
    # Login
    response = client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "password123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["user"]["email"] == "test@example.com"


def test_login_invalid_credentials(client):
    """Test login with invalid credentials fails"""
    response = client.post(
        "/api/auth/login",
        json={"email": "nonexistent@example.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401


def test_me_endpoint_authenticated(client):
    """Test /me endpoint with valid token"""
    # Register and login
    client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "password": "password123", "role": "student"},
    )
    login_response = client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "password123"},
    )
    token = login_response.json()["access_token"]
    
    # Access /me endpoint
    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"


def test_me_endpoint_unauthenticated(client):
    """Test /me endpoint without token fails"""
    response = client.get("/api/auth/me")
    assert response.status_code == 401


def test_input_validation_register(client):
    """Test input validation on register"""
    response = client.post(
        "/api/auth/register",
        json={"email": "invalid-email", "password": "123", "role": "student"},
    )
    assert response.status_code == 422


def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "service" in data
