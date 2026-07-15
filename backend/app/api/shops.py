import math
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.models import Product, Shop
from app.schemas.shops import ProductResponse, ShopDetailResponse, ShopListResponse

router = APIRouter(prefix="/api/v1/shops", tags=["Shops"])


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius_km = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return radius_km * c


@router.get("", response_model=list[ShopListResponse])
def list_shops(
    latitude: Optional[float] = Query(default=None, ge=-90, le=90),
    longitude: Optional[float] = Query(default=None, ge=-180, le=180),
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> list[Shop]:
    query = db.query(Shop).filter(Shop.is_active.is_(True))

    if search:
        search_term = f"%{search.strip()}%"
        query = query.filter(
            or_(Shop.name.ilike(search_term), Shop.address.ilike(search_term))
        )

    shops = query.order_by(Shop.name).all()

    if latitude is not None and longitude is not None:
        shops_with_distance = []
        for shop in shops:
            distance_km = _haversine_km(latitude, longitude, shop.latitude, shop.longitude)
            shops_with_distance.append((shop, round(distance_km, 2)))
        shops_with_distance.sort(key=lambda item: item[1])
        return [
            ShopListResponse(
                id=shop.id,
                name=shop.name,
                address=shop.address,
                latitude=shop.latitude,
                longitude=shop.longitude,
                working_hours=shop.working_hours,
                rating=float(shop.rating),
                photo_url=shop.photo_url,
                is_active=shop.is_active,
                distance_km=distance_km,
            )
            for shop, distance_km in shops_with_distance
        ]

    return [
        ShopListResponse(
            id=shop.id,
            name=shop.name,
            address=shop.address,
            latitude=shop.latitude,
            longitude=shop.longitude,
            working_hours=shop.working_hours,
            rating=float(shop.rating),
            photo_url=shop.photo_url,
            is_active=shop.is_active,
        )
        for shop in shops
    ]


@router.get("/{shop_id}", response_model=ShopDetailResponse)
def get_shop_detail(shop_id: str, db: Session = Depends(get_db)) -> Shop:
    shop = db.query(Shop).filter_by(id=shop_id, is_active=True).one_or_none()
    if shop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dükkân bulunamadı.")

    products = (
        db.query(Product)
        .filter_by(shop_id=shop.id)
        .order_by(Product.name)
        .all()
    )

    return ShopDetailResponse(
        id=shop.id,
        name=shop.name,
        address=shop.address,
        latitude=shop.latitude,
        longitude=shop.longitude,
        working_hours=shop.working_hours,
        rating=float(shop.rating),
        photo_url=shop.photo_url,
        is_active=shop.is_active,
        products=[
            ProductResponse(
                id=product.id,
                name=product.name,
                description=product.description,
                category=product.category,
                price=float(product.price),
                is_available=product.is_available,
            )
            for product in products
        ],
    )
