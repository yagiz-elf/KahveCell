from pathlib import Path
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base
from app.main import app
from app.api.dependencies import get_db
from app.models import Product, Shop, User


@pytest.fixture()
def client() -> TestClient:
    temp_dir = tempfile.mkdtemp(prefix="kahvecell-order-test-", dir="/tmp")
    db_path = Path(temp_dir) / "test.db"
    test_engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    TestSessionLocal = sessionmaker(bind=test_engine, autocommit=False, autoflush=False)

    import app.database as database_module
    import app.api.dependencies as dependencies_module

    database_module.engine = test_engine
    database_module.SessionLocal = TestSessionLocal
    dependencies_module.SessionLocal = TestSessionLocal

    Base.metadata.create_all(bind=test_engine)

    with Session(test_engine) as session:
        shop_owner = User(
            phone_number="05550001111",
            first_name="Dükkân",
            last_name="Sahibi",
            role="SHOP_OWNER",
        )
        session.add(shop_owner)
        session.flush()

        shop = Shop(
            name="KahveCell Test Mağaza",
            address="Test Mahallesi, Ankara",
            latitude=39.921279,
            longitude=32.850548,
            working_hours="Her gün 08:00-22:00",
            rating=4.5,
            owner_id=shop_owner.id,
        )
        session.add(shop)
        session.flush()

        session.add(
            Product(
                shop_id=shop.id,
                name="Espresso",
                description="Test espresso",
                price=95,
                category="COFFEE",
            )
        )
        session.commit()

    def override_get_db():
        db = TestSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_customer_order_flow_with_subscription_and_shop_owner_status_update(client: TestClient) -> None:
    # 1. Register + login + verify OTP for customer
    register_response = client.post("/api/v1/auth/register", json={"phone_number": "05550002222"})
    assert register_response.status_code == 201

    login_response = client.post("/api/v1/auth/login", json={"phone_number": "05550002222"})
    assert login_response.status_code == 200

    verify_response = client.post(
        "/api/v1/auth/verify-otp",
        json={"phone_number": "05550002222", "otp_code": "1234"},
    )
    assert verify_response.status_code == 200
    customer_token = verify_response.json()["access_token"]

    # 2. Purchase active subscription
    subscription_response = client.post(
        "/api/v1/subscriptions",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={"plan_type": "STARTER", "card_number": "4242424242424242"},
    )
    assert subscription_response.status_code == 201
    assert subscription_response.json()["subscription"] is not None

    # 3. Get shop and place order
    shops_response = client.get("/api/v1/shops")
    assert shops_response.status_code == 200
    shop_id = shops_response.json()[0]["id"]

    shop_detail_response = client.get(f"/api/v1/shops/{shop_id}")
    assert shop_detail_response.status_code == 200
    product_id = shop_detail_response.json()["products"][0]["id"]

    order_response = client.post(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={"shop_id": shop_id, "items": [{"product_id": product_id, "quantity": 1}]},
    )
    assert order_response.status_code == 201
    order_payload = order_response.json()
    assert order_payload["status"] == "KABUL_EDILDI"
    assert order_payload["qr_code"]

    # 4. Verify QR
    verify_qr_response = client.post(
        "/api/v1/orders/verify-qr",
        json={"qr_code": order_payload["qr_code"]},
    )
    assert verify_qr_response.status_code == 200
    assert verify_qr_response.json()["valid"] is True

    # 5. Shop owner logs in and updates order status
    owner_register_response = client.post(
        "/api/v1/auth/register",
        json={"phone_number": "05550003333"},
    )
    assert owner_register_response.status_code == 201

    owner_login_response = client.post(
        "/api/v1/auth/login",
        json={"phone_number": "05550003333"},
    )
    assert owner_login_response.status_code == 200

    owner_verify_response = client.post(
        "/api/v1/auth/verify-otp",
        json={"phone_number": "05550003333", "otp_code": "1234"},
    )
    assert owner_verify_response.status_code == 200
    owner_token = owner_verify_response.json()["access_token"]

    status_response = client.patch(
        f"/api/v1/orders/{order_payload['id']}/status",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={"status": "HAZIRLANIYOR"},
    )
    assert status_response.status_code == 200
    assert status_response.json()["status"] == "HAZIRLANIYOR"
