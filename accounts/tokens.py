from datetime import datetime, timezone
import jwt
from django.conf import settings


def create_access_token(session):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(session.user_id),
        "jti": str(session.id),
        "iat": now,
        "exp": session.expires_at,
        "type": "access",
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token):
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
