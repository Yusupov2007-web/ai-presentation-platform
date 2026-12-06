import uuid
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_telegram_init_data,
)
from src.modules.auth.schemas import TokenResponse
from src.modules.users.models import User
from src.modules.wallet.models import Wallet


async def authenticate_telegram_user(init_data: str, db: AsyncSession) -> TokenResponse:
    """Verify Telegram initData, upsert User & Wallet, and return JWT pair."""
    verified = verify_telegram_init_data(init_data)
    tg_user = verified["user"]
    telegram_id = int(tg_user["id"])

    stmt = select(User).where(User.telegram_id == telegram_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    is_new_user = False
    if user is None:
        is_new_user = True
        lang = tg_user.get("language_code") or "uz"
        if lang not in {"uz", "ru", "en"}:
            lang = "uz"

        user = User(
            telegram_id=telegram_id,
            first_name=tg_user.get("first_name") or "Foydalanuvchi",
            last_name=tg_user.get("last_name"),
            username=tg_user.get("username"),
            language_code=lang,
        )
        db.add(user)
        await db.flush()

        wallet = Wallet(user_id=user.id)
        db.add(wallet)
        await db.commit()
        await db.refresh(user)
    else:
        if user.is_blocked:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Sizning hisobingiz bloklangan.",
            )
        user.first_name = tg_user.get("first_name") or user.first_name
        user.last_name = tg_user.get("last_name")
        user.username = tg_user.get("username")
        await db.commit()
        await db.refresh(user)

    access_token = create_access_token(subject=str(user.id), role=user.role)
    refresh_token = create_refresh_token(subject=str(user.id))

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user_id=user.id,
        telegram_id=user.telegram_id,
        role=user.role,
        is_new_user=is_new_user,
    )


async def refresh_user_tokens(refresh_token: str, db: AsyncSession) -> TokenResponse:
    """Issue a new access/refresh token pair from a valid refresh token."""
    payload = decode_token(refresh_token, expected_type="refresh")
    try:
        user_id = uuid.UUID(payload["sub"])
    except (ValueError, KeyError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Yaroqsiz refresh token.",
        ) from exc

    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Foydalanuvchi topilmadi.",
        )
    if user.is_blocked:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sizning hisobingiz bloklangan.",
        )

    new_access = create_access_token(subject=str(user.id), role=user.role)
    new_refresh = create_refresh_token(subject=str(user.id))

    return TokenResponse(
        access_token=new_access,
        refresh_token=new_refresh,
        user_id=user.id,
        telegram_id=user.telegram_id,
        role=user.role,
        is_new_user=False,
    )
