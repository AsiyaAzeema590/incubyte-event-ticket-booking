from app.models.user import User


class AuthService:

    def __init__(self):
        self.users = []

    def register_user(
        self,
        name: str,
        email: str,
        password: str
    ) -> User:

        existing_user = next(
            (user for user in self.users if user.email == email),
            None
        )

        if existing_user:
            raise ValueError("Email already registered")

        password_hash = f"hashed_{password}"

        user = User(
            name=name,
            email=email,
            password_hash=password_hash,
            role="USER"
        )

        self.users.append(user)

        return user