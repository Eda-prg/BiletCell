from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.order import Order, Payment, PaymentStatus, OrderStatus
from app.schemas.order import PaymentRequest
import uuid

def process_payment(db: Session, data: PaymentRequest, user_id: int) -> dict:
    order = db.query(Order).filter(Order.id == data.order_id, Order.user_id == user_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Sipariş bulunamadı")
    if order.status != OrderStatus.PENDING:
        raise HTTPException(status_code=400, detail="Bu sipariş zaten işlenmiş")

    clean_card = data.card_number.replace(" ", "").replace("-", "")
    last4 = clean_card[-4:] if len(clean_card) >= 4 else "0000"
    masked = f"**** **** **** {last4}"
    transaction_id = str(uuid.uuid4())

    # Paycell simulation logic
    if clean_card.startswith("4242"):
        success = True
        reason = None
    elif clean_card.startswith("4000"):
        success = False
        reason = "Kart reddedildi (simülasyon)"
    else:
        # Any other: check luhn-like (just use last digit parity for fun)
        success = int(clean_card[-1]) % 2 == 0
        reason = None if success else "Kart doğrulama başarısız"

    payment = Payment(
        order_id=order.id,
        card_last4=last4,
        card_number_masked=masked,
        amount=order.final_amount,
        status=PaymentStatus.SUCCESS if success else PaymentStatus.FAILED,
        transaction_id=transaction_id if success else None,
        failure_reason=reason
    )
    db.add(payment)

    if not success:
        db.commit()
        raise HTTPException(status_code=402, detail=reason or "Ödeme başarısız")

    db.commit()
    return {"success": True, "transaction_id": transaction_id, "amount": order.final_amount, "masked_card": masked}
