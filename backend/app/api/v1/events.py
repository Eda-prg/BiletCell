from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.core.security import get_current_user, require_role, get_current_user_optional
from app.schemas.event import EventCreate, EventUpdate
from app.services import event_service
from app.models.user import User, UserRole

router = APIRouter(prefix="/events", tags=["Events"])

@router.get("", summary="Etkinlikleri listele ve filtrele")
def list_events(
    category: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    search: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    events = event_service.get_events(db, category, city, date_from, date_to, min_price, max_price, search, skip, limit)
    return {
        "success": True,
        "data": [_serialize_event(e, db=db, current_user=current_user) for e in events],
        "total": len(events)
    }

@router.get("/{event_id}", summary="Etkinlik detayı")
def get_event(
    event_id: int, 
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    event = event_service.get_event_by_id(db, event_id)
    return {"success": True, "data": _serialize_event_detail(event, db=db, current_user=current_user)}

@router.post("", summary="Etkinlik oluştur (Organizatör/Admin)")
def create_event(
    data: EventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ORGANIZER.value, UserRole.ADMIN.value))
):
    event = event_service.create_event(db, data, current_user.id)
    return {"success": True, "data": _serialize_event(event), "message": "Etkinlik oluşturuldu"}

@router.put("/{event_id}", summary="Etkinlik güncelle (Organizatör/Admin)")
def update_event(
    event_id: int,
    data: EventUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ORGANIZER.value, UserRole.ADMIN.value))
):
    event = event_service.get_event_by_id(db, event_id)
    if current_user.role.value == UserRole.ORGANIZER.value and event.organizer_id != current_user.id:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Bu etkinliği düzenleme yetkiniz yok")
    if data.title: event.title = data.title
    if data.description: event.description = data.description
    if data.category: event.category = data.category
    if data.event_date: event.event_date = data.event_date
    if data.status: event.status = data.status
    if data.cover_image: event.cover_image = data.cover_image
    db.commit()
    db.refresh(event)
    return {"success": True, "data": _serialize_event(event), "message": "Etkinlik güncellendi"}

@router.get("/{event_id}/seats", summary="Etkinlik koltuk haritası")
def get_event_seats(event_id: int, db: Session = Depends(get_db)):
    seats = event_service.get_event_seats(db, event_id)
    return {"success": True, "data": seats}

@router.post("/{event_id}/interest", summary="Etkinliğe ilgi göster/kaldır")
def toggle_interest(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from app.models.event import EventInterest
    existing = db.query(EventInterest).filter(
        EventInterest.event_id == event_id,
        EventInterest.user_id == current_user.id
    ).first()

    if existing:
        db.delete(existing)
        db.commit()
        return {"success": True, "interested": False, "message": "İlgi kaldırıldı"}
    else:
        new_interest = EventInterest(event_id=event_id, user_id=current_user.id)
        db.add(new_interest)
        db.commit()
        return {"success": True, "interested": True, "message": "İlgi gösterildi"}

def _serialize_event(event, db: Session = None, current_user: User = None) -> dict:
    from app.models.event import EventInterest
    total_interests = len(event.interests) if hasattr(event, "interests") else 0
    
    is_interested = False
    if db and current_user:
        is_interested = db.query(EventInterest).filter(
            EventInterest.event_id == event.id,
            EventInterest.user_id == current_user.id
        ).first() is not None

    return {
        "id": event.id,
        "title": event.title,
        "description": event.description,
        "category": event.category.value if event.category else None,
        "status": event.status.value if event.status else None,
        "event_date": event.event_date.isoformat() if event.event_date else None,
        "cover_image": event.cover_image,
        "base_price": event.base_price,
        "min_price": event.min_price,
        "max_price": event.max_price,
        "total_interests": total_interests,
        "is_interested": is_interested,
        "venue": {
            "id": event.venue.id,
            "name": event.venue.name,
            "city": event.venue.city,
            "address": event.venue.address,
        } if event.venue else None,
        "organizer": {
            "id": event.organizer.id,
            "name": event.organizer.name,
            "surname": event.organizer.surname,
        } if event.organizer else None,
        "created_at": event.created_at.isoformat() if event.created_at else None,
    }

def _serialize_event_detail(event, db: Session = None, current_user: User = None) -> dict:
    data = _serialize_event(event, db, current_user)
    data["sectors"] = []
    for es in event.event_sectors:
        data["sectors"].append({
            "id": es.sector.id,
            "name": es.sector.name,
            "sector_type": es.sector.sector_type.value,
            "color_code": es.sector.color_code,
            "row_count": es.sector.row_count,
            "seat_per_row": es.sector.seat_per_row,
            "price": es.price,
        })
    return data
