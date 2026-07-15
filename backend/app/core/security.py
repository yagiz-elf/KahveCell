import os
from datetime import UTC, datetime, timedelta

from jose import JWTError, jwt


ALGORITHM = "HS256"
# Yerel geliştirme için varsayılandır; canlı ortamda .env ile mutlaka değiştirilmelidir.
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "kahvecell-local-development-secret-change-me")
ACCESS_TOKEN_MINUTES = 30
REFRESH_TOKEN_DAYS = 30


def create_token(user_id: str, role: str, token_type: str, expires_delta: timedelta) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": user_id,
        "role": role,
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def create_access_token(user_id: str, role: str) -> str:
    return create_token(user_id, role, "access", timedelta(minutes=ACCESS_TOKEN_MINUTES))


def create_refresh_token(user_id: str, role: str) -> str:
    return create_token(user_id, role, "refresh", timedelta(days=REFRESH_TOKEN_DAYS))


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError as error:
        raise ValueError("Geçersiz veya süresi dolmuş token.") from error
