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