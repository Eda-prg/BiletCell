from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.core.security import require_role
from app.models.user import User, UserRole
from app.models.event import Event, EventStatus
from app.models.order import Order, OrderStatus, Ticket
from app.models.venue import Venue

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/stats", summary="Platform istatistikleri")
def get_stats(
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN.value))
):
    total_users = db.query(User).count()
    total_events = db.query(Event).count()
    total_orders = db.query(Order).filter(Order.status == OrderStatus.COMPLETED).count()
    total_revenue = db.query(func.sum(Order.final_amount)).filter(Order.status == OrderStatus.COMPLETED).scalar() or 0
    total_tickets = db.query(Ticket).count()

    return {
        "success": True,
        "data": {
            "total_users": total_users,
            "total_events": total_events,
            "completed_orders": total_orders,
            "total_revenue": round(float(total_revenue), 2),
            "total_tickets": total_tickets,
        }
    }

@router.get("/users", summary="Tüm kullanıcıları listele")
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN.value))
):
    users = db.query(User).all()
    return {
        "success": True,
        "data": [{
            "id": u.id,
            "phone": u.phone,
            "name": u.name,
            "surname": u.surname,
            "email": u.email,
            "role": u.role.value,
            "is_turkcell_subscriber": u.is_turkcell_subscriber,
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat() if u.created_at else None,
        } for u in users]
    }

@router.put("/users/{user_id}/role", summary="Kullanıcı rolü güncelle")
def update_user_role(
    user_id: int,
    payload: dict,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN.value))
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    role = payload.get("role")
    try:
        user.role = UserRole(role)
    except ValueError:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Geçersiz rol")
    db.commit()
    return {"success": True, "message": f"Kullanıcı rolü {role} olarak güncellendi"}

@router.put("/users/{user_id}/toggle", summary="Kullanıcı aktif/pasif yap")
def toggle_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN.value))
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    user.is_active = not user.is_active
    db.commit()
    return {"success": True, "is_active": user.is_active}

@router.get("/events", summary="Tüm etkinlikleri listele (admin)")
def list_all_events(
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN.value))
):
    events = db.query(Event).all()
    return {
        "success": True,
        "data": [{
            "id": e.id,
            "title": e.title,
            "category": e.category.value,
            "status": e.status.value,
            "event_date": e.event_date.isoformat(),
            "organizer_id": e.organizer_id,
        } for e in events]
    }

@router.delete("/events/{event_id}", summary="Etkinlik sil (admin)")
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN.value))
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Etkinlik bulunamadı")
    event.status = EventStatus.CANCELLED
    db.commit()
    return {"success": True, "message": "Etkinlik iptal edildi"}
