
from datetime import datetime, timedelta

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.events import router
from app.core.security import create_access_token
from app.db.database import Base, SessionLocal, engine
from app.models.event import Event
from app.models.user import User


Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(router)

client = TestClient(app)


def create_test_user(role: str, email: str):
    db = SessionLocal()

    user = User(
        name=f"{role} Test User",
        email=email,
        password_hash="test-hash",
        role=role,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return db, user


def test_normal_user_cannot_create_event():
    db, user = create_test_user(
        "USER",
        "event-normal-user@example.com",
    )

    try:
        token = create_access_token(
            {
                "sub": str(user.id),
                "role": user.role,
            }
        )

        response = client.post(
            "/api/events",
            headers={
                "Authorization": f"Bearer {token}",
            },
            json={
                "event_code": "API001",
                "name": "API Test Event",
                "venue": "Delhi Arena",
                "category": "Music",
                "date_time": (
                    datetime.now() + timedelta(days=10)
                ).isoformat(),
                "ticket_price": 500,
                "seats_available": 100,
            },
        )

        assert response.status_code == 403

    finally:
        db.query(User).filter(
            User.email == "event-normal-user@example.com"
        ).delete()

        db.commit()
        db.close()


def test_admin_can_create_event():
    db, user = create_test_user(
        "ADMIN",
        "event-admin@example.com",
    )

    try:
        token = create_access_token(
            {
                "sub": str(user.id),
                "role": user.role,
            }
        )

        response = client.post(
            "/api/events",
            headers={
                "Authorization": f"Bearer {token}",
            },
            json={
                "event_code": "API002",
                "name": "Admin Test Event",
                "venue": "Delhi Arena",
                "category": "Music",
                "date_time": (
                    datetime.now() + timedelta(days=10)
                ).isoformat(),
                "ticket_price": 500,
                "seats_available": 100,
            },
        )

        assert response.status_code == 201

        data = response.json()

        assert data["event_code"] == "API002"
        assert data["name"] == "Admin Test Event"
        assert data["ticket_price"] == 500
        assert data["seats_available"] == 100

    finally:
        db.query(Event).filter(
            Event.event_code == "API002"
        ).delete()

        db.query(User).filter(
            User.email == "event-admin@example.com"
        ).delete()

        db.commit()
        db.close()


def test_get_events_returns_upcoming_events():
    db = SessionLocal()

    try:
        upcoming_event = Event(
            event_code="UPCOMING001",
            name="Upcoming Concert",
            venue="Delhi Arena",
            category="Music",
            date_time=datetime.now() + timedelta(days=10),
            ticket_price=500,
            seats_available=100,
        )

        past_event = Event(
            event_code="PAST001",
            name="Past Concert",
            venue="Delhi Arena",
            category="Music",
            date_time=datetime.now() - timedelta(days=2),
            ticket_price=500,
            seats_available=100,
        )

        db.add_all(
            [
                upcoming_event,
                past_event,
            ]
        )

        db.commit()

        response = client.get("/api/events")

        assert response.status_code == 200

        data = response.json()

        event_codes = {
            event["event_code"]
            for event in data
        }

        assert "UPCOMING001" in event_codes
        assert "PAST001" not in event_codes

    finally:
        db.query(Event).filter(
            Event.event_code.in_(
                [
                    "UPCOMING001",
                    "PAST001",
                ]
            )
        ).delete(
            synchronize_session=False
        )

        db.commit()
        db.close()


def test_search_events_by_name():
    db = SessionLocal()

    try:
        future_date = datetime.now() + timedelta(days=10)

        event = Event(
            event_code="SEARCH001",
            name="Rock Concert",
            venue="Delhi Arena",
            category="Music",
            date_time=future_date,
            ticket_price=1000,
            seats_available=100,
        )

        db.add(event)
        db.commit()

        response = client.get(
            "/api/events/search?name=Rock"
        )

        assert response.status_code == 200

        data = response.json()

        assert len(data) == 1
        assert data[0]["name"] == "Rock Concert"

    finally:
        db.query(Event).filter(
            Event.event_code == "SEARCH001"
        ).delete()

        db.commit()
        db.close()


def test_search_events_by_venue():
    db = SessionLocal()

    try:
        future_date = datetime.now() + timedelta(days=10)

        event = Event(
            event_code="SEARCH002",
            name="Tech Conference",
            venue="Noida Expo Centre Test",
            category="Technology",
            date_time=future_date,
            ticket_price=500,
            seats_available=100,
        )

        db.add(event)
        db.commit()

        response = client.get(
            "/api/events/search?venue=Noida%20Expo%20Centre%20Test"
        )

        assert response.status_code == 200

        data = response.json()

        assert len(data) == 1
        assert data[0]["venue"] == "Noida Expo Centre Test"

    finally:
        db.query(Event).filter(
            Event.event_code == "SEARCH002"
        ).delete()

        db.commit()
        db.close()


def test_search_events_by_category():
    db = SessionLocal()

    try:
        future_date = datetime.now() + timedelta(days=10)

        event = Event(
            event_code="SEARCH003",
            name="Jazz Night",
            venue="City Hall",
            category="TestMusicCategory",
            date_time=future_date,
            ticket_price=800,
            seats_available=50,
        )

        db.add(event)
        db.commit()

        response = client.get(
            "/api/events/search?category=TestMusicCategory"
        )

        assert response.status_code == 200

        data = response.json()

        assert len(data) == 1
        assert data[0]["category"] == "TestMusicCategory"

    finally:
        db.query(Event).filter(
            Event.event_code == "SEARCH003"
        ).delete()

        db.commit()
        db.close()


def test_admin_can_update_event():
    db = SessionLocal()

    try:
        event = Event(
            event_code="UPDATE001",
            name="Old Event Name",
            venue="Old Venue",
            category="Music",
            date_time=datetime.now() + timedelta(days=10),
            ticket_price=500,
            seats_available=100,
        )

        db.add(event)
        db.commit()
        db.refresh(event)

        user = User(
            name="Update Admin",
            email="update-admin@example.com",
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

        response = client.put(
            f"/api/events/{event.id}",
            headers={
                "Authorization": f"Bearer {token}",
            },
            json={
                "event_code": "UPDATE001",
                "name": "Updated Event Name",
                "venue": "Updated Venue",
                "category": "Technology",
                "date_time": (
                    datetime.now() + timedelta(days=20)
                ).isoformat(),
                "ticket_price": 800,
                "seats_available": 150,
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert data["event_code"] == "UPDATE001"
        assert data["name"] == "Updated Event Name"
        assert data["venue"] == "Updated Venue"
        assert data["category"] == "Technology"
        assert data["ticket_price"] == 800
        assert data["seats_available"] == 150

    finally:
        db.query(Event).filter(
            Event.event_code == "UPDATE001"
        ).delete()

        db.query(User).filter(
            User.email == "update-admin@example.com"
        ).delete()

        db.commit()
        db.close()


def test_normal_user_cannot_update_event():
    db = SessionLocal()

    try:
        event = Event(
            event_code="UPDATE002",
            name="Protected Event",
            venue="Delhi Arena",
            category="Music",
            date_time=datetime.now() + timedelta(days=10),
            ticket_price=500,
            seats_available=100,
        )

        db.add(event)
        db.commit()
        db.refresh(event)

        user = User(
            name="Update Normal User",
            email="update-user@example.com",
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

        response = client.put(
            f"/api/events/{event.id}",
            headers={
                "Authorization": f"Bearer {token}",
            },
            json={
                "event_code": "UPDATE002",
                "name": "Hacked Event",
                "venue": "New Venue",
                "category": "Technology",
                "date_time": (
                    datetime.now() + timedelta(days=20)
                ).isoformat(),
                "ticket_price": 100,
                "seats_available": 10,
            },
        )

        assert response.status_code == 403

    finally:
        db.query(Event).filter(
            Event.event_code == "UPDATE002"
        ).delete()

        db.query(User).filter(
            User.email == "update-user@example.com"
        ).delete()

        db.commit()
        db.close()


def test_update_event_rejects_duplicate_event_code():
    db = SessionLocal()

    try:
        event1 = Event(
            event_code="UPDATE003",
            name="First Event",
            venue="Delhi Arena",
            category="Music",
            date_time=datetime.now() + timedelta(days=10),
            ticket_price=500,
            seats_available=100,
        )

        event2 = Event(
            event_code="UPDATE004",
            name="Second Event",
            venue="Mumbai Arena",
            category="Sports",
            date_time=datetime.now() + timedelta(days=15),
            ticket_price=700,
            seats_available=100,
        )

        user = User(
            name="Duplicate Code Admin",
            email="duplicate-code-admin@example.com",
            password_hash="test-hash",
            role="ADMIN",
        )

        db.add_all(
            [
                event1,
                event2,
                user,
            ]
        )

        db.commit()

        db.refresh(event1)
        db.refresh(event2)
        db.refresh(user)

        token = create_access_token(
            {
                "sub": str(user.id),
                "role": user.role,
            }
        )

        response = client.put(
            f"/api/events/{event1.id}",
            headers={
                "Authorization": f"Bearer {token}",
            },
            json={
                "event_code": "UPDATE004",
                "name": "Updated Event",
                "venue": "New Venue",
                "category": "Music",
                "date_time": (
                    datetime.now() + timedelta(days=20)
                ).isoformat(),
                "ticket_price": 900,
                "seats_available": 100,
            },
        )

        assert response.status_code == 409

    finally:
        db.query(Event).filter(
            Event.event_code.in_(
                [
                    "UPDATE003",
                    "UPDATE004",
                ]
            )
        ).delete(
            synchronize_session=False
        )

        db.query(User).filter(
            User.email == "duplicate-code-admin@example.com"
        ).delete()

        db.commit()
        db.close()


def test_admin_can_delete_event():
    db = SessionLocal()

    try:
        event = Event(
            event_code="DELETE001",
            name="Event To Delete",
            venue="Delhi Arena",
            category="Music",
            date_time=datetime.now() + timedelta(days=10),
            ticket_price=500,
            seats_available=100,
        )

        user = User(
            name="Delete Admin",
            email="delete-admin@example.com",
            password_hash="test-hash",
            role="ADMIN",
        )

        db.add_all([event, user])
        db.commit()
        db.refresh(event)
        db.refresh(user)

        token = create_access_token(
            {
                "sub": str(user.id),
                "role": user.role,
            }
        )

        response = client.delete(
            f"/api/events/{event.id}",
            headers={
                "Authorization": f"Bearer {token}",
            },
        )

        assert response.status_code == 204

        deleted_event = db.query(Event).filter(
            Event.id == event.id
        ).first()

        assert deleted_event is None

    finally:
        db.query(Event).filter(
            Event.event_code == "DELETE001"
        ).delete()

        db.query(User).filter(
            User.email == "delete-admin@example.com"
        ).delete()

        db.commit()
        db.close()


def test_normal_user_cannot_delete_event():
    db = SessionLocal()

    try:
        event = Event(
            event_code="DELETE002",
            name="Protected Event",
            venue="Delhi Arena",
            category="Music",
            date_time=datetime.now() + timedelta(days=10),
            ticket_price=500,
            seats_available=100,
        )

        user = User(
            name="Delete Normal User",
            email="delete-user@example.com",
            password_hash="test-hash",
            role="USER",
        )

        db.add_all([event, user])
        db.commit()
        db.refresh(event)
        db.refresh(user)

        token = create_access_token(
            {
                "sub": str(user.id),
                "role": user.role,
            }
        )

        response = client.delete(
            f"/api/events/{event.id}",
            headers={
                "Authorization": f"Bearer {token}",
            },
        )

        assert response.status_code == 403

    finally:
        db.query(Event).filter(
            Event.event_code == "DELETE002"
        ).delete()

        db.query(User).filter(
            User.email == "delete-user@example.com"
        ).delete()

        db.commit()
        db.close()


def test_admin_can_add_seats():
    db = SessionLocal()

    try:
        event = Event(
            event_code="SEATS001",
            name="Seat Addition Event",
            venue="Delhi Arena",
            category="Music",
            date_time=datetime.now() + timedelta(days=10),
            ticket_price=500,
            seats_available=100,
        )

        user = User(
            name="Seats Admin",
            email="seats-admin@example.com",
            password_hash="test-hash",
            role="ADMIN",
        )

        db.add_all([event, user])
        db.commit()
        db.refresh(event)
        db.refresh(user)

        token = create_access_token(
            {
                "sub": str(user.id),
                "role": user.role,
            }
        )

        response = client.post(
            f"/api/events/{event.id}/add-seats",
            headers={
                "Authorization": f"Bearer {token}",
            },
            json={
                "seats": 50,
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert data["seats_available"] == 150

    finally:
        db.query(Event).filter(
            Event.event_code == "SEATS001"
        ).delete()

        db.query(User).filter(
            User.email == "seats-admin@example.com"
        ).delete()

        db.commit()
        db.close()


def test_normal_user_cannot_add_seats():
    db = SessionLocal()

    try:
        event = Event(
            event_code="SEATS002",
            name="Protected Seat Event",
            venue="Delhi Arena",
            category="Music",
            date_time=datetime.now() + timedelta(days=10),
            ticket_price=500,
            seats_available=100,
        )

        user = User(
            name="Seats Normal User",
            email="seats-user@example.com",
            password_hash="test-hash",
            role="USER",
        )

        db.add_all([event, user])
        db.commit()
        db.refresh(event)
        db.refresh(user)

        token = create_access_token(
            {
                "sub": str(user.id),
                "role": user.role,
            }
        )

        response = client.post(
            f"/api/events/{event.id}/add-seats",
            headers={
                "Authorization": f"Bearer {token}",
            },
            json={
                "seats": 50,
            },
        )

        assert response.status_code == 403

    finally:
        db.query(Event).filter(
            Event.event_code == "SEATS002"
        ).delete()

        db.query(User).filter(
            User.email == "seats-user@example.com"
        ).delete()

        db.commit()
        db.close()
