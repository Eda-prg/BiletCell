from pydantic import BaseModel, field_validator
from typing import Optional
from app.models.user import UserRole

class RegisterRequest(BaseModel):
    phone: str = "05321000004"
    name: str = "Sertab"
    surname: Optional[str] = "Erener"
    email: Optional[str] = "sertab@example.com"
    interests: Optional[str] = "Müzik, Tiyatro"
    role: Optional[UserRole] = UserRole.CUSTOMER
    is_turkcell_subscriber: Optional[bool] = True

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v):
        digits = v.replace("+", "").replace(" ", "").replace("-", "")
        if not digits.isdigit() or len(digits) < 10:
            raise ValueError("Geçerli bir telefon numarası giriniz")
        return v

class UserCheckRequest(BaseModel):
    identifier: str = "05321000004"

class OTPVerifyRequest(BaseModel):
    phone: str = "05321000004"
    otp: str = "1234"

class LoginRequest(BaseModel):
    identifier: str = "05321000004"
    password: Optional[str] = "1234"

class RefreshRequest(BaseModel):
    refresh_token: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: dict

class UserResponse(BaseModel):
    id: int
    phone: str
    name: str
    surname: Optional[str]
    email: Optional[str]
    role: str
    is_turkcell_subscriber: bool
    is_active: bool

    class Config:
        from_attributes = True

class UserUpdateRequest(BaseModel):
    name: Optional[str] = None
    surname: Optional[str] = None
    email: Optional[str] = None
    birth_date: Optional[str] = None
    interests: Optional[str] = None
