from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.schemas.order import SeatLockRequest, OrderCreate, PaymentRequest
from app.services import order_service, payment_service
from app.models.user import User, UserRole

router = APIRouter(tags=["Tickets & Orders"])

# ─── Seat Locking ───────────────────────────────────────────────────────────────

@router.post("/seats/lock", summary="Koltukları geçici kilitle (5 dakika)")
def lock_seats(
    data: SeatLockRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = order_service.lock_seats(db, data.event_id, data.seat_ids, current_user.id)
    return {"success": True, "data": result}

@router.delete("/seats/unlock", summary="Koltuk kilidini kaldır")
def unlock_seats(
    data: SeatLockRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from app.models.seat import SeatLock
    db.query(SeatLock).filter(
        SeatLock.seat_id.in_(data.seat_ids),
        SeatLock.event_id == data.event_id,
        SeatLock.user_id == current_user.id
    ).delete(synchronize_session=False)
    db.commit()
    return {"success": True, "message": "Koltuklar serbest bırakıldı"}

# ─── Orders ─────────────────────────────────────────────────────────────────────

@router.post("/orders", summary="Sipariş oluştur (ödeme öncesi)")
def create_order(
    data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order, seat_prices = order_service.create_order(db, data.event_id, data.seat_ids, current_user)
    return {
        "success": True,
        "data": {
            "order_id": order.id,
            "total_amount": order.total_amount,
            "discount_amount": order.discount_amount,
            "final_amount": order.final_amount,
            "is_turkcell_discount": current_user.is_turkcell_subscriber,
            "seat_prices": seat_prices
        }
    }

@router.get("/orders/me", summary="Biletlerim / Sipariş geçmişim")
def my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    orders = order_service.get_user_orders(db, current_user.id)
    return {"success": True, "data": orders}

@router.delete("/orders/{order_id}", summary="Sipariş iptali (etkinlik 24 saat öncesi)")
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = order_service.cancel_order(db, order_id, current_user.id)
    return {"success": True, **result}

# ─── Payments ───────────────────────────────────────────────────────────────────

@router.post("/payments/process", summary="Paycell ödeme simülasyonu")
def process_payment(
    data: PaymentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    pay_result = payment_service.process_payment(db, data, current_user.id)
    
    # Get the order and complete it
    from app.models.order import Order
    from app.models.seat import SeatLock
    from datetime import datetime, timezone

    order = db.query(Order).filter(Order.id == data.order_id).first()
    
    # Get all locked seats for this order's event by this user
    # Ensure naive datetime for DB comparison to avoid TypeError
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    
    locks = db.query(SeatLock).filter(
        SeatLock.event_id == order.event_id,
        SeatLock.user_id == current_user.id,
        SeatLock.locked_until > now
    ).all()
    
    seat_ids = [lock.seat_id for lock in locks]
    
    if not seat_ids:
        # This is likely why it fails if user waits too long
        raise HTTPException(
            status_code=409, 
            detail="Koltuk kilit süreniz dolmuş. Lütfen etkinlik sayfasına gidip koltukları tekrar seçin."
        )
    
    # Get seat prices
    from app.models.seat import Seat
    from app.models.event import EventSector
    seat_prices = {}
    for seat_id in seat_ids:
        seat = db.query(Seat).filter(Seat.id == seat_id).first()
        es = db.query(EventSector).filter(
            EventSector.event_id == order.event_id,
            EventSector.sector_id == seat.sector_id
        ).first()
        seat_prices[seat_id] = es.price if es else order.final_amount / max(len(seat_ids), 1)

    try:
        completed = order_service.complete_order(db, order, seat_ids, seat_prices, pay_result["transaction_id"])
    except Exception as e:
        # Log error or handle
        raise HTTPException(status_code=500, detail=f"Sipariş tamamlanırken teknik bir hata oluştu: {str(e)}")

    return {
        "success": True,
        "transaction_id": pay_result["transaction_id"],
        "amount": pay_result["amount"],
        "masked_card": pay_result["masked_card"],
        "order_id": completed.id,
        "message": "Ödeme başarılı! Biletleriniz oluşturuldu."
    }

# ─── Ticket Verification ────────────────────────────────────────────────────────

@router.post("/tickets/verify", summary="QR kod doğrulama (organizatör girişte kullanır)")
def verify_ticket_by_qr(
    payload: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ORGANIZER.value, UserRole.ADMIN.value))
):
    qr_code = payload.get("qr_code")
    if not qr_code:
        raise HTTPException(status_code=400, detail="QR kod gerekli")
    return order_service.verify_ticket(db, qr_code)

@router.get("/tickets/{ticket_id}", summary="Bilet detayı")
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from app.models.order import Ticket, Order
    from sqlalchemy.orm import joinedload
    ticket = db.query(Ticket).options(
        joinedload(Ticket.order),
        joinedload(Ticket.seat),
        joinedload(Ticket.event)
    ).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Bilet bulunamadı")
    if ticket.order.user_id != current_user.id and current_user.role.value not in ["ORGANIZER", "ADMIN"]:
        raise HTTPException(status_code=403, detail="Bu bilete erişim yetkiniz yok")
    return {
        "success": True,
        "data": {
            "id": ticket.id,
            "qr_code": ticket.qr_code,
            "qr_image_base64": ticket.qr_image_base64,
            "status": ticket.status.value,
            "price": ticket.price,
            "seat_label": ticket.seat.label if ticket.seat else "",
            "event_title": ticket.event.title if ticket.event else "",
            "event_date": ticket.event.event_date.isoformat() if ticket.event else "",
        }
    }
