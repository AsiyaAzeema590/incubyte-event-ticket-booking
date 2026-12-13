from datetime import datetime

from sqlalchemy.orm import Session

from app.models.event import Event


class EventRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        event_code: str,
        name: str,
        venue: str,
        category: str,
        date_time: datetime,
        ticket_price: float,
        seats_available: int,
    ):
        event = Event(
            event_code=event_code,
            name=name,
            venue=venue,
            category=category,
            date_time=date_time,
            ticket_price=ticket_price,
            seats_available=seats_available,
        )

        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)

        return event

    def find_by_id(self, event_id: int):
        return (
            self.db.query(Event)
            .filter(Event.id == event_id)
            .first()
        )

    def find_by_code(self, event_code: str):
        return (
            self.db.query(Event)
            .filter(Event.event_code == event_code)
            .first()
        )

    def find_by_event_code(self, event_code: str):
        return self.find_by_code(event_code)

    def find_upcoming(self):
        return (
            self.db.query(Event)
            .filter(Event.date_time > datetime.now())
            .order_by(Event.date_time.asc())
            .all()
        )

    def search(
        self,
        name=None,
        venue=None,
        category=None,
        start_date=None,
        end_date=None,
        min_price=None,
        max_price=None,
    ):
        query = self.db.query(Event)

        if name:
            query = query.filter(
                Event.name.ilike(f"%{name}%")
            )

        if venue:
            query = query.filter(
                Event.venue.ilike(f"%{venue}%")
            )

        if category:
            query = query.filter(
                Event.category.ilike(f"%{category}%")
            )

        if start_date:
            query = query.filter(
                Event.date_time >= start_date
            )

        if end_date:
            query = query.filter(
                Event.date_time <= end_date
            )

        if min_price is not None:
            query = query.filter(
                Event.ticket_price >= min_price
            )

        if max_price is not None:
            query = query.filter(
                Event.ticket_price <= max_price
            )

        query = query.filter(
            Event.date_time > datetime.now()
        )

        return (
            query
            .order_by(Event.date_time.asc())
            .all()
        )

    def update(
        self,
        event: Event,
        event_code: str,
        name: str,
        venue: str,
        category: str,
        date_time: datetime,
        ticket_price: float,
        seats_available: int,
    ):
        event.event_code = event_code
        event.name = name
        event.venue = venue
        event.category = category
        event.date_time = date_time
        event.ticket_price = ticket_price
        event.seats_available = seats_available

        self.db.commit()
        self.db.refresh(event)

        return event

    def delete(self, event: Event):
        self.db.delete(event)
        self.db.commit()