from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.modules.auth.schemas import RefreshTokenRequest, TelegramAuthRequest, TokenResponse
from src.modules.auth.service import authenticate_telegram_user, refresh_user_tokens

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/telegram", response_model=TokenResponse)
async def telegram_auth(
    payload: TelegramAuthRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """Authenticate a Telegram Mini App user via cryptographic initData verification."""
    return await authenticate_telegram_user(payload.init_data, db)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    payload: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """Refresh JWT access and refresh tokens."""
    return await refresh_user_tokens(payload.refresh_token, db)
