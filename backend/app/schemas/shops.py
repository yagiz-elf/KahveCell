from typing import Optional

from pydantic import BaseModel, Field


class ProductResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    category: str
    price: float
    is_available: bool

    model_config = {"from_attributes": True}


class ShopListResponse(BaseModel):
    id: str
    name: str
    address: str
    latitude: float
    longitude: float
    working_hours: Optional[str] = None
    rating: float
    photo_url: Optional[str] = None
    is_active: bool
    distance_km: Optional[float] = Field(default=None)

    model_config = {"from_attributes": True}


class ShopDetailResponse(ShopListResponse):
    products: list[ProductResponse]
