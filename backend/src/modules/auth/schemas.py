import uuid
from pydantic import BaseModel, Field


class TelegramAuthRequest(BaseModel):
    """Request payload for Telegram Mini App authentication."""

    init_data: str = Field(..., min_length=1, description="Raw Telegram WebApp initData query string")


class RefreshTokenRequest(BaseModel):
    """Request payload for refreshing an access token."""

    refresh_token: str = Field(..., min_length=1)


class TokenResponse(BaseModel):
    """JWT token pair and basic user info."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user_id: uuid.UUID
    telegram_id: int
    role: str
    is_new_user: bool = False
