
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin
from app.db.database import get_db
from app.models.user import User
from app.repositories.event_repository import EventRepository
from app.schemas.event import (
    AddSeatsRequest,
    EventCreateRequest,
    EventResponse,
)
from app.services.event_service import EventService


router = APIRouter(
    prefix="/api/events",
    tags=["Events"],
)


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_event(
    request: EventCreateRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    repository = EventRepository(db)
    service = EventService(repository)

    try:
        return service.create_event(
            event_code=request.event_code,
            name=request.name,
            venue=request.venue,
            category=request.category,
            date_time=request.date_time,
            ticket_price=request.ticket_price,
            seats_available=request.seats_available,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )


@router.get(
    "",
    response_model=list[EventResponse],
)
def get_events(
    db: Session = Depends(get_db),
):
    repository = EventRepository(db)
    service = EventService(repository)

    return service.get_upcoming_events()


@router.get(
    "/search",
    response_model=list[EventResponse],
)
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    db: Session = Depends(get_db),
):
    repository = EventRepository(db)
    service = EventService(repository)

    return service.search_events(
        name=name,
        venue=venue,
        category=category,
        start_date=start_date,
        end_date=end_date,
        min_price=min_price,
        max_price=max_price,
    )


@router.put(
    "/{event_id}",
    response_model=EventResponse,
)
def update_event(
    event_id: int,
    request: EventCreateRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    repository = EventRepository(db)
    service = EventService(repository)

    try:
        return service.update_event(
            event_id=event_id,
            event_code=request.event_code,
            name=request.name,
            venue=request.venue,
            category=request.category,
            date_time=request.date_time,
            ticket_price=request.ticket_price,
            seats_available=request.seats_available,
        )

    except ValueError as error:
        if str(error) == "Event not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(error),
            )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )


@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse,
)
def add_seats(
    event_id: int,
    request: AddSeatsRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    repository = EventRepository(db)
    service = EventService(repository)

    try:
        return service.add_seats(
            event_id=event_id,
            seats=request.seats,
        )

    except ValueError as error:
        if str(error) == "Event not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(error),
            )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_event(
    event_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    repository = EventRepository(db)
    service = EventService(repository)

    try:
        service.delete_event(event_id)

    except ValueError as error:
        if str(error) == "Event not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(error),
            )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )

    return None
