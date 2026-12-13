from datetime import datetime, timedelta

from app.db.database import Base, SessionLocal, engine
from app.models.event import Event
from app.repositories.event_repository import EventRepository


Base.metadata.create_all(bind=engine)


def test_event_repository_creates_and_finds_event():
    db = SessionLocal()

    try:
        repository = EventRepository(db)

        event = repository.create(
            event_code="REPO001",
            name="Repository Test Event",
            venue="Test Arena",
            category="Music",
            date_time=datetime.now() + timedelta(days=10),
            ticket_price=500,
            seats_available=100,
        )

        found_event = repository.find_by_code("REPO001")

        assert found_event is not None
        assert found_event.id == event.id
        assert found_event.event_code == "REPO001"
        assert found_event.name == "Repository Test Event"
        assert found_event.seats_available == 100

    finally:
        db.query(Event).filter(
            Event.event_code == "REPO001"
        ).delete()
        db.commit()
        db.close()