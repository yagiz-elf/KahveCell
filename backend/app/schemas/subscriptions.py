from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class PlanType(str, Enum):
    STARTER = "STARTER"
    PREMIUM = "PREMIUM"
    UNLIMITED = "UNLIMITED"


class CardPaymentRequest(BaseModel):
    plan_type: PlanType
    card_number: str = Field(examples=["4242-4242-4242-4242"])

    @field_validator("card_number")
    @classmethod
    def validate_card_number(cls, value: str) -> str:
        digits = "".join(character for character in value if character.isdigit())
        if len(digits) != 16:
            raise ValueError("Kart numarası 16 haneli olmalıdır.")
        return digits


class SubscriptionPlanResponse(BaseModel):
    plan_type: PlanType
    monthly_price: float
    coffee_credits: Optional[int]
    guest_credits: int
    priority_service: bool
    benefits: Optional[str]

    model_config = {"from_attributes": True}


class SubscriptionResponse(BaseModel):
    id: str
    plan_type: PlanType
    remaining_credits: Optional[int]
    status: str
    started_at: datetime
    expires_at: datetime
    cancelled_at: Optional[datetime]

    model_config = {"from_attributes": True}


class PaymentResponse(BaseModel):
    success: bool
    transaction_id: str
    amount: float
    status: str
    timestamp: datetime
    failure_reason: Optional[str] = None


class SubscriptionPurchaseResponse(PaymentResponse):
    subscription: Optional[SubscriptionResponse] = None
