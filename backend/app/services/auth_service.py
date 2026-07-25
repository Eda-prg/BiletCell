from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.user import User, UserRole
from app.core.security import create_access_token, create_refresh_token, decode_token, get_password_hash
from app.core.config import settings
from app.schemas.auth import RegisterRequest, OTPVerifyRequest, LoginRequest, UserCheckRequest
from sqlalchemy import or_

def check_user_exists(db: Session, data: UserCheckRequest) -> dict:
    user = db.query(User).filter(
        or_(User.phone == data.identifier, User.email == data.identifier)
    ).first()
    return {
        "exists": user is not None,
        "phone": user.phone if user else None,
        "name": user.name if user else None,
        "role": user.role.value if user else None
    }

def register_user(db: Session, data: RegisterRequest) -> User:
    existing = db.query(User).filter(User.phone == data.phone).first()
    if existing:
        if not existing.otp_verified:
            existing.otp_code = settings.OTP_CODE
            existing.name = data.name
            existing.surname = data.surname
            existing.email = data.email
            existing.interests = data.interests
            db.commit()
            return existing
        raise HTTPException(status_code=400, detail="Bu telefon numarası zaten kayıtlı")

    user = User(
        phone=data.phone,
        name=data.name,
        surname=data.surname,
        email=data.email,
        interests=data.interests,
        role=data.role or UserRole.CUSTOMER,
        is_turkcell_subscriber=data.is_turkcell_subscriber,
        otp_code=settings.OTP_CODE,
        otp_verified=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def verify_otp(db: Session, data: OTPVerifyRequest) -> dict:
    user = db.query(User).filter(User.phone == data.phone).first()
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")

    if data.otp != settings.OTP_CODE:
        raise HTTPException(status_code=400, detail="Hatalı OTP kodu. Simülasyon kodu: 1234")

    user.otp_verified = True
    user.otp_code = None

    token_data = {"sub": str(user.id), "role": user.role.value}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    user.refresh_token = refresh_token
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "surname": user.surname,
            "phone": user.phone,
            "email": user.email,
            "role": user.role.value,
            "is_turkcell_subscriber": user.is_turkcell_subscriber
        }
    }

def login_user(db: Session, data: LoginRequest) -> dict:
    """Login with phone or email"""
    user = db.query(User).filter(
        or_(User.phone == data.identifier, User.email == data.identifier)
    ).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Hesap devre dışı")

    # If it's a customer, we usually want OTP. But user requested phone/email login.
    # We will still require OTP simulation for customer login if they are not admin/organizer.
    
    # For admin/organizer: allow direct login with password (OTP simulation)
    if user.role in [UserRole.ADMIN, UserRole.ORGANIZER]:
        if data.password and data.password != settings.OTP_CODE:
            raise HTTPException(status_code=401, detail="Hatalı şifre")
    elif not user.otp_verified:
        # If customer tries to login but not verified, they need OTP
        # In this simplified flow, we'll return a need_otp response if identifier is correct but needs verification
        return {"need_otp": True, "phone": user.phone}

    token_data = {"sub": str(user.id), "role": user.role.value}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    user.refresh_token = refresh_token
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "surname": user.surname,
            "phone": user.phone,
            "email": user.email,
            "role": user.role.value,
            "is_turkcell_subscriber": user.is_turkcell_subscriber
        }
    }

def refresh_tokens(db: Session, refresh_token: str) -> dict:
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Geçersiz refresh token")

    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user or user.refresh_token != refresh_token:
        raise HTTPException(status_code=401, detail="Geçersiz refresh token")

    token_data = {"sub": str(user.id), "role": user.role.value}
    access_token = create_access_token(token_data)
    new_refresh = create_refresh_token(token_data)
    user.refresh_token = new_refresh
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": new_refresh,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "phone": user.phone,
            "role": user.role.value,
            "is_turkcell_subscriber": user.is_turkcell_subscriber
        }
    }
