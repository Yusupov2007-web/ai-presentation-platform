import hashlib
import hmac
import json
import time
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import parse_qsl

import jwt
from fastapi import HTTPException, status

from src.core.config import get_settings


def verify_telegram_init_data(
    init_data: str,
    bot_token: str | None = None,
    max_age_seconds: int | None = None,
) -> dict[str, Any]:
    """
    Cryptographically verify Telegram Mini App initData using HMAC-SHA256.
    Raises HTTPException(401) if invalid or expired.
    """
    settings = get_settings()
    token = bot_token or settings.TELEGRAM_BOT_TOKEN
    max_age = max_age_seconds if max_age_seconds is not None else settings.TELEGRAM_INIT_DATA_MAX_AGE_SECONDS

    if not init_data or not init_data.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Telegram initData bo'sh bo'lishi mumkin emas.",
        )

    try:
        parsed_pairs = parse_qsl(init_data, strict_parsing=True)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Telegram initData formati noto'g'ri.",
        ) from exc

    data_dict = dict(parsed_pairs)
    received_hash = data_dict.pop("hash", None)
    if not received_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Telegram initData imzosi (hash) topilmadi.",
        )

    auth_date_raw = data_dict.get("auth_date")
    if not auth_date_raw or not auth_date_raw.isdigit():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Telegram auth_date noto'g'ri.",
        )

    auth_date = int(auth_date_raw)
    now = int(time.time())
    if now - auth_date > max_age or auth_date - now > 300:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Telegram sessiya muddati tugagan. Iltimos, Mini Appni qayta oching.",
        )

    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(data_dict.items()))
    secret_key = hmac.new(b"WebAppData", token.encode("utf-8"), hashlib.sha256).digest()
    calculated_hash = hmac.new(
        secret_key,
        data_check_string.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Telegram initData kriptografik tekshiruvdan o'tmadi.",
        )

    user_raw = data_dict.get("user")
    if not user_raw:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Telegram foydalanuvchi ma'lumotlari topilmadi.",
        )

    try:
        user_data = json.loads(user_raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Telegram user JSON formati noto'g'ri.",
        ) from exc

    if not isinstance(user_data, dict) or "id" not in user_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Telegram user ID topilmadi.",
        )

    data_dict["user"] = user_data
    return data_dict


def create_access_token(subject: str, role: str = "user") -> str:
    """Create a signed JWT access token."""
    settings = get_settings()
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": subject,
        "role": role,
        "type": "access",
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(subject: str) -> str:
    """Create a signed JWT refresh token."""
    settings = get_settings()
    now = datetime.now(timezone.utc)
    expire = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {
        "sub": subject,
        "type": "refresh",
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str, expected_type: str = "access") -> dict[str, Any]:
    """Decode and validate a JWT token."""
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token muddati tugagan.",
        ) from exc
    except jwt.InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Yaroqsiz token.",
        ) from exc

    if payload.get("type") != expected_type or not payload.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token turi noto'g'ri.",
        )
    return payload
