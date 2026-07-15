from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class OrderItemRequest(BaseModel):
    product_id: str
    quantity: int = Field(default=1, ge=1)


class PlaceOrderRequest(BaseModel):
    shop_id: str
    items: list[OrderItemRequest]


class OrderItemResponse(BaseModel):
    product_id: str
    name: str
    quantity: int
    unit_price: float

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: str
    user_id: str
    shop_id: str
    status: str
    total_amount: float
    credits_used: int
    qr_code: Optional[str] = None
    created_at: datetime
    items: list[OrderItemResponse]

    model_config = {"from_attributes": True}


class OrderStatusUpdateRequest(BaseModel):
    status: str


class OrderStatusResponse(BaseModel):
    id: str
    status: str


class QRVerificationResponse(BaseModel):
    valid: bool
    order_id: Optional[str] = None
    message: str
