
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EventCreateRequest(BaseModel):
    event_code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=200)
    venue: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=100)
    date_time: datetime
    ticket_price: float = Field(ge=0)
    seats_available: int = Field(ge=0)


class EventUpdateRequest(BaseModel):
    event_code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=200)
    venue: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=100)
    date_time: datetime
    ticket_price: float = Field(ge=0)
    seats_available: int = Field(ge=0)


class AddSeatsRequest(BaseModel):
    seats: int = Field(ge=1)


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    date_time: datetime
    ticket_price: float
    seats_available: int