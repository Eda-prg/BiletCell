from app.core.database import Base
from sqlalchemy import Column, Integer, String, Enum, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import enum

class UserRole(str, enum.Enum):
    CUSTOMER = "CUSTOMER"
    ORGANIZER = "ORGANIZER"
    ADMIN = "ADMIN"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    surname = Column(String(100), nullable=True)
    email = Column(String(150), unique=True, nullable=True)
    birth_date = Column(String(20), nullable=True)
    interests = Column(Text, nullable=True)
    role = Column(Enum(UserRole), default=UserRole.CUSTOMER, nullable=False)
    is_turkcell_subscriber = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    hashed_password = Column(String(255), nullable=True)
    otp_code = Column(String(10), nullable=True)
    otp_verified = Column(Boolean, default=False)
    refresh_token = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    events = relationship("Event", back_populates="organizer", foreign_keys="Event.organizer_id")
    orders = relationship("Order", back_populates="user")
