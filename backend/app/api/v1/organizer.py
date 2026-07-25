from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from app.core.database import get_db
from app.core.security import require_role
from app.models.user import User, UserRole
from app.models.event import Event
from app.models.order import Order, OrderStatus, Ticket, TicketStatus
from app.models.seat import Seat

router = APIRouter(prefix="/organizer", tags=["Organizer"])

@router.get("/events", summary="Organizatörün etkinlikleri")
def my_events(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ORGANIZER.value, UserRole.ADMIN.value))
):
    events = db.query(Event).options(
        joinedload(Event.venue)
    ).filter(Event.organizer_id == current_user.id).all()
    return {
        "success": True,
        "data": [{
            "id": e.id,
            "title": e.title,
            "category": e.category.value,
            "status": e.status.value,
            "event_date": e.event_date.isoformat(),
            "venue_name": e.venue.name if e.venue else "",
            "venue_city": e.venue.city if e.venue else "",
        } for e in events]
    }

@router.get("/events/{event_id}/analytics", summary="Etkinlik satış analitiği")
def event_analytics(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ORGANIZER.value, UserRole.ADMIN.value))
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Etkinlik bulunamadı")

    total_orders = db.query(Order).filter(
        Order.event_id == event_id,
        Order.status == OrderStatus.COMPLETED
    ).count()

    total_revenue = db.query(func.sum(Order.final_amount)).filter(
        Order.event_id == event_id,
        Order.status == OrderStatus.COMPLETED
    ).scalar() or 0

    total_tickets = db.query(Ticket).filter(
        Ticket.event_id == event_id,
        Ticket.status != TicketStatus.CANCELLED
    ).count()

    used_tickets = db.query(Ticket).filter(
        Ticket.event_id == event_id,
        Ticket.status == TicketStatus.USED
    ).count()

    # Total seats
    from app.models.event import EventSector
    from app.models.sector import Sector
    event_sectors = db.query(EventSector).filter(EventSector.event_id == event_id).all()
    total_seats = sum(
        db.query(Seat).filter(Seat.sector_id == es.sector_id).count()
        for es in event_sectors
    )

    occupancy = round((total_tickets / total_seats * 100), 1) if total_seats > 0 else 0

    # Sales by day (last 7 days)
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    seven_days_ago = now - timedelta(days=7)
    
    # Simple list of dates for the graph
    graph_data = []
    for i in range(7):
        d = (now - timedelta(days=6-i)).date()
        # Count COMPLETED orders for this day
        count = db.query(Order).filter(
            Order.event_id == event_id,
            Order.status == OrderStatus.COMPLETED,
            func.date(Order.created_at) == d
        ).count()
        graph_data.append({"date": d.isoformat(), "count": count})

    return {
        "success": True,
        "data": {
            "event_id": event_id,
            "event_title": event.title,
            "total_orders": total_orders,
            "total_revenue": round(float(total_revenue), 2),
            "total_tickets_sold": total_tickets,
            "tickets_used": used_tickets,
            "total_seats": total_seats,
            "occupancy_rate": occupancy,
            "graph": graph_data,
            "avg_ticket_price": round(float(total_revenue / max(total_tickets, 1)), 2),
            "interest_count": len(event.interests) if hasattr(event, "interests") else 0
        }
    }

def get_current_user_any(current_user: User = Depends(require_role(UserRole.ORGANIZER.value, UserRole.ADMIN.value))):
    return current_user
