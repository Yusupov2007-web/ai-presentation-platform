from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.templates.models import Template
from src.modules.templates.presets import DEFAULT_TEMPLATES


async def ensure_default_templates(db: AsyncSession) -> list[Template]:
    """Seed default design templates idempotently if missing."""
    existing_codes = set((await db.execute(select(Template.code))).scalars().all())
    added = False
    for preset in DEFAULT_TEMPLATES:
        if preset["code"] not in existing_codes:
            db.add(Template(**preset))
            added = True
    if added:
        await db.commit()

    stmt = select(Template).where(Template.is_active.is_(True)).order_by(Template.created_at)
    return list((await db.execute(stmt)).scalars().all())
