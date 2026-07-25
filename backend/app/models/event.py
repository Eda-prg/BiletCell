from app.core.database import Base
from sqlalchemy import Column, Integer, String, ForeignKey, Enum, DateTime, Float, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import enum

class EventCategory(str, enum.Enum):
    CONCERT = "CONCERT"
    THEATRE = "THEATRE"
    SPORTS = "SPORTS"
    CONFERENCE = "CONFERENCE"
    FESTIVAL = "FESTIVAL"
    STANDUP = "STANDUP"
    OTHER = "OTHER"

class EventStatus(str, enum.Enum):
    UPCOMING = "UPCOMING"
    ON_SALE = "ON_SALE"
    SOLD_OUT = "SOLD_OUT"
    DONE = "DONE"
    CANCELLED = "CANCELLED"

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(Enum(EventCategory), nullable=False)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=False)
    organizer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    event_date = Column(DateTime, nullable=False)
    status = Column(Enum(EventStatus), default=EventStatus.UPCOMING)
    cover_image = Column(String(500), nullable=True)
    base_price = Column(Float, default=0.0)
    min_price = Column(Float, default=0.0)
    max_price = Column(Float, default=0.0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    venue = relationship("Venue", back_populates="events")
    organizer = relationship("User", back_populates="events", foreign_keys=[organizer_id])
    event_sectors = relationship("EventSector", back_populates="event")
    tickets = relationship("Ticket", back_populates="event")
    orders = relationship("Order", back_populates="event")
    seat_locks = relationship("SeatLock", back_populates="event")
    interests = relationship("EventInterest", back_populates="event")


class EventInterest(Base):
    __tablename__ = "event_interests"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    event = relationship("Event", back_populates="interests")


class EventSector(Base):
    __tablename__ = "event_sectors"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    sector_id = Column(Integer, ForeignKey("sectors.id"), nullable=False)
    price = Column(Float, nullable=False)

    event = relationship("Event", back_populates="event_sectors")
    sector = relationship("Sector", back_populates="event_sectors")
