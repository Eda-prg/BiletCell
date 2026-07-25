from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_
from datetime import datetime, timezone
from typing import Optional, List
from app.models.event import Event, EventSector, EventCategory, EventStatus
from app.models.venue import Venue
from app.models.sector import Sector
from app.models.seat import Seat, SeatLock
from app.models.order import Ticket, TicketStatus
from app.schemas.event import EventCreate, EventUpdate

def get_events(
    db: Session,
    category: Optional[str] = None,
    city: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 20
) -> List[Event]:
    query = db.query(Event).join(Venue).options(
        joinedload(Event.venue),
        joinedload(Event.organizer),
        joinedload(Event.event_sectors).joinedload(EventSector.sector)
    ).filter(Event.status != EventStatus.CANCELLED)

    if category:
        try:
            cat = EventCategory(category.upper())
            query = query.filter(Event.category == cat)
        except ValueError:
            pass
    if city:
        query = query.filter(Venue.city.ilike(f"%{city}%"))
    if date_from:
        query = query.filter(Event.event_date >= date_from)
    if date_to:
        query = query.filter(Event.event_date <= date_to)
    if min_price is not None:
        query = query.filter(Event.min_price >= min_price)
    if max_price is not None:
        query = query.filter(Event.max_price <= max_price)
    if search:
        query = query.filter(Event.title.ilike(f"%{search}%"))

    return query.order_by(Event.event_date.asc()).offset(skip).limit(limit).all()

def get_event_by_id(db: Session, event_id: int) -> Event:
    event = db.query(Event).options(
        joinedload(Event.venue),
        joinedload(Event.organizer),
        joinedload(Event.event_sectors).joinedload(EventSector.sector)
    ).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Etkinlik bulunamadı")
    return event

def create_event(db: Session, data: EventCreate, organizer_id: int) -> Event:
    venue = db.query(Venue).filter(Venue.id == data.venue_id).first()
    if not venue:
        raise HTTPException(status_code=404, detail="Mekan bulunamadı")

    prices = [s.price for s in data.sectors] if data.sectors else [data.base_price]
    event = Event(
        title=data.title,
        description=data.description,
        category=data.category,
        venue_id=data.venue_id,
        organizer_id=organizer_id,
        event_date=data.event_date,
        cover_image=data.cover_image,
        base_price=data.base_price,
        min_price=min(prices) if prices else data.base_price,
        max_price=max(prices) if prices else data.base_price,
        status=EventStatus.ON_SALE,
    )
    db.add(event)
    db.flush()

    # If no sectors are provided, use all sectors of the venue with base_price
    if not data.sectors:
        venue_sectors = db.query(Sector).filter(Sector.venue_id == data.venue_id).all()
        for vs in venue_sectors:
            es = EventSector(event_id=event.id, sector_id=vs.id, price=data.base_price)
            db.add(es)
    else:
        for s in data.sectors:
            es = EventSector(event_id=event.id, sector_id=s.sector_id, price=s.price)
            db.add(es)

    db.commit()

    # Reload with all relationships eagerly to avoid lazy-load errors during serialization
    event = db.query(Event).options(
        joinedload(Event.venue),
        joinedload(Event.organizer),
        joinedload(Event.event_sectors).joinedload(EventSector.sector)
    ).filter(Event.id == event.id).first()
    return event

def get_event_seats(db: Session, event_id: int) -> list:
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Etkinlik bulunamadı")

    now = datetime.now(timezone.utc)

    # Get all sectors for this event
    event_sectors = db.query(EventSector).options(
        joinedload(EventSector.sector).joinedload(Sector.seats)
    ).filter(EventSector.event_id == event_id).all()

    # Get sold seat_ids
    sold_seat_ids = {
        t.seat_id for t in db.query(Ticket).filter(
            Ticket.event_id == event_id,
            Ticket.status != TicketStatus.CANCELLED
        ).all()
    }

    # Get locked seat_ids
    locked_locks = db.query(SeatLock).filter(
        SeatLock.event_id == event_id,
        SeatLock.locked_until > now
    ).all()
    locked_seat_ids = {lock.seat_id for lock in locked_locks}

    result = []
    for es in event_sectors:
        sector = es.sector
        for seat in sector.seats:
            if not seat.is_active:
                continue
            if seat.id in sold_seat_ids:
                status = "SOLD"
            elif seat.id in locked_seat_ids:
                status = "LOCKED"
            else:
                status = "AVAILABLE"

            result.append({
                "id": seat.id,
                "label": seat.label,
                "row_number": seat.row_number,
                "seat_number": seat.seat_number,
                "sector_id": sector.id,
                "sector_name": sector.name,
                "sector_type": sector.sector_type.value,
                "color_code": sector.color_code,
                "status": status,
                "price": es.price,
            })

    return result
