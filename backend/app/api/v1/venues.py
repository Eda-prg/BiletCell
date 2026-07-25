from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User, UserRole
from app.models.venue import Venue
from app.models.sector import Sector

router = APIRouter(prefix="/venues", tags=["Venues"])

@router.get("", summary="Tüm mekanlar")
def list_venues(db: Session = Depends(get_db)):
    venues = db.query(Venue).all()
    return {
        "success": True,
        "data": [{
            "id": v.id,
            "name": v.name,
            "city": v.city,
            "address": v.address,
            "capacity": v.capacity,
            "image_url": v.image_url,
        } for v in venues]
    }

@router.get("/{venue_id}/sectors", summary="Mekan sektörleri")
def get_venue_sectors(venue_id: int, db: Session = Depends(get_db)):
    sectors = db.query(Sector).filter(Sector.venue_id == venue_id).all()
    return {
        "success": True,
        "data": [{
            "id": s.id,
            "name": s.name,
            "sector_type": s.sector_type.value,
            "color_code": s.color_code,
            "row_count": s.row_count,
            "seat_per_row": s.seat_per_row,
        } for s in sectors]
    }
