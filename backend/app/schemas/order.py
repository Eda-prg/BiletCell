from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class SeatLockRequest(BaseModel):
    event_id: int = 1
    seat_ids: List[int] = [1, 2]

class SeatStatusResponse(BaseModel):
    id: int
    label: str
    row_number: int
    seat_number: int
    sector_id: int
    sector_name: str
    sector_type: str
    color_code: str
    status: str  # AVAILABLE, LOCKED, SOLD
    price: float

class PaymentRequest(BaseModel):
    order_id: int = 1
    card_number: str = "4242 4242 4242 4242"
    card_holder: str = "TARKAN TEVETOGLU"
    expiry_month: str = "12"
    expiry_year: str = "28"
    cvv: str = "123"

class OrderCreate(BaseModel):
    event_id: int = 1
    seat_ids: List[int] = [1, 2]

class TicketResponse(BaseModel):
    id: int
    qr_code: str
    qr_image_base64: Optional[str]
    status: str
    price: float
    seat_label: str
    sector_name: str

    class Config:
        from_attributes = True

class OrderResponse(BaseModel):
    id: int
    event_id: int
    event_title: str
    event_date: datetime
    total_amount: float
    discount_amount: float
    final_amount: float
    status: str
    payment_transaction_id: Optional[str]
    tickets: List[TicketResponse]
    created_at: datetime

    class Config:
        from_attributes = True

class QRVerifyResponse(BaseModel):
    valid: bool
    message: str
    ticket_id: Optional[int] = None
    event_title: Optional[str] = None
    seat_label: Optional[str] = None
    holder_name: Optional[str] = None
