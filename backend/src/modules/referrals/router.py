from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.modules.auth.dependencies import get_current_user
from src.modules.users.models import User

router = APIRouter(prefix="/referrals", tags=["Referrals"])


class ReferralStatsResponse(BaseModel):
    referral_code: str
    referred_users_count: int
    bonus_per_referral_uzs: int = 5000


@router.get("/stats", response_model=ReferralStatsResponse)
async def get_referral_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ReferralStatsResponse:
    """Return user's referral code and invited users count."""
    stmt = select(func.count(User.id)).where(User.referred_by_id == current_user.id)
    count = (await db.execute(stmt)).scalar_one()
    return ReferralStatsResponse(
        referral_code=f"ref_{current_user.telegram_id}",
        referred_users_count=int(count),
    )
