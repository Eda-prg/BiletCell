from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload
from datetime import datetime, timezone, timedelta
from typing import List
from app.models.seat import Seat, SeatLock
from app.models.order import Order, Ticket, Payment, OrderStatus, TicketStatus, PaymentStatus
from app.models.event import Event, EventSector, EventStatus
from app.models.user import User
from app.utils.qr_generator import generate_qr_code
import uuid

LOCK_MINUTES = 5
MAX_TICKETS = 4
TURKCELL_DISCOUNT = 0.10

def lock_seats(db: Session, event_id: int, seat_ids: List[int], user_id: int) -> dict:
    # Check already purchased tickets for this event
    existing_tickets = db.query(Ticket).join(Order).filter(
        Order.user_id == user_id,
        Ticket.event_id == event_id,
        Ticket.status != TicketStatus.CANCELLED
    ).count()

    if existing_tickets + len(seat_ids) > MAX_TICKETS:
        raise HTTPException(
            status_code=400, 
            detail=f"Bir etkinlik için en fazla {MAX_TICKETS} bilet alabilirsiniz. (Önceki biletleriniz: {existing_tickets})"
        )
    
    if len(seat_ids) == 0:
        raise HTTPException(status_code=400, detail="En az 1 koltuk seçmelisiniz")

    event = db.query(Event).filter(Event.id == event_id).first()
    if not event or event.status == EventStatus.CANCELLED:
        raise HTTPException(status_code=404, detail="Etkinlik bulunamadı")

    now = datetime.now(timezone.utc)
    locked_until = now + timedelta(minutes=LOCK_MINUTES)

    # Clean expired locks first
    db.query(SeatLock).filter(SeatLock.locked_until <= now).delete()
    db.flush()

    locked_results = []
    for seat_id in seat_ids:
        seat = db.query(Seat).filter(Seat.id == seat_id).first()
        if not seat:
            raise HTTPException(status_code=404, detail=f"Koltuk {seat_id} bulunamadı")

        sold = db.query(Ticket).filter(
            Ticket.seat_id == seat_id,
            Ticket.event_id == event_id,
            Ticket.status != TicketStatus.CANCELLED
        ).first()
        if sold:
            raise HTTPException(status_code=409, detail=f"Koltuk {seat.label} zaten satılmış")

        # Check if locked by someone else
        existing_lock = db.query(SeatLock).filter(
            SeatLock.seat_id == seat_id,
            SeatLock.event_id == event_id,
            SeatLock.locked_until > now,
            SeatLock.user_id != user_id
        ).first()
        if existing_lock:
            raise HTTPException(status_code=409, detail=f"Koltuk {seat.label} başka bir kullanıcı tarafından seçilmiş")

        # Remove existing lock by this user
        db.query(SeatLock).filter(
            SeatLock.seat_id == seat_id,
            SeatLock.event_id == event_id,
            SeatLock.user_id == user_id
        ).delete()

        lock = SeatLock(
            seat_id=seat_id,
            event_id=event_id,
            user_id=user_id,
            locked_until=locked_until
        )
        db.add(lock)
        locked_results.append(seat_id)

    db.commit()
    return {
        "locked_seats": locked_results,
        "locked_until": locked_until.isoformat(),
        "message": f"{len(locked_results)} koltuk 5 dakika için kilitlendi"
    }

def create_order(db: Session, event_id: int, seat_ids: List[int], user: User) -> Order:
    existing_tickets = db.query(Ticket).join(Order).filter(
        Order.user_id == user.id,
        Ticket.event_id == event_id,
        Ticket.status != TicketStatus.CANCELLED
    ).count()

    if existing_tickets + len(seat_ids) > MAX_TICKETS:
        raise HTTPException(status_code=400, detail=f"Toplam bilet sınırını ({MAX_TICKETS}) aşıyorsunuz.")

    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Etkinlik bulunamadı")

    now = datetime.now(timezone.utc).replace(tzinfo=None) # Normalize to naive

    # Calculate total + discount
    total = 0.0
    seat_prices = {}
    for seat_id in seat_ids:
        seat = db.query(Seat).filter(Seat.id == seat_id).first()
        if not seat:
            raise HTTPException(status_code=404, detail=f"Koltuk {seat_id} bulunamadı")

        # Verify lock
        lock = db.query(SeatLock).filter(
            SeatLock.seat_id == seat_id,
            SeatLock.event_id == event_id,
            SeatLock.user_id == user.id,
            SeatLock.locked_until > now
        ).first()
        if not lock:
            raise HTTPException(status_code=409, detail=f"Koltuk {seat.label} için kilitleme süresi dolmuş. Lütfen tekrar seçin")

        # Get price
        es = db.query(EventSector).filter(
            EventSector.event_id == event_id,
            EventSector.sector_id == seat.sector_id
        ).first()
        price = es.price if es else event.base_price
        seat_prices[seat_id] = price
        total += price

    discount = total * TURKCELL_DISCOUNT if user.is_turkcell_subscriber else 0.0
    final = total - discount

    order = Order(
        user_id=user.id,
        event_id=event_id,
        total_amount=total,
        discount_amount=discount,
        final_amount=final,
        status=OrderStatus.PENDING,
    )
    db.add(order)
    db.commit()
    db.refresh(order)

    return order, seat_prices

def complete_order(db: Session, order: Order, seat_ids: List[int], seat_prices: dict, transaction_id: str) -> Order:
    event_id = order.event_id

    # Create tickets
    for seat_id in seat_ids:
        qr_code, qr_b64 = generate_qr_code(f"ORDER:{order.id}:SEAT:{seat_id}")
        ticket = Ticket(
            order_id=order.id,
            seat_id=seat_id,
            event_id=event_id,
            qr_code=qr_code,
            qr_image_base64=qr_b64,
            status=TicketStatus.ACTIVE,
            price=seat_prices[seat_id]
        )
        db.add(ticket)

        # Remove lock
        db.query(SeatLock).filter(
            SeatLock.seat_id == seat_id,
            SeatLock.event_id == event_id
        ).delete()

    order.status = OrderStatus.COMPLETED
    order.payment_transaction_id = transaction_id
    db.commit()
    db.refresh(order)
    return order

def get_user_orders(db: Session, user_id: int) -> List[dict]:
    orders = db.query(Order).options(
        joinedload(Order.event).joinedload(Event.venue),
        joinedload(Order.tickets).joinedload(Ticket.seat).joinedload(Seat.sector)
    ).filter(Order.user_id == user_id).order_by(Order.created_at.desc()).all()

    result = []
    for order in orders:
        tickets_data = []
        for t in order.tickets:
            tickets_data.append({
                "id": t.id,
                "qr_code": t.qr_code,
                "qr_image_base64": t.qr_image_base64,
                "status": t.status.value,
                "price": t.price,
                "seat_label": t.seat.label if t.seat else "",
                "sector_name": t.seat.sector.name if t.seat and t.seat.sector else "",
            })
        result.append({
            "id": order.id,
            "event_id": order.event_id,
            "event_title": order.event.title if order.event else "",
            "event_date": order.event.event_date.isoformat() if order.event else "",
            "venue_name": order.event.venue.name if order.event and order.event.venue else "",
            "venue_city": order.event.venue.city if order.event and order.event.venue else "",
            "total_amount": order.total_amount,
            "discount_amount": order.discount_amount,
            "final_amount": order.final_amount,
            "status": order.status.value,
            "payment_transaction_id": order.payment_transaction_id,
            "tickets": tickets_data,
            "created_at": order.created_at.isoformat(),
        })
    return result

def cancel_order(db: Session, order_id: int, user_id: int) -> dict:
    order = db.query(Order).options(
        joinedload(Order.event),
        joinedload(Order.tickets)
    ).filter(Order.id == order_id, Order.user_id == user_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Sipariş bulunamadı")
    if order.status == OrderStatus.CANCELLED:
        raise HTTPException(status_code=400, detail="Sipariş zaten iptal edilmiş")

    # Check 24hr rule
    event_date = order.event.event_date
    if event_date.tzinfo is not None:
        event_date = event_date.replace(tzinfo=None)
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    if (event_date - now).total_seconds() < 86400:
        raise HTTPException(status_code=400, detail="Etkinliğe 24 saatten az kaldığı için iptal yapılamaz")

    for ticket in order.tickets:
        ticket.status = TicketStatus.CANCELLED
    order.status = OrderStatus.CANCELLED
    db.commit()
    return {"message": "Sipariş başarıyla iptal edildi"}

def verify_ticket(db: Session, qr_code: str) -> dict:
    ticket = db.query(Ticket).options(
        joinedload(Ticket.order).joinedload(Order.user),
        joinedload(Ticket.event),
        joinedload(Ticket.seat).joinedload(Seat.sector)
    ).filter(Ticket.qr_code == qr_code).first()

    if not ticket:
        return {"valid": False, "message": "Geçersiz QR kod"}
    if ticket.status == TicketStatus.CANCELLED:
        return {"valid": False, "message": "Bu bilet iptal edilmiş"}
    if ticket.status == TicketStatus.USED:
        return {"valid": False, "message": "Bu bilet daha önce kullanılmış"}

    ticket.status = TicketStatus.USED
    db.commit()

    return {
        "valid": True,
        "message": "Bilet doğrulandı! Giriş yapabilirsiniz.",
        "ticket_id": ticket.id,
        "event_title": ticket.event.title if ticket.event else "",
        "seat_label": ticket.seat.label if ticket.seat else "",
        "sector_name": ticket.seat.sector.name if ticket.seat and ticket.seat.sector else "",
        "holder_name": f"{ticket.order.user.name} {ticket.order.user.surname or ''}".strip() if ticket.order and ticket.order.user else ""
    }
