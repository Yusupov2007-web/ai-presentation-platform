import uuid
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.modules.admin.schemas import (
    AdjustBalanceRequest,
    AdminDashboardStats,
    AdminPromoCodeResponse,
    AdminUserItem,
    BlockUserRequest,
    CreatePromoCodeRequest,
)
from src.modules.auth.dependencies import require_admin
from src.modules.presentations.models import Presentation
from src.modules.users.models import User
from src.modules.wallet.models import PromoCode, Transaction
from src.modules.wallet.schemas import TransactionResponse
from src.modules.wallet.service import get_or_create_wallet

router = APIRouter(prefix="/admin", tags=["Admin Panel"], dependencies=[Depends(require_admin)])


@router.get("/dashboard", response_model=AdminDashboardStats)
async def get_admin_dashboard(db: AsyncSession = Depends(get_db)) -> AdminDashboardStats:
    """Return platform-wide statistics for administrators."""
    total_users = (await db.execute(select(func.count(User.id)))).scalar_one()
    blocked_users = (
        await db.execute(select(func.count(User.id)).where(User.is_blocked.is_(True)))
    ).scalar_one()
    total_presentations = (await db.execute(select(func.count(Presentation.id)))).scalar_one()
    revenue = (
        await db.execute(
            select(func.coalesce(func.sum(Transaction.amount), Decimal("0.00"))).where(
                Transaction.tx_type == "deposit",
                Transaction.status == "completed",
            )
        )
    ).scalar_one()
    return AdminDashboardStats(
        total_users=int(total_users),
        blocked_users=int(blocked_users),
        total_presentations=int(total_presentations),
        completed_revenue_uzs=Decimal(revenue),
    )


@router.get("/users", response_model=list[AdminUserItem])
async def search_users(
    q: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
) -> list[User]:
    """Search and list platform users."""
    stmt = select(User).order_by(User.created_at.desc()).limit(limit)
    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                User.first_name.ilike(pattern),
                User.username.ilike(pattern),
            )
        )
    return list((await db.execute(stmt)).scalars().all())


@router.patch("/users/{user_id}/block", response_model=AdminUserItem)
async def set_user_block_status(
    user_id: uuid.UUID,
    payload: BlockUserRequest,
    db: AsyncSession = Depends(get_db),
) -> User:
    """Block or unblock a user."""
    user = (await db.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Foydalanuvchi topilmadi.")
    user.is_blocked = payload.is_blocked
    await db.commit()
    await db.refresh(user)
    return user


@router.post("/users/{user_id}/adjust-balance")
async def adjust_user_balance(
    user_id: uuid.UUID,
    payload: AdjustBalanceRequest,
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    """Manually credit or debit a user's wallet balance with audit log."""
    user = (await db.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Foydalanuvchi topilmadi.")

    wallet = await get_or_create_wallet(user, db)
    if wallet.balance + payload.amount_uzs < Decimal("0.00"):
        raise HTTPException(status_code=400, detail="Balans manfiy bo'lishi mumkin emas.")

    wallet.balance += payload.amount_uzs
    tx = Transaction(
        user_id=user.id,
        wallet_id=wallet.id,
        amount=abs(payload.amount_uzs),
        tx_type="deposit" if payload.amount_uzs > 0 else "payment",
        status="completed",
        provider="manual_admin",
        description=f"Admin: {payload.reason}",
    )
    db.add(tx)
    await db.commit()
    await db.refresh(wallet)
    return {"message": "Balans yangilandi", "new_balance": str(wallet.balance)}


@router.post("/promo-codes", response_model=AdminPromoCodeResponse)
async def create_promo_code(
    payload: CreatePromoCodeRequest,
    db: AsyncSession = Depends(get_db),
) -> PromoCode:
    """Create a new promotional bonus code."""
    normalized = payload.code.strip().upper()
    existing = (await db.execute(select(PromoCode).where(PromoCode.code == normalized))).scalar_one_or_none()
    if existing is not None:
        raise HTTPException(status_code=400, detail="Bunday promo-kod allaqachon mavjud.")

    promo = PromoCode(
        code=normalized,
        bonus_amount=payload.bonus_amount,
        max_uses=payload.max_uses,
    )
    db.add(promo)
    await db.commit()
    await db.refresh(promo)
    return promo


@router.get("/transactions", response_model=list[TransactionResponse])
async def list_all_transactions(
    limit: int = Query(default=50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
) -> list[Transaction]:
    """List recent platform transactions."""
    stmt = select(Transaction).order_by(Transaction.created_at.desc()).limit(limit)
    return list((await db.execute(stmt)).scalars().all())
