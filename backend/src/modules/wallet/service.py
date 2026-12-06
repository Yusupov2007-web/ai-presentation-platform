from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.users.models import User
from src.modules.wallet.models import (
    PromoCode,
    PromoCodeUsage,
    TariffPlan,
    Transaction,
    Wallet,
)

DEFAULT_TARIFFS = [
    {
        "code": "free",
        "name_uz": "Bepul (Start)",
        "price_uzs": Decimal("0.00"),
        "monthly_presentations": 3,
        "features_uz": [
            "Oyiga 3 ta AI taqdimot (10 slaydgacha)",
            "Asosiy dizayn shablonlari",
            "PPTX formatda yuklab olish",
        ],
    },
    {
        "code": "standard",
        "name_uz": "Standart (Talaba)",
        "price_uzs": Decimal("39000.00"),
        "monthly_presentations": 25,
        "features_uz": [
            "Oyiga 25 ta taqdimot (35 slaydgacha)",
            "Akademik modul (Kurs ishi, Diplom, Nutq)",
            "PDF va PPTX eksport",
        ],
    },
    {
        "code": "pro",
        "name_uz": "Premium Pro",
        "price_uzs": Decimal("89000.00"),
        "monthly_presentations": 100,
        "features_uz": [
            "Oyiga 100 ta taqdimot (50 slaydgacha)",
            "Barcha premium dizayn shablonlari",
            "AI Yordamchi, Media (TTS/Rasm) va Hujjatlar",
        ],
    },
]


async def ensure_default_tariffs(db: AsyncSession) -> list[TariffPlan]:
    existing = set((await db.execute(select(TariffPlan.code))).scalars().all())
    added = False
    for item in DEFAULT_TARIFFS:
        if item["code"] not in existing:
            db.add(TariffPlan(**item))
            added = True
    if added:
        await db.commit()

    stmt = select(TariffPlan).where(TariffPlan.is_active.is_(True)).order_by(TariffPlan.price_uzs)
    return list((await db.execute(stmt)).scalars().all())


async def get_or_create_wallet(user: User, db: AsyncSession) -> Wallet:
    stmt = select(Wallet).where(Wallet.user_id == user.id)
    wallet = (await db.execute(stmt)).scalar_one_or_none()
    if wallet is None:
        wallet = Wallet(user_id=user.id)
        db.add(wallet)
        await db.commit()
        await db.refresh(wallet)
    return wallet


async def redeem_promo_code(user: User, raw_code: str, db: AsyncSession) -> tuple[Decimal, Decimal]:
    code = raw_code.strip().upper()
    promo = (await db.execute(select(PromoCode).where(PromoCode.code == code))).scalar_one_or_none()
    if promo is None or not promo.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Promo-kod topilmadi yoki faol emas.",
        )

    if promo.expires_at is not None and promo.expires_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Promo-kod muddati tugagan.",
        )

    if promo.used_count >= promo.max_uses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Promo-kod limiti tugagan.",
        )

    already_used = (
        await db.execute(
            select(PromoCodeUsage).where(
                PromoCodeUsage.promo_code_id == promo.id,
                PromoCodeUsage.user_id == user.id,
            )
        )
    ).scalar_one_or_none()
    if already_used is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Siz bu promo-koddan allaqachon foydalangansiz.",
        )

    wallet = await get_or_create_wallet(user, db)
    wallet.bonus_balance += promo.bonus_amount
    promo.used_count += 1

    db.add(PromoCodeUsage(promo_code_id=promo.id, user_id=user.id))
    db.add(
        Transaction(
            user_id=user.id,
            wallet_id=wallet.id,
            amount=promo.bonus_amount,
            tx_type="bonus",
            status="completed",
            provider="promo",
            description=f"Promo-kod bonusi: {promo.code}",
        )
    )
    await db.commit()
    await db.refresh(wallet)
    return promo.bonus_amount, wallet.bonus_balance
