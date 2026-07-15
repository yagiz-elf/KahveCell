from pathlib import Path

from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker


DATABASE_PATH = Path(__file__).resolve().parent.parent / "kahvecell.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)


@event.listens_for(engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, _connection_record) -> None:
    """SQLite'ta ilişki bütünlüğünü varsayılan olarak etkinleştirir."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Tüm veritabanı modellerinin ortak tabanı."""


def create_database_tables() -> None:
    """Eksik tabloları oluşturur; mevcut tablolara dokunmaz."""
    from app import models  # noqa: F401 - Modelleri metadata'ya kaydeder.

    Base.metadata.create_all(bind=engine)
    _add_missing_user_columns()
    _seed_subscription_plans()


def _add_missing_user_columns() -> None:
    """İlk şemada bulunmayan kullanıcı alanlarını eski veritabanına ekler."""
    user_columns = {column["name"] for column in inspect(engine).get_columns("users")}
    missing_columns = {
        "password_hash": "TEXT",
        "is_phone_verified": "BOOLEAN NOT NULL DEFAULT 0",
        "profile_completed": "BOOLEAN NOT NULL DEFAULT 0",
    }
    with engine.begin() as connection:
        for column_name, column_type in missing_columns.items():
            if column_name not in user_columns:
                connection.execute(
                    text(f"ALTER TABLE users ADD COLUMN {column_name} {column_type}")
                )


def _seed_subscription_plans() -> None:
    """Case'de tanımlı üç abonelik paketini ilk açılışta ekler."""
    from app.services.subscriptions import ensure_subscription_plans

    with SessionLocal() as session:
        ensure_subscription_plans(session)
        session.commit()


def seed_sample_data() -> None:
    """Test ve demo akışları için temel abonelik paketlerini ve örnek dükkân verisini hazırlar."""
    from app.models import Product, Shop, User

    with SessionLocal() as session:
        existing_owner = session.query(User).filter_by(phone_number="05550001111").one_or_none()
        if existing_owner is None:
            existing_owner = User(
                phone_number="05550001111",
                first_name="Dükkân",
                last_name="Sahibi",
                role="SHOP_OWNER",
            )
            session.add(existing_owner)
            session.flush()

        shop = session.query(Shop).filter_by(name="KahveCell Test Mağaza").one_or_none()
        if shop is None:
            shop = Shop(
                name="KahveCell Test Mağaza",
                address="Test Mahallesi, Ankara",
                latitude=39.921279,
                longitude=32.850548,
                working_hours="Her gün 08:00-22:00",
                rating=4.5,
                owner_id=existing_owner.id,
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
