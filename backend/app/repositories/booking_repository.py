from sqlalchemy.orm import Session

from app.models.booking import Booking


class BookingRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        user_id: int,
        event_id: int,
        tickets: int,
        total_price: float,
    ):
        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            tickets=tickets,
            total_price=total_price,
            status="CONFIRMED",
        )

        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)

        return booking

    def find_by_id(self, booking_id: int):
        return (
            self.db.query(Booking)
            .filter(Booking.id == booking_id)
            .first()
        )

    def find_by_user_id(self, user_id: int):
        return (
            self.db.query(Booking)
            .filter(Booking.user_id == user_id)
            .order_by(Booking.booking_datetime.desc())
            .all()
        )

    def update_status(self, booking, status: str):
        booking.status = status

        self.db.commit()
        self.db.refresh(booking)

        return booking