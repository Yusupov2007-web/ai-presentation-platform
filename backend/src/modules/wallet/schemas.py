import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class WalletResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    balance: Decimal
    bonus_balance: Decimal
    currency: str
    updated_at: datetime


class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    amount: Decimal
    tx_type: str
    status: str
    provider: str
    description: str
    created_at: datetime


class PromoRedeemRequest(BaseModel):
    code: str = Field(..., min_length=2, max_length=64)


class PromoRedeemResponse(BaseModel):
    message: str
    bonus_added: Decimal
    new_bonus_balance: Decimal


class TariffPlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    code: str
    name_uz: str
    price_uzs: Decimal
    monthly_presentations: int
    features_uz: list[str]
