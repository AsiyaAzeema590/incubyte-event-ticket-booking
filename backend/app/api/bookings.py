from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.schemas.booking import (
    BookingCreateRequest,
    BookingResponse,
)
from app.services.booking_service import BookingService


router = APIRouter(
    prefix="/api",
    tags=["Bookings"],
)


def get_booking_service(db: Session):
    booking_repository = BookingRepository(db)
    event_repository = EventRepository(db)

    return BookingService(
        booking_repository=booking_repository,
        event_repository=event_repository,
    )


@router.post(
    "/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_event(
    event_id: int,
    request: BookingCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = get_booking_service(db)

    try:
        return service.create_booking(
            user_id=current_user.id,
            event_id=event_id,
            tickets=request.tickets,
        )

    except ValueError as error:
        message = str(error)

        if message == "Event not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=message,
            )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message,
        )


@router.get(
    "/bookings/me",
    response_model=list[BookingResponse],
)
def get_my_bookings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = get_booking_service(db)

    return service.get_my_bookings(
        current_user.id
    )


@router.post(
    "/bookings/{booking_id}/cancel",
    response_model=BookingResponse,
)
def cancel_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = get_booking_service(db)

    try:
        return service.cancel_booking(
            booking_id=booking_id,
            user_id=current_user.id,
        )

    except PermissionError as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error),
        )

    except ValueError as error:
        message = str(error)

        if message in {
            "Booking not found",
            "Event not found",
        }:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=message,
            )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message,
        )