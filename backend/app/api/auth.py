from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.models import OTPCode, User
from app.schemas.auth import (
    OTPRequestResponse,
    PhoneNumberRequest,
    ProfileUpdateRequest,
    RefreshTokenRequest,
    TokenResponse,
    UserResponse,
    VerifyOTPRequest,
)


router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])
OTP_CODE = "1234"
OTP_VALIDITY_MINUTES = 5


def send_simulated_otp(db: Session, phone_number: str) -> OTPRequestResponse:
    expiry = datetime.now(UTC).replace(tzinfo=None) + timedelta(minutes=OTP_VALIDITY_MINUTES)
    otp_record = db.query(OTPCode).filter_by(phone_number=phone_number).one_or_none()
    if otp_record is None:
        db.add(OTPCode(phone_number=phone_number, code=OTP_CODE, expires_at=expiry))
    else:
        otp_record.code = OTP_CODE
        otp_record.expires_at = expiry
    db.commit()
    return OTPRequestResponse(
        message="OTP gönderildi. Case simülasyon kodu: 1234",
        expires_in_seconds=OTP_VALIDITY_MINUTES * 60,
    )


@router.post("/register", response_model=OTPRequestResponse, status_code=status.HTTP_201_CREATED)
def register(request: PhoneNumberRequest, db: Session = Depends(get_db)) -> OTPRequestResponse:
    """GSM numarasıyla müşteri kaydı başlatır ve OTP üretir."""
    user = db.query(User).filter_by(phone_number=request.phone_number).one_or_none()
    if user is None:
        # Profil, OTP sonrası /me/profile endpoint'inden tamamlanır.
        db.add(
            User(
                phone_number=request.phone_number,
                first_name="Yeni",
                last_name="Kullanıcı",
                role="CUSTOMER",
            )
        )
        db.commit()
    return send_simulated_otp(db, request.phone_number)


@router.post("/login", response_model=OTPRequestResponse)
def login(request: PhoneNumberRequest, db: Session = Depends(get_db)) -> OTPRequestResponse:
    """Kayıtlı GSM numarası için tekrar OTP ister; parola kullanılmaz."""
    user = db.query(User).filter_by(phone_number=request.phone_number).one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bu GSM numarasıyla kayıtlı kullanıcı yok.")
    return send_simulated_otp(db, request.phone_number)


@router.post("/verify-otp", response_model=TokenResponse)
def verify_otp(request: VerifyOTPRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """OTP doğrular ve access/refresh JWT çiftini döner."""
    otp_record = db.query(OTPCode).filter_by(phone_number=request.phone_number).one_or_none()
    now = datetime.now(UTC).replace(tzinfo=None)
    if otp_record is None or otp_record.expires_at < now or request.otp_code != OTP_CODE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="OTP kodu geçersiz veya süresi dolmuş.")

    user = db.query(User).filter_by(phone_number=request.phone_number).one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kullanıcı bulunamadı.")

    user.is_phone_verified = True
    db.delete(otp_record)
    db.commit()
    return TokenResponse(
        access_token=create_access_token(user.id, user.role),
        refresh_token=create_refresh_token(user.id, user.role),
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(request: RefreshTokenRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Geçerli refresh token ile yeni access token üretir."""
    try:
        payload = decode_token(request.refresh_token)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(error)) from error
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token gerekli.")

    user = db.get(User, payload.get("sub"))
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Kullanıcı bulunamadı.")
    return TokenResponse(
        access_token=create_access_token(user.id, user.role),
        refresh_token=create_refresh_token(user.id, user.role),
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)) -> User:
    """Giriş yapan kullanıcının profilini döner."""
    return current_user


@router.patch("/me/profile", response_model=UserResponse)
def update_profile(
    request: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    """OTP sonrası ilk girişte kullanıcı profilini tamamlar."""
    for field, value in request.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)
    if current_user.first_name != "Yeni" and current_user.last_name != "Kullanıcı":
        current_user.profile_completed = True
    db.commit()
    db.refresh(current_user)
    return current_user
