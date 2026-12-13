from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.core.dependencies import get_current_user, require_admin
from app.core.security import create_access_token
from app.db.database import SessionLocal
from app.models.user import User


app = FastAPI()


@app.get("/protected")
def protected_route(
    current_user: User = Depends(get_current_user),
):
    return {
        "message": "Access granted",
        "email": current_user.email,
    }


@app.get("/admin-only")
def admin_only_route(
    current_user: User = Depends(require_admin),
):
    return {
        "message": "Admin access granted",
        "email": current_user.email,
    }


client = TestClient(app)


def test_protected_endpoint_rejects_missing_token():
    response = client.get("/protected")

    assert response.status_code == 401


def test_protected_endpoint_accepts_valid_token():
    db = SessionLocal()

    try:
        user = User(
            name="Protected Test User",
            email="protected-test@example.com",
            password_hash="test-hash",
            role="USER",
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        token = create_access_token(
            {
                "sub": str(user.id),
                "role": user.role,
            }
        )

        response = client.get(
            "/protected",
            headers={
                "Authorization": f"Bearer {token}",
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert data["message"] == "Access granted"
        assert data["email"] == "protected-test@example.com"

    finally:
        db.query(User).filter(
            User.email == "protected-test@example.com"
        ).delete()
        db.commit()
        db.close()


def test_admin_endpoint_rejects_normal_user():
    db = SessionLocal()

    try:
        user = User(
            name="Normal User",
            email="normal-user-test@example.com",
            password_hash="test-hash",
            role="USER",
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        token = create_access_token(
            {
                "sub": str(user.id),
                "role": user.role,
            }
        )

        response = client.get(
            "/admin-only",
            headers={
                "Authorization": f"Bearer {token}",
            },
        )

        assert response.status_code == 403

    finally:
        db.query(User).filter(
            User.email == "normal-user-test@example.com"
        ).delete()
        db.commit()
        db.close()


def test_admin_endpoint_accepts_admin_user():
    db = SessionLocal()

    try:
        user = User(
            name="Admin Test User",
            email="admin-test@example.com",
            password_hash="test-hash",
            role="ADMIN",
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        token = create_access_token(
            {
                "sub": str(user.id),
                "role": user.role,
            }
        )

        response = client.get(
            "/admin-only",
            headers={
                "Authorization": f"Bearer {token}",
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert data["message"] == "Admin access granted"
        assert data["email"] == "admin-test@example.com"

    finally:
        db.query(User).filter(
            User.email == "admin-test@example.com"
        ).delete()
        db.commit()
        db.close()