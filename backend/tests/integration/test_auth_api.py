import uuid

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def unique_email(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4()}@example.com"


def test_register_endpoint_creates_user():
    email = unique_email("api-user")

    response = client.post(
        "/api/auth/register",
        json={
            "name": "API User",
            "email": email,
            "password": "password123",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "API User"
    assert data["email"] == email
    assert data["role"] == "USER"
    assert "password" not in data
    assert "password_hash" not in data


def test_login_endpoint_returns_access_token():
    email = unique_email("login-user")

    register_response = client.post(
        "/api/auth/register",
        json={
            "name": "Login User",
            "email": email,
            "password": "password123",
        },
    )

    assert register_response.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": "password123",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"