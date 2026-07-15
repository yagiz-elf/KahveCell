from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from app.database import create_database_tables, seed_sample_data
from app.api.auth import router as auth_router
from app.api.orders import router as orders_router
from app.api.shops import router as shops_router
from app.api.subscriptions import payment_router, subscription_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    create_database_tables()
    seed_sample_data()
    yield


app = FastAPI(title="KahveCell API", lifespan=lifespan)
app.include_router(auth_router)
app.include_router(shops_router)
app.include_router(orders_router)
app.include_router(subscription_router)
app.include_router(payment_router)

# React geliştirme sunucusunun bu API'ye istek atabilmesine izin verir.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite varsayılan adresi
        "http://127.0.0.1:5173",
        "http://localhost:3000",  # Olası alternatif React adresi
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    """Tarayıcıda backend'in çalıştığını gösterir."""
    return "<h1>KahveCell backend çalışıyor ☕</h1>"


@app.get("/api/health")
def health_check() -> dict[str, str]:
    """Frontend'in ileride çağırabileceği basit durum endpoint'i."""
    return {"status": "ok", "message": "KahveCell backend çalışıyor"}
