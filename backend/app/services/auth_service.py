from app.core.security import create_access_token, hash_password, verify_password
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def register_user(
        self,
        name: str,
        email: str,
        password: str,
    ):
        existing_user = self.user_repository.find_by_email(email)

        if existing_user:
            raise ValueError("Email already registered")

        password_hash = hash_password(password)

        return self.user_repository.create(
            name=name,
            email=email,
            password_hash=password_hash,
        )

    def login_user(
        self,
        email: str,
        password: str,
    ) -> str:
        user = self.user_repository.find_by_email(email)

        if not user:
            raise ValueError("Invalid email or password")

        if not verify_password(password, user.password_hash):
            raise ValueError("Invalid email or password")

        return create_access_token(
            {
                "sub": str(user.id),
                "role": user.role,
            }
        )