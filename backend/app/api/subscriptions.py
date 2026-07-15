from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db
from app.models import PaymentTransaction, Subscription, SubscriptionPlan, User
from app.schemas.subscriptions import (
    CardPaymentRequest,
    PaymentResponse,
    SubscriptionPlanResponse,
    SubscriptionPurchaseResponse,
    SubscriptionResponse,
)
from app.services.subscriptions import activate_subscription, process_payment


subscription_router = APIRouter(prefix="/api/v1/subscriptions", tags=["Subscriptions"])
payment_router = APIRouter(prefix="/api/v1/payments", tags=["Payments"])


def get_plan_or_404(db: Session, plan_type: str) -> SubscriptionPlan:
    plan = db.query(SubscriptionPlan).filter_by(plan_type=plan_type, is_active=True).one_or_none()
    if plan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Abonelik paketi bulunamadı.")
    return plan


def payment_response(payment: PaymentTransaction) -> PaymentResponse:
    return PaymentResponse(
        success=payment.status == "SUCCESS",
        transaction_id=payment.transaction_id,
        amount=float(payment.amount),
        status=payment.status,
        timestamp=payment.created_at,
        failure_reason=payment.failure_reason,
    )


@subscription_router.get("/plans", response_model=list[SubscriptionPlanResponse])
def list_plans(db: Session = Depends(get_db)) -> list[SubscriptionPlan]:
    return db.query(SubscriptionPlan).filter_by(is_active=True).order_by(SubscriptionPlan.monthly_price).all()


@subscription_router.post("", response_model=SubscriptionPurchaseResponse, status_code=status.HTTP_201_CREATED)
def purchase_subscription(
    request: CardPaymentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubscriptionPurchaseResponse:
    """Kart simülasyonunu çalıştırır; başarılıysa aboneliği etkinleştirir."""
    plan = get_plan_or_404(db, request.plan_type.value)
    payment = process_payment(db, current_user, plan, request.card_number)
    if payment.status != "SUCCESS":
        db.commit()
        response = payment_response(payment)
        return SubscriptionPurchaseResponse(**response.model_dump(), subscription=None)

    subscription = activate_subscription(db, current_user, plan, payment)
    db.commit()
    db.refresh(subscription)
    response = payment_response(payment)
    return SubscriptionPurchaseResponse(**response.model_dump(), subscription=subscription)


@subscription_router.get("/me", response_model=SubscriptionResponse)
def get_my_subscription(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> Subscription:
    subscription = (
        db.query(Subscription)
        .filter_by(user_id=current_user.id, status="ACTIVE")
        .order_by(Subscription.started_at.desc())
        .first()
    )
    if subscription is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aktif abonelik bulunamadı.")
    return subscription


@subscription_router.patch("/me", response_model=SubscriptionPurchaseResponse)
def change_my_subscription(
    request: CardPaymentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubscriptionPurchaseResponse:
    """Yeni ödeme ile paketi yükseltir veya düşürür."""
    return purchase_subscription(request, current_user, db)


@subscription_router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def cancel_my_subscription(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> None:
    subscription = (
        db.query(Subscription)
        .filter_by(user_id=current_user.id, status="ACTIVE")
        .order_by(Subscription.started_at.desc())
        .first()
    )
    if subscription is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="İptal edilecek aktif abonelik yok.")
    subscription.status = "CANCELLED"
    subscription.cancelled_at = datetime.now(UTC).replace(tzinfo=None)
    db.commit()


@payment_router.post("/process", response_model=PaymentResponse)
def process_payment_only(
    request: CardPaymentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaymentResponse:
    """Abonelik başlatmadan ödeme simülasyonunu tek başına test eder."""
    plan = get_plan_or_404(db, request.plan_type.value)
    payment = process_payment(db, current_user, plan, request.card_number)
    db.commit()
    return payment_response(payment)


@payment_router.get("/history", response_model=list[PaymentResponse])
def payment_history(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[PaymentResponse]:
    payments = (
        db.query(PaymentTransaction)
        .filter_by(user_id=current_user.id)
        .order_by(PaymentTransaction.created_at.desc())
        .all()
    )
    return [payment_response(payment) for payment in payments]
