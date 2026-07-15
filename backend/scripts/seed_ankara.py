"""KahveCell için Ankara örnek verilerini ekler.

Çalıştırma:
    .venv/bin/python scripts/seed_ankara.py
"""

import base64
import hashlib
import os
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.database import SessionLocal, create_database_tables  # noqa: E402
from app.models import Product, Shop, Subscription, User  # noqa: E402


TEST_PHONE = "05551234567"
TEST_PASSWORD = "Kahve123!"


def hash_password(password: str) -> str:
    """Parolayı veritabanında düz metin yerine PBKDF2 özeti olarak saklar."""
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)
    return "pbkdf2_sha256${}${}".format(
        base64.b64encode(salt).decode(), base64.b64encode(digest).decode()
    )


SHOPS = [
    {
        "name": "KahveCell Kızılay",
        "address": "Kızılay Mahallesi, Çankaya, Ankara",
        "latitude": 39.921279,
        "longitude": 32.850548,
        "working_hours": "Her gün 08:00-22:30",
        "rating": 4.5,
        "products": [
            ("Espresso", "Yoğun tek shot espresso", 95),
            ("Cappuccino", "Espresso, süt ve köpük", 135),
            ("Türk Kahvesi", "Geleneksel sade Türk kahvesi", 90),
        ],
    },
    {
        "name": "KahveCell Çankaya",
        "address": "Çankaya Mahallesi, Çankaya, Ankara",
        "latitude": 39.906200,
        "longitude": 32.860100,
        "working_hours": "Her gün 08:00-22:00",
        "rating": 4.4,
        "products": [
            ("Latte", "Çift shot espresso ve süt", 140),
            ("Americano", "Sıcak su ile uzatılmış espresso", 110),
            ("Türk Kahvesi", "Orta şekerli Türk kahvesi", 90),
        ],
    },
    {
        "name": "KahveCell Bahçelievler",
        "address": "Bahçelievler Mahallesi, 7. Cadde, Çankaya, Ankara",
        "latitude": 39.927810,
        "longitude": 32.826490,
        "working_hours": "Her gün 09:00-23:00",
        "rating": 4.6,
        "products": [
            ("Cappuccino", "Espresso, süt ve köpük", 135),
            ("Flat White", "Çift shot ve ince süt köpüğü", 145),
            ("Filtre Kahve", "Günlük taze filtre kahve", 105),
        ],
    },
    {
        "name": "KahveCell Çayyolu",
        "address": "Çayyolu Mahallesi, Çankaya, Ankara",
        "latitude": 39.880800,
        "longitude": 32.709542,
        "working_hours": "Her gün 08:00-22:00",
        "rating": 4.7,
        "products": [
            ("Espresso", "Yoğun tek shot espresso", 95),
            ("Mocha", "Çikolata, espresso ve süt", 150),
            ("Türk Kahvesi", "Geleneksel sade Türk kahvesi", 90),
        ],
    },
    {
        "name": "KahveCell Tunalı",
        "address": "Tunalı Hilmi Caddesi, Kavaklıdere, Çankaya, Ankara",
        "latitude": 39.908589,
        "longitude": 32.861703,
        "working_hours": "Her gün 08:00-23:00",
        "rating": 4.5,
        "products": [
            ("Cortado", "Espresso ve az miktarda süt", 120),
            ("Cappuccino", "Espresso, süt ve köpük", 135),
            ("Cold Brew", "16 saat demlenmiş soğuk kahve", 145),
        ],
    },
]


def get_or_create_test_user(session) -> User:
    user = session.query(User).filter_by(phone_number=TEST_PHONE).one_or_none()
    if user is None:
        user = User(
            phone_number=TEST_PHONE,
            first_name="Demo",
            last_name="Kullanıcı",
            email="demo@kahvecell.local",
            password_hash=hash_password(TEST_PASSWORD),
            role="CUSTOMER",
            coffee_preferences="Espresso, cappuccino, Türk kahvesi",
        )
        session.add(user)
        session.flush()
        print("Hazır test kullanıcısı eklendi.")
    else:
        print("Hazır test kullanıcısı zaten vardı.")
    return user


def add_or_update_shops(session) -> None:
    for shop_data in SHOPS:
        products = shop_data["products"]
        shop_fields = {key: value for key, value in shop_data.items() if key != "products"}
        shop = session.query(Shop).filter_by(name=shop_fields["name"]).one_or_none()
        if shop is None:
            shop = Shop(**shop_fields)
            session.add(shop)
            session.flush()
            print(f"Dükkân eklendi: {shop.name}")
        else:
            for field, value in shop_fields.items():
                setattr(shop, field, value)
            print(f"Dükkân güncellendi: {shop.name}")

        for name, description, price in products:
            product = session.query(Product).filter_by(shop_id=shop.id, name=name).one_or_none()
            if product is None:
                session.add(
                    Product(
                        shop_id=shop.id,
                        name=name,
                        description=description,
                        price=price,
                        category="COFFEE",
                    )
                )
            else:
                product.description = description
                product.price = price
                product.is_available = True


def create_active_starter_subscription(session, user: User) -> None:
    subscription = (
        session.query(Subscription)
        .filter_by(user_id=user.id, status="ACTIVE")
        .order_by(Subscription.started_at.desc())
        .first()
    )
    now = datetime.now(UTC).replace(tzinfo=None)
    if subscription is None:
        subscription = Subscription(
            user_id=user.id,
            plan_type="STARTER",
            remaining_credits=10,
            status="ACTIVE",
            started_at=now,
            expires_at=now + timedelta(days=30),
        )
        session.add(subscription)
        print("Starter aboneliği eklendi.")
    else:
        subscription.plan_type = "STARTER"
        subscription.remaining_credits = 10
        subscription.expires_at = now + timedelta(days=30)
        print("Mevcut aktif abonelik Starter olarak güncellendi.")


def main() -> None:
    create_database_tables()
    with SessionLocal() as session:
        user = get_or_create_test_user(session)
        add_or_update_shops(session)
        create_active_starter_subscription(session, user)
        session.commit()
    print("\nAnkara seed verileri başarıyla hazır.")
    print(f"Test telefonu: {TEST_PHONE}")
    print(f"Test parolası: {TEST_PASSWORD}")


if __name__ == "__main__":
    main()
