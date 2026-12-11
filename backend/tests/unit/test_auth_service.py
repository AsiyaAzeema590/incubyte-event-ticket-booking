import pytest

from app.services.auth_service import AuthService


def test_register_user_creates_user():
    service = AuthService()

    user = service.register_user(
        name="Asiya",
        email="asiya@example.com",
        password="password123"
    )

    assert user.name == "Asiya"
    assert user.email == "asiya@example.com"
    assert user.role == "USER"
    assert user.password_hash != "password123"


def test_register_user_rejects_duplicate_email():
    service = AuthService()

    service.register_user(
        name="Asiya",
        email="asiya@example.com",
        password="password123"
    )

    with pytest.raises(ValueError, match="Email already registered"):
        service.register_user(
            name="Another User",
            email="asiya@example.com",
            password="password456"
        )