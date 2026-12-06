import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.modules.templates.models import Template
from src.modules.templates.schemas import TemplateResponse
from src.modules.templates.service import ensure_default_templates

router = APIRouter(prefix="/templates", tags=["Templates"])


@router.get("", response_model=list[TemplateResponse])
async def list_templates(
    category: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> list[Template]:
    """Return all active presentation design templates."""
    templates = await ensure_default_templates(db)
    if category:
        return [t for t in templates if t.category == category]
    return templates


@router.get("/{template_id}", response_model=TemplateResponse)
async def get_template(
    template_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> Template:
    """Return a single design template by ID."""
    await ensure_default_templates(db)
    result = await db.execute(select(Template).where(Template.id == template_id))
    template = result.scalar_one_or_none()
    if template is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dizayn shabloni topilmadi.",
        )
    return template
