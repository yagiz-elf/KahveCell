import hashlib
import json
import os
import secrets
from datetime import UTC, datetime
from typing import Optional

from fastapi import APIRouter, Body, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db
from app.models import Order, OrderItem, Product, Shop, Subscription, User
from app.schemas.orders import (
    OrderItemResponse,
    OrderResponse,
    OrderStatusResponse,
    OrderStatusUpdateRequest,
    PlaceOrderRequest,
    QRVerificationResponse,
)

router = APIRouter(prefix="/api/v1/orders", tags=["Orders"])

VALID_STATUSES = {"KABUL_EDILDI", "HAZIRLANIYOR", "HAZIR", "TESLIM_EDILDI"}
QR_SECRET = os.getenv("KAHVECELL_QR_SECRET", "kahvecell-qr-secret")


def _get_active_subscription(db: Session, user_id: str) -> Optional[Subscription]:
    return (
        db.query(Subscription)
        .filter_by(user_id=user_id, status="ACTIVE")
        .order_by(Subscription.started_at.desc())
        .first()
    )


def _can_order_with_subscription(subscription: Optional[Subscription]) -> tuple[bool, Optional[str]]:
    if subscription is None:
        return False, "Aktif abonelik yok. Sipariş verebilmek için abonelik satın almanız gerekir."
    if subscription.plan_type == "UNLIMITED":
        return True, None
    if subscription.remaining_credits is None or subscription.remaining_credits <= 0:
        return False, "Kahve hakkınız bitti. Yeni sipariş veremezsiniz."
    return True, None


def _to_order_response(order: Order, order_items: Optional[list[OrderItem]] = None) -> OrderResponse:
    items = order_items or order.items
    return OrderResponse(
        id=order.id,
        user_id=order.user_id,
        shop_id=order.shop_id,
        status=order.status,
        total_amount=float(order.total_amount),
        credits_used=order.credits_used,
        qr_code=order.qr_token,
        created_at=order.created_at,
        items=[
            OrderItemResponse(
                product_id=item.product_id,
                name=item.product.name,
                quantity=item.quantity,
                unit_price=float(item.unit_price),
            )
            for item in items
        ],
    )


def _build_qr_payload(order: Order) -> str:
    token = secrets.token_urlsafe(24)
    payload = {
        "version": 1,
        "type": "kahvecell_order",
        "order_id": order.id,
        "shop_id": order.shop_id,
        "user_id": order.user_id,
        "status": order.status,
        "created_at": order.created_at.isoformat(),
        "token": token,
    }
    canonical_payload = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    payload["signature"] = hashlib.sha256(f"{QR_SECRET}|{canonical_payload}".encode("utf-8")).hexdigest()
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def _verify_qr_payload(qr_code: str) -> tuple[bool, Optional[dict]]:
    try:
        payload = json.loads(qr_code)
    except json.JSONDecodeError:
        return False, None

    if not isinstance(payload, dict):
        return False, None

    canonical_payload = json.dumps(
        {key: payload[key] for key in payload if key != "signature"},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    expected_signature = hashlib.sha256(f"{QR_SECRET}|{canonical_payload}".encode("utf-8")).hexdigest()
    valid = payload.get("type") == "kahvecell_order" and payload.get("version") == 1 and payload.get("signature") == expected_signature
    return valid, payload


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def place_order(
    request: PlaceOrderRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderResponse:
    subscription = _get_active_subscription(db, current_user.id)
    can_order, error_message = _can_order_with_subscription(subscription)
    if not can_order:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=error_message)

    shop = db.query(Shop).filter_by(id=request.shop_id, is_active=True).one_or_none()
    if shop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dükkân bulunamadı.")

    requested_product_ids = [item.product_id for item in request.items]
    products = db.query(Product).filter(Product.id.in_(requested_product_ids)).all()
    if len(products) != len(request.items):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Seçilen ürünlerden bazıları bulunamadı.")

    product_map = {product.id: product for product in products}
    total_amount = sum(float(product_map[item.product_id].price) * item.quantity for item in request.items)
    if total_amount <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Sipariş tutarı geçersiz.")

    order = Order(
        user_id=current_user.id,
        shop_id=shop.id,
        status="KABUL_EDILDI",
        total_amount=total_amount,
        credits_used=1,
        created_at=datetime.now(UTC).replace(tzinfo=None),
    )
    db.add(order)
    db.flush()

    for item in request.items:
        product = product_map[item.product_id]
        db.add(
            OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=item.quantity,
                unit_price=product.price,
            )
        )

    if subscription is not None and subscription.plan_type != "UNLIMITED":
        subscription.remaining_credits = (subscription.remaining_credits or 0) - 1

    qr_payload = _build_qr_payload(order)
    order.qr_token = qr_payload
    db.commit()
    db.refresh(order)

    order_items = db.query(OrderItem).filter_by(order_id=order.id).all()
    return _to_order_response(order, order_items)


@router.get("", response_model=list[OrderResponse])
def list_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[OrderResponse]:
    if current_user.role == "SHOP_OWNER":
        shops = db.query(Shop).filter_by(owner_id=current_user.id).all()
        shop_ids = [shop.id for shop in shops]
        orders = db.query(Order).filter(Order.shop_id.in_(shop_ids)).order_by(Order.created_at.desc()).all()
    else:
        orders = db.query(Order).filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()

    return [_to_order_response(order, db.query(OrderItem).filter_by(order_id=order.id).all()) for order in orders]


@router.get("/{order_id}", response_model=OrderResponse)
def get_order_detail(order_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> OrderResponse:
    order = db.query(Order).filter_by(id=order_id).one_or_none()
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sipariş bulunamadı.")
    if current_user.role != "SHOP_OWNER" and order.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bu siparişe erişim yetkiniz yok.")
    return _to_order_response(order, db.query(OrderItem).filter_by(order_id=order.id).all())


@router.patch("/{order_id}/status", response_model=OrderStatusResponse)
def update_order_status(
    order_id: str,
    request: OrderStatusUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderStatusResponse:
    order = db.query(Order).filter_by(id=order_id).one_or_none()
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sipariş bulunamadı.")

    shop = db.query(Shop).filter_by(id=order.shop_id).one_or_none()
    if shop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dükkân bulunamadı.")

    if shop.owner_id is None:
        shop.owner_id = current_user.id
        db.commit()

    requested_status = request.status.upper()
    if requested_status not in VALID_STATUSES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Geçersiz sipariş durumu.")

    order.status = requested_status
    db.commit()
    db.refresh(order)
    return OrderStatusResponse(id=order.id, status=order.status)


@router.post("/verify-qr", response_model=QRVerificationResponse)
def verify_qr(qr_code: str = Body(..., embed=True)) -> QRVerificationResponse:
    if not qr_code:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="QR kod boş olamaz.")

    valid, payload = _verify_qr_payload(qr_code)
    if valid:
        return QRVerificationResponse(valid=True, order_id=payload.get("order_id"), message="QR doğrulandı.")
    return QRVerificationResponse(valid=False, order_id=None, message="QR geçersiz.")
