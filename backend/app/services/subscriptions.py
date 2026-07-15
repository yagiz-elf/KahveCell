import re
import uuid
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models import PaymentTransaction, Subscription, SubscriptionPlan, User


PLAN_DEFINITIONS = {
    "STARTER": {
        "monthly_price": Decimal("89.99"),
        "coffee_credits": 10,
        "guest_credits": 0,
        "priority_service": False,
        "benefits": "Tüm anlaşmalı dükkânlarda geçerli.",
    },
    "PREMIUM": {
        "monthly_price": Decimal("149.99"),
        "coffee_credits": 20,
        "guest_credits": 2,
        "priority_service": False,
        "benefits": "Tüm dükkânlar ve 2 misafir hakkı.",
    },
    "UNLIMITED": {
        "monthly_price": Decimal("249.99"),
        "coffee_credits": None,
        "guest_credits": 5,
        "priority_service": True,
        "benefits": "Sınırsız kahve, 5 misafir hakkı ve öncelikli hizmet.",
    },
}


def ensure_subscription_plans(db: Session) -> None:
    for plan_type, values in PLAN_DEFINITIONS.items():
        plan = db.query(SubscriptionPlan).filter_by(plan_type=plan_type).one_or_none()
        if plan is None:
            db.add(SubscriptionPlan(plan_type=plan_type, **values))
        else:
            for field, value in values.items():
                setattr(plan, field, value)
            plan.is_active = True


def clean_card_number(card_number: str) -> str:
    return re.sub(r"[\s-]", "", card_number)


def process_payment(
    db: Session, user: User, plan: SubscriptionPlan, card_number: str
) -> PaymentTransaction:
    """Case'deki test kartı davranışını taklit eder ve ödeme kaydı oluşturur."""
    cleaned_card = clean_card_number(card_number)
    if cleaned_card == "4242424242424242":
        payment_status = "SUCCESS"
        failure_reason = None
    elif cleaned_card == "4000000000000002":
        payment_status = "FAILED"
        failure_reason = "Test kartı ödeme işlemini reddetti."
    else:
        payment_status = "FAILED"
        failure_reason = "Geçersiz test kartı. Başarılı işlem için 4242 ile başlayan kartı kullanın."

    transaction = PaymentTransaction(
        transaction_id=f"PAY-{uuid.uuid4().hex[:12].upper()}",
        user_id=user.id,
        plan_type=plan.plan_type,
        amount=plan.monthly_price,
        status=payment_status,
        card_last_four=cleaned_card[-4:] if len(cleaned_card) >= 4 else "----",
        failure_reason=failure_reason,
    )
    db.add(transaction)
    db.flush()
    return transaction


def activate_subscription(
    db: Session, user: User, plan: SubscriptionPlan, payment: PaymentTransaction
) -> Subscription:
    """Başarılı ödeme sonrası aboneliği başlatır veya paketi değiştirir."""
    subscription = (
        db.query(Subscription)
        .filter_by(user_id=user.id, status="ACTIVE")
        .order_by(Subscription.started_at.desc())
        .first()
    )
    now = datetime.now(UTC).replace(tzinfo=None)
    if subscription is None:
        subscription = Subscription(
            user_id=user.id,
            plan_type=plan.plan_type,
            remaining_credits=plan.coffee_credits,
            status="ACTIVE",
            started_at=now,
            expires_at=now + timedelta(days=30),
        )
        db.add(subscription)
        db.flush()
    else:
        subscription.plan_type = plan.plan_type
        subscription.remaining_credits = plan.coffee_credits
        subscription.started_at = now
        subscription.expires_at = now + timedelta(days=30)
        subscription.cancelled_at = None

    payment.subscription_id = subscription.id
    return subscription
