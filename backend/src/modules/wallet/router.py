from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.modules.auth.dependencies import get_current_user
from src.modules.users.models import User
from src.modules.wallet.models import TariffPlan, Transaction, Wallet
from src.modules.wallet.schemas import (
    PromoRedeemRequest,
    PromoRedeemResponse,
    TariffPlanResponse,
    TransactionResponse,
    WalletResponse,
)
from src.modules.wallet.service import (
    ensure_default_tariffs,
    get_or_create_wallet,
    redeem_promo_code,
)

router = APIRouter(tags=["Wallet & Tariffs"])


@router.get("/wallet", response_model=WalletResponse)
async def get_my_wallet(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Wallet:
    """Get authenticated user's wallet balance."""
    return await get_or_create_wallet(current_user, db)


@router.get("/wallet/transactions", response_model=list[TransactionResponse])
async def get_my_transactions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[Transaction]:
    """List user's financial transactions."""
    stmt = (
        select(Transaction)
        .where(Transaction.user_id == current_user.id)
        .order_by(Transaction.created_at.desc())
        .limit(50)
    )
    return list((await db.execute(stmt)).scalars().all())


@router.post("/wallet/promo-code", response_model=PromoRedeemResponse)
async def apply_promo_code(
    payload: PromoRedeemRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PromoRedeemResponse:
    """Redeem a promo code and credit bonus balance."""
    bonus_added, new_bonus = await redeem_promo_code(current_user, payload.code, db)
    return PromoRedeemResponse(
        message="Promo-kod muvaffaqiyatli faollashtirildi!",
        bonus_added=bonus_added,
        new_bonus_balance=new_bonus,
    )


@router.get("/tariffs", response_model=list[TariffPlanResponse])
async def list_tariffs(db: AsyncSession = Depends(get_db)) -> list[TariffPlan]:
    """List active subscription tariff plans."""
    return await ensure_default_tariffs(db)
