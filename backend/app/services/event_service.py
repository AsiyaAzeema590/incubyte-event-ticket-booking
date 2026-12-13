from datetime import datetime, timezone

from app.repositories.event_repository import EventRepository


class EventService:
    def __init__(self, repository: EventRepository):
        self.repository = repository

    def create_event(
        self,
        event_code: str,
        name: str,
        venue: str,
        category: str,
        date_time: datetime,
        ticket_price: float,
        seats_available: int,
    ):
        if ticket_price < 0:
            raise ValueError("Ticket price cannot be negative")

        if seats_available < 0:
            raise ValueError("Seats available cannot be negative")

        if date_time.tzinfo is not None:
            date_time = date_time.astimezone(timezone.utc).replace(
                tzinfo=None
            )

        if date_time <= datetime.now():
            raise ValueError("Event date must be in the future")

        existing_event = self.repository.find_by_event_code(
            event_code
        )

        if existing_event:
            raise ValueError("Event code already exists")

        return self.repository.create(
            event_code=event_code,
            name=name,
            venue=venue,
            category=category,
            date_time=date_time,
            ticket_price=ticket_price,
            seats_available=seats_available,
        )

    def get_upcoming_events(self):
        return self.repository.find_upcoming()

    def search_events(
        self,
        name=None,
        venue=None,
        category=None,
        start_date=None,
        end_date=None,
        min_price=None,
        max_price=None,
    ):
        return self.repository.search(
            name=name,
            venue=venue,
            category=category,
            start_date=start_date,
            end_date=end_date,
            min_price=min_price,
            max_price=max_price,
        )

    def update_event(
        self,
        event_id: int,
        event_code: str,
        name: str,
        venue: str,
        category: str,
        date_time: datetime,
        ticket_price: float,
        seats_available: int,
    ):
        if ticket_price < 0:
            raise ValueError("Ticket price cannot be negative")

        if seats_available < 0:
            raise ValueError("Seats available cannot be negative")

        if date_time.tzinfo is not None:
            date_time = date_time.astimezone(timezone.utc).replace(
                tzinfo=None
            )

        if date_time <= datetime.now():
            raise ValueError("Event date must be in the future")

        event = self.repository.find_by_id(event_id)

        if not event:
            raise ValueError("Event not found")

        existing_event = self.repository.find_by_event_code(
            event_code
        )

        if existing_event and existing_event.id != event_id:
            raise ValueError("Event code already exists")

        return self.repository.update(
            event=event,
            event_code=event_code,
            name=name,
            venue=venue,
            category=category,
            date_time=date_time,
            ticket_price=ticket_price,
            seats_available=seats_available,
        )

    def add_seats(self, event_id: int, seats: int):
        event = self.repository.find_by_id(event_id)

        if not event:
            raise ValueError("Event not found")

        if seats < 1:
            raise ValueError("Seats to add must be at least 1")

        event.seats_available += seats

        self.repository.db.commit()
        self.repository.db.refresh(event)

        return event

    def delete_event(self, event_id: int):
        event = self.repository.find_by_id(event_id)

        if not event:
            raise ValueError("Event not found")

        self.repository.db.delete(event)
        self.repository.db.commit()