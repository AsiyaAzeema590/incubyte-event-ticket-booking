from datetime import datetime, timedelta

import pytest

from app.services.event_service import EventService


class FakeEventRepository:
    def __init__(self):
        self.events = []

    def create(self, **event_data):
        event = event_data.copy()
        event["id"] = len(self.events) + 1
        self.events.append(event)
        return event

    def find_by_code(self, event_code):
        for event in self.events:
            if event["event_code"] == event_code:
                return event

        return None

    def find_by_event_code(self, event_code):
        return self.find_by_code(event_code)


def test_create_event_successfully():
    repository = FakeEventRepository()
    service = EventService(repository)

    event_date = datetime.now() + timedelta(days=10)

    event = service.create_event(
        event_code="EVT001",
        name="Music Concert",
        venue="Delhi Arena",
        category="Music",
        date_time=event_date,
        ticket_price=500,
        seats_available=100,
    )

    assert event["event_code"] == "EVT001"
    assert event["name"] == "Music Concert"
    assert event["venue"] == "Delhi Arena"
    assert event["category"] == "Music"
    assert event["ticket_price"] == 500
    assert event["seats_available"] == 100


def test_create_event_rejects_duplicate_event_code():
    repository = FakeEventRepository()
    service = EventService(repository)

    event_date = datetime.now() + timedelta(days=10)

    service.create_event(
        event_code="EVT001",
        name="First Event",
        venue="Delhi Arena",
        category="Music",
        date_time=event_date,
        ticket_price=500,
        seats_available=100,
    )

    with pytest.raises(
        ValueError,
        match="Event code already exists",
    ):
        service.create_event(
            event_code="EVT001",
            name="Second Event",
            venue="Mumbai Arena",
            category="Sports",
            date_time=event_date,
            ticket_price=700,
            seats_available=200,
        )


def test_create_event_rejects_negative_ticket_price():
    repository = FakeEventRepository()
    service = EventService(repository)

    event_date = datetime.now() + timedelta(days=10)

    with pytest.raises(
        ValueError,
        match="Ticket price cannot be negative",
    ):
        service.create_event(
            event_code="EVT002",
            name="Music Concert",
            venue="Delhi Arena",
            category="Music",
            date_time=event_date,
            ticket_price=-100,
            seats_available=100,
        )


def test_create_event_rejects_negative_seats():
    repository = FakeEventRepository()
    service = EventService(repository)

    event_date = datetime.now() + timedelta(days=10)

    with pytest.raises(
        ValueError,
        match="Seats available cannot be negative",
    ):
        service.create_event(
            event_code="EVT003",
            name="Sports Event",
            venue="Delhi Stadium",
            category="Sports",
            date_time=event_date,
            ticket_price=500,
            seats_available=-10,
        )


def test_create_event_rejects_past_event():
    repository = FakeEventRepository()
    service = EventService(repository)

    past_date = datetime.now() - timedelta(days=1)

    with pytest.raises(
        ValueError,
        match="Event date must be in the future",
    ):
        service.create_event(
            event_code="EVT004",
            name="Past Event",
            venue="Delhi Arena",
            category="Music",
            date_time=past_date,
            ticket_price=500,
            seats_available=100,
        )