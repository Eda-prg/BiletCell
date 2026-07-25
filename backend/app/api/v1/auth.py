from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.auth import (
    RegisterRequest, OTPVerifyRequest, LoginRequest, 
    RefreshRequest, UserUpdateRequest, UserCheckRequest
)
from app.services import auth_service
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/check-user", summary="Kullanıcının kayıtlı olup olmadığını kontrol et")
def check_user(data: UserCheckRequest, db: Session = Depends(get_db)):
    return auth_service.check_user_exists(db, data)

@router.post("/register", summary="GSM numarası ile kayıt")
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    user = auth_service.register_user(db, data)
    return {
        "success": True,
        "message": f"OTP kodu {user.phone} numarasına gönderildi. Simülasyon kodu: 1234",
        "phone": user.phone
    }

@router.post("/verify-otp", summary="OTP doğrulama ve JWT token alma")
def verify_otp(data: OTPVerifyRequest, db: Session = Depends(get_db)):
    return auth_service.verify_otp(db, data)

@router.post("/login", summary="Admin/Organizatör direkt giriş")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    return auth_service.login_user(db, data)

@router.post("/refresh", summary="Token yenileme")
def refresh(data: RefreshRequest, db: Session = Depends(get_db)):
    return auth_service.refresh_tokens(db, data.refresh_token)

@router.get("/me", summary="Mevcut kullanıcı bilgileri")
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "phone": current_user.phone,
        "name": current_user.name,
        "surname": current_user.surname,
        "email": current_user.email,
        "birth_date": current_user.birth_date,
        "interests": current_user.interests,
        "role": current_user.role.value,
        "is_turkcell_subscriber": current_user.is_turkcell_subscriber,
        "is_active": current_user.is_active,
    }

@router.put("/me", summary="Profil güncelleme")
def update_me(data: UserUpdateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if data.name: current_user.name = data.name
    if data.surname: current_user.surname = data.surname
    if data.email: current_user.email = data.email
    if data.birth_date: current_user.birth_date = data.birth_date
    if data.interests: current_user.interests = data.interests
    db.commit()
    return {"success": True, "message": "Profil güncellendi"}
