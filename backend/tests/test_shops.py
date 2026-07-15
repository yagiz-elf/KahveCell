from pathlib import Path
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base
from app.main import app
from app.api.dependencies import get_db
from app.models import Product, Shop


@pytest.fixture()
def client() -> TestClient:
    temp_dir = tempfile.mkdtemp(prefix="kahvecell-test-", dir="/tmp")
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
        for shop_data in [
            {
                "name": "KahveCell Kızılay",
                "address": "Kızılay Mahallesi, Ankara",
                "latitude": 39.921279,
                "longitude": 32.850548,
                "products": [("Espresso", "Yoğun espresso", 95)],
            },
            {
                "name": "KahveCell Çankaya",
                "address": "Çankaya Mahallesi, Ankara",
                "latitude": 39.906200,
                "longitude": 32.860100,
                "products": [("Latte", "Sütlü latte", 140)],
            },
            {
                "name": "KahveCell Bahçelievler",
                "address": "Bahçelievler, Ankara",
                "latitude": 39.927810,
                "longitude": 32.826490,
                "products": [("Flat White", "İnce köpüklü", 145)],
            },
        ]:
            shop = Shop(**{key: value for key, value in shop_data.items() if key != "products"})
            session.add(shop)
            session.flush()
            for name, description, price in shop_data["products"]:
                session.add(Product(shop_id=shop.id, name=name, description=description, price=price))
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


def test_shop_discovery_endpoints(client: TestClient) -> None:
    list_response = client.get("/api/v1/shops")
    assert list_response.status_code == 200
    shops = list_response.json()
    assert len(shops) == 3

    search_response = client.get("/api/v1/shops?search=Kızılay")
    assert search_response.status_code == 200
    assert search_response.json()[0]["name"] == "KahveCell Kızılay"

    nearby_response = client.get("/api/v1/shops?latitude=39.92&longitude=32.85")
    assert nearby_response.status_code == 200
    nearby_shops = nearby_response.json()
    assert nearby_shops[0]["name"] == "KahveCell Kızılay"
    assert nearby_shops[0]["distance_km"] is not None

    target_shop_id = next(shop["id"] for shop in shops if shop["name"] == "KahveCell Kızılay")
    detail_response = client.get(f"/api/v1/shops/{target_shop_id}")
    assert detail_response.status_code == 200
    detail_payload = detail_response.json()
    assert detail_payload["name"] == "KahveCell Kızılay"
    assert detail_payload["products"][0]["name"] == "Espresso"
