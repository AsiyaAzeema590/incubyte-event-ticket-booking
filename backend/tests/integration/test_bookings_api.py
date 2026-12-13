import uuid
from datetime import datetime, timedelta

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.auth import router as auth_router
from app.api.bookings import router as bookings_router
from app.api.events import router as events_router
from app.core.security import create_access_token
from app.db.database import Base, SessionLocal, engine
from app.models.event import Event
from app.models.user import User


Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(auth_router)
app.include_router(events_router)
app.include_router(bookings_router)

client = TestClient(app)


def unique_email(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4()}@example.com"


def create_user(
    email: str,
    role: str = "USER",
):
    db = SessionLocal()

    user = User(
        name="Test User",
        email=email,
        password_hash="test-password",
        role=role,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    user_id = user.id

    db.close()

    return user_id


def create_event(
    name: str = "Test Event",
    seats: int = 100,
    ticket_price: float = 50.0,
    date_time=None,
):
    db = SessionLocal()

    if date_time is None:
        date_time = datetime.now() + timedelta(days=30)

    event = Event(
        event_code=f"TEST-{uuid.uuid4()}",
        name=name,
        venue="Test Venue",
        category="Test Category",
        date_time=date_time,
        ticket_price=ticket_price,
        seats_available=seats,
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    event_id = event.id

    db.close()

    return event_id


def auth_headers(user_id: int):
    token = create_access_token(
        {
            "sub": str(user_id),
            "role": "USER",
        }
    )

    return {
        "Authorization": f"Bearer {token}"
    }


def test_user_can_book_event():
    user_id = create_user(
        unique_email("booking-user")
    )

    event_id = create_event(
        seats=100,
        ticket_price=50.0,
    )

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=auth_headers(user_id),
    )

    assert response.status_code == 201

    data = response.json()

    assert data["user_id"] == user_id
    assert data["event_id"] == event_id
    assert data["tickets"] == 2
    assert data["total_price"] == 100.0
    assert data["status"] == "CONFIRMED"


def test_booking_reduces_available_seats():
    user_id = create_user(
        unique_email("seat-user")
    )

    event_id = create_event(
        seats=100,
        ticket_price=50.0,
    )

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 5},
        headers=auth_headers(user_id),
    )

    assert response.status_code == 201

    db = SessionLocal()

    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    assert event.seats_available == 95

    db.close()


def test_cannot_book_more_tickets_than_available():
    user_id = create_user(
        unique_email("limited-user")
    )

    event_id = create_event(
        seats=2,
        ticket_price=50.0,
    )

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 3},
        headers=auth_headers(user_id),
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Not enough seats available"
    )


def test_cannot_book_past_event():
    user_id = create_user(
        unique_email("past-user")
    )

    event_id = create_event(
        seats=100,
        date_time=datetime.now() - timedelta(days=1),
    )

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 1},
        headers=auth_headers(user_id),
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Past events cannot be booked"
    )


def test_my_bookings_returns_current_users_bookings():
    user_id = create_user(
        unique_email("my-bookings")
    )

    event_id = create_event(
        seats=100,
        ticket_price=75.0,
    )

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=auth_headers(user_id),
    )

    assert booking_response.status_code == 201

    response = client.get(
        "/api/bookings/me",
        headers=auth_headers(user_id),
    )

    assert response.status_code == 200

    data = response.json()

    booking = next(
        item
        for item in data
        if item["event_id"] == event_id
    )

    assert booking["tickets"] == 2
    assert booking["total_price"] == 150.0
    assert booking["status"] == "CONFIRMED"


def test_user_can_cancel_own_booking():
    user_id = create_user(
        unique_email("cancel-user")
    )

    event_id = create_event(
        seats=100,
        ticket_price=50.0,
    )

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 3},
        headers=auth_headers(user_id),
    )

    assert booking_response.status_code == 201

    booking_id = booking_response.json()["id"]

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=auth_headers(user_id),
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "CANCELLED"


def test_cancellation_restores_seats():
    user_id = create_user(
        unique_email("restore-user")
    )

    event_id = create_event(
        seats=100,
        ticket_price=50.0,
    )

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 10},
        headers=auth_headers(user_id),
    )

    assert booking_response.status_code == 201

    booking_id = booking_response.json()["id"]

    cancel_response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=auth_headers(user_id),
    )

    assert cancel_response.status_code == 200

    db = SessionLocal()

    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    assert event.seats_available == 100

    db.close()


def test_user_cannot_cancel_another_users_booking():
    owner_id = create_user(
        unique_email("owner")
    )

    other_user_id = create_user(
        unique_email("other")
    )

    event_id = create_event()

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 1},
        headers=auth_headers(owner_id),
    )

    assert booking_response.status_code == 201

    booking_id = booking_response.json()["id"]

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=auth_headers(other_user_id),
    )

    assert response.status_code == 403


def test_cannot_cancel_booking_twice():
    user_id = create_user(
        unique_email("double-cancel")
    )

    event_id = create_event()

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 1},
        headers=auth_headers(user_id),
    )

    assert booking_response.status_code == 201

    booking_id = booking_response.json()["id"]

    first_cancel = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=auth_headers(user_id),
    )

    assert first_cancel.status_code == 200

    second_cancel = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=auth_headers(user_id),
    )

    assert second_cancel.status_code == 400
    assert second_cancel.json()["detail"] == (
        "Booking is already cancelled"
    )