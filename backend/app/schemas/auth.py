import re
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


def normalize_phone_number(value: str) -> str:
    normalized = re.sub(r"[\s()\-]", "", value)
    if normalized.startswith("+90"):
        normalized = "0" + normalized[3:]
    if not re.fullmatch(r"0\d{10}", normalized):
        raise ValueError("Geçerli bir Türkiye GSM numarası girin. Örnek: 05551234567")
    return normalized


class PhoneNumberRequest(BaseModel):
    phone_number: str = Field(examples=["05551234567"])

    @field_validator("phone_number")
    @classmethod
    def validate_phone_number(cls, value: str) -> str:
        return normalize_phone_number(value)


class VerifyOTPRequest(PhoneNumberRequest):
    otp_code: str = Field(min_length=4, max_length=4, examples=["1234"])


class ProfileUpdateRequest(BaseModel):
    first_name: Optional[str] = Field(default=None, min_length=2, max_length=50)
    last_name: Optional[str] = Field(default=None, min_length=2, max_length=50)
    email: Optional[EmailStr] = None
    coffee_preferences: Optional[str] = Field(default=None, max_length=1000)
    allergens: Optional[str] = Field(default=None, max_length=1000)


class OTPRequestResponse(BaseModel):
    message: str
    expires_in_seconds: int


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class UserResponse(BaseModel):
    id: str
    phone_number: str
    first_name: str
    last_name: str
    email: Optional[str]
    role: str
    is_phone_verified: bool
    profile_completed: bool

    model_config = {"from_attributes": True}
