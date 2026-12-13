import pytest

from app.services.auth_service import AuthService


class FakeUserRepository:
    def __init__(self):
        self.users = []

    def find_by_email(self, email: str):
        return next(
            (user for user in self.users if user.email == email),
            None,
        )

    def create(self, name: str, email: str, password_hash: str):
        class FakeUser:
            pass

        user = FakeUser()
        user.name = name
        user.email = email
        user.password_hash = password_hash
        user.role = "USER"

        self.users.append(user)

        return user


def test_register_user_creates_user():
    repository = FakeUserRepository()
    service = AuthService(repository)

    user = service.register_user(
        name="Asiya",
        email="asiya@example.com",
        password="password123",
    )

    assert user.name == "Asiya"
    assert user.email == "asiya@example.com"
    assert user.role == "USER"
    assert user.password_hash != "password123"


def test_register_user_rejects_duplicate_email():
    repository = FakeUserRepository()
    service = AuthService(repository)

    service.register_user(
        name="Asiya",
        email="asiya@example.com",
        password="password123",
    )

    with pytest.raises(ValueError, match="Email already registered"):
        service.register_user(
            name="Another User",
            email="asiya@example.com",
            password="password456",
        )