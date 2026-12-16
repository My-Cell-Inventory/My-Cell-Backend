from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt

from app.config.settings import get_settings

ALGORITHM = "HS256"


def create_access_token(user_id: int, session_id: UUID) -> tuple[str, datetime]:
    expires_at = datetime.now(UTC) + timedelta(minutes=get_settings().jwt_expiration)
    token = jwt.encode(
        {"sub": str(user_id), "sid": str(session_id), "exp": expires_at},
        get_settings().jwt_secret.get_secret_value(),
        algorithm=ALGORITHM,
    )
    return token, expires_at


def decode_access_token(token: str) -> tuple[int, UUID]:
    payload = jwt.decode(
        token,
        get_settings().jwt_secret.get_secret_value(),
        algorithms=[ALGORITHM],
        options={"require": ["sub", "sid", "exp"]},
    )
    return int(payload["sub"]), UUID(payload["sid"])
