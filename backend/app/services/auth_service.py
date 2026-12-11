from app.models.user import User


class AuthService:

    def register_user(
        self,
        name: str,
        email: str,
        password: str
    ) -> User:
        password_hash = f"hashed_{password}"

        return User(
            name=name,
            email=email,
            password_hash=password_hash,
            role="USER"
        )