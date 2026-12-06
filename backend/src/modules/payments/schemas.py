import uuid
from decimal import Decimal
from typing import Any
from pydantic import BaseModel, Field


class CreateInvoiceRequest(BaseModel):
    provider: str = Field(..., pattern="^(click|payme)$")
    amount_uzs: Decimal = Field(..., gt=Decimal("1000"), le=Decimal("10000000"))


class CreateInvoiceResponse(BaseModel):
    transaction_id: uuid.UUID
    provider: str
    amount_uzs: Decimal
    status: str
    test_mode: bool
    checkout_url: str | None = None
    message: str


class PaymeRPCRequest(BaseModel):
    method: str
    params: dict[str, Any] = Field(default_factory=dict)
    id: Any = None
