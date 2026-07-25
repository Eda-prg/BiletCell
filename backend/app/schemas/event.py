from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.event import EventCategory, EventStatus

class EventSectorCreate(BaseModel):
    sector_id: int
    price: float

class EventCreate(BaseModel):
    title: str
    description: Optional[str] = None
    category: EventCategory
    venue_id: int
    event_date: datetime
    cover_image: Optional[str] = None
    base_price: float = 0.0
    sectors: List[EventSectorCreate] = []

class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[EventCategory] = None
    event_date: Optional[datetime] = None
    status: Optional[EventStatus] = None
    cover_image: Optional[str] = None

class SectorResponse(BaseModel):
    id: int
    name: str
    sector_type: str
    color_code: str
    row_count: int
    seat_per_row: int
    price: Optional[float] = None

    class Config:
        from_attributes = True

class VenueResponse(BaseModel):
    id: int
    name: str
    city: str
    address: Optional[str]
    capacity: int

    class Config:
        from_attributes = True

class OrganizerResponse(BaseModel):
    id: int
    name: str
    surname: Optional[str]
    phone: str

    class Config:
        from_attributes = True

class EventResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    category: str
    status: str
    event_date: datetime
    cover_image: Optional[str]
    base_price: float
    min_price: float
    max_price: float
    venue: VenueResponse
    organizer: OrganizerResponse
    created_at: datetime

    class Config:
        from_attributes = True

class EventDetailResponse(EventResponse):
    sectors: List[SectorResponse] = []
