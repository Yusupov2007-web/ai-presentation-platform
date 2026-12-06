import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class AdminDashboardStats(BaseModel):
    total_users: int
    blocked_users: int
    total_presentations: int
    completed_revenue_uzs: Decimal


class AdminUserItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    telegram_id: int
    first_name: str
    last_name: str | None
    username: str | None
    role: str
    is_blocked: bool
    created_at: datetime


class BlockUserRequest(BaseModel):
    is_blocked: bool


class AdjustBalanceRequest(BaseModel):
    amount_uzs: Decimal = Field(..., ne=Decimal("0"))
    reason: str = Field(..., min_length=2, max_length=256)


class CreatePromoCodeRequest(BaseModel):
    code: str = Field(..., min_length=3, max_length=64)
    bonus_amount: Decimal = Field(..., gt=Decimal("0"))
    max_uses: int = Field(default=100, ge=1, le=100000)


class AdminPromoCodeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    code: str
    bonus_amount: Decimal
    max_uses: int
    used_count: int
    is_active: bool
