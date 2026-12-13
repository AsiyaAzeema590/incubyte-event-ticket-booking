from datetime import datetime

from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository


class BookingService:
    def __init__(
        self,
        booking_repository: BookingRepository,
        event_repository: EventRepository,
    ):
        self.booking_repository = booking_repository
        self.event_repository = event_repository

    def create_booking(
        self,
        user_id: int,
        event_id: int,
        tickets: int,
    ):
        event = self.event_repository.find_by_id(event_id)

        if not event:
            raise ValueError("Event not found")

        if tickets < 1:
            raise ValueError(
                "Tickets must be at least 1"
            )

        if event.date_time <= datetime.now():
            raise ValueError(
                "Past events cannot be booked"
            )

        if tickets > event.seats_available:
            raise ValueError(
                "Not enough seats available"
            )

        total_price = event.ticket_price * tickets

        event.seats_available -= tickets

        self.event_repository.db.commit()
        self.event_repository.db.refresh(event)

        return self.booking_repository.create(
            user_id=user_id,
            event_id=event_id,
            tickets=tickets,
            total_price=total_price,
        )

    def get_my_bookings(self, user_id: int):
        return self.booking_repository.find_by_user_id(
            user_id
        )

    def cancel_booking(
        self,
        booking_id: int,
        user_id: int,
    ):
        booking = self.booking_repository.find_by_id(
            booking_id
        )

        if not booking:
            raise ValueError("Booking not found")

        if booking.user_id != user_id:
            raise PermissionError(
                "You can only cancel your own booking"
            )

        if booking.status == "CANCELLED":
            raise ValueError(
                "Booking is already cancelled"
            )

        event = self.event_repository.find_by_id(
            booking.event_id
        )

        if not event:
            raise ValueError("Event not found")

        if event.date_time <= datetime.now():
            raise ValueError(
                "Booking cannot be cancelled after event starts"
            )

        event.seats_available += booking.tickets

        self.event_repository.db.commit()
        self.event_repository.db.refresh(event)

        return self.booking_repository.update_status(
            booking,
            "CANCELLED",
        )