from fastapi import APIRouter, Depends, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.modules.auth.dependencies import get_current_user
from src.modules.payments.schemas import (
    CreateInvoiceRequest,
    CreateInvoiceResponse,
    PaymeRPCRequest,
)
from src.modules.payments.service import (
    create_payment_invoice,
    handle_click_webhook,
    handle_payme_rpc,
)
from src.modules.users.models import User

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/create-invoice", response_model=CreateInvoiceResponse)
async def create_invoice(
    payload: CreateInvoiceRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CreateInvoiceResponse:
    """Create a pending deposit invoice for Click or Payme."""
    data = await create_payment_invoice(current_user, payload.provider, payload.amount_uzs, db)
    return CreateInvoiceResponse(**data)


@router.post("/click/webhook")
async def click_webhook(request: Request, db: AsyncSession = Depends(get_db)) -> dict:
    """Click Shop API Prepare/Complete webhook."""
    form = await request.form()
    form_dict = {k: str(v) for k, v in form.items()}
    return await handle_click_webhook(form_dict, db)


@router.post("/payme/webhook")
async def payme_webhook(
    payload: PaymeRPCRequest,
    authorization: str | None = Header(default=None),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Payme Merchant JSON-RPC webhook."""
    return await handle_payme_rpc(payload.method, payload.params, payload.id, authorization, db)
