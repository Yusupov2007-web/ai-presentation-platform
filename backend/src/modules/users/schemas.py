import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class WalletSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    balance: Decimal
    bonus_balance: Decimal
    currency: str


class UserProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    telegram_id: int
    first_name: str
    last_name: str | None
    username: str | None
    language_code: str
    role: str
    is_blocked: bool
    created_at: datetime
    wallet: WalletSummary | None = None


class UserUpdateRequest(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=128)
    last_name: str | None = Field(default=None, max_length=128)
    language_code: str | None = Field(default=None, pattern="^(uz|ru|en)$")
