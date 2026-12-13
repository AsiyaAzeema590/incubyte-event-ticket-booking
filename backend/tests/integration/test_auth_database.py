from app.db.database import Base, SessionLocal, engine
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService


def test_register_user_persists_user_in_database():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        repository = UserRepository(db)
        service = AuthService(repository)

        user = service.register_user(
            name="Database User",
            email="database-user@example.com",
            password="password123",
        )

        saved_user = db.query(User).filter(
            User.email == "database-user@example.com"
        ).first()

        assert saved_user is not None
        assert saved_user.id == user.id
        assert saved_user.name == "Database User"
        assert saved_user.password_hash != "password123"

    finally:
        db.query(User).filter(
            User.email == "database-user@example.com"
        ).delete()
        db.commit()
        db.close()