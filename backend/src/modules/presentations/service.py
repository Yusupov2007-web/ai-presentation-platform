import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.modules.ai_engine.base import PresentationGenerationParams
from src.modules.ai_engine.factory import get_ai_provider
from src.modules.presentations.models import GenerationTask, Presentation, Slide
from src.modules.presentations.pptx_builder import build_pptx_bytes
from src.modules.presentations.schemas import PresentationGenerateRequest
from src.modules.storage.local import LocalStorageService
from src.modules.templates.models import Template
from src.modules.templates.service import ensure_default_templates
from src.modules.users.models import User


async def _resolve_template(
    db: AsyncSession,
    template_id: uuid.UUID | None,
    template_code: str | None,
) -> Template:
    templates = await ensure_default_templates(db)
    if template_id is not None:
        for t in templates:
            if t.id == template_id:
                return t
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tanlangan shablon topilmadi.",
        )
    if template_code is not None:
        for t in templates:
            if t.code == template_code:
                return t
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"'{template_code}' shabloni topilmadi.",
        )
    return templates[0]


async def create_and_generate_presentation(
    user: User,
    payload: PresentationGenerateRequest,
    db: AsyncSession,
) -> tuple[Presentation, GenerationTask]:
    """Create presentation, run AI content generation, render PPTX, and track task."""
    template = await _resolve_template(db, payload.template_id, payload.template_code)

    presentation = Presentation(
        user_id=user.id,
        template_id=template.id,
        title=payload.topic,
        topic=payload.topic,
        presentation_type=payload.presentation_type,
        language=payload.language,
        slide_count=payload.slide_count,
        slide_aspect_ratio=payload.slide_aspect_ratio,
        audience_type=payload.audience_type,
        text_complexity=payload.text_complexity,
        include_images=payload.include_images,
        include_charts=payload.include_charts,
        include_references=payload.include_references,
        status="generating",
    )
    db.add(presentation)
    await db.flush()

    task = GenerationTask(
        user_id=user.id,
        target_id=presentation.id,
        task_type="presentation",
        status="processing",
        progress_percent=15,
        current_step="AI kontent tayyorlanmoqda",
    )
    db.add(task)
    await db.commit()

    try:
        provider = get_ai_provider()
        ai_params = PresentationGenerationParams(
            topic=payload.topic,
            presentation_type=payload.presentation_type,
            language=payload.language,
            slide_count=payload.slide_count,
            audience_type=payload.audience_type,
            text_complexity=payload.text_complexity,
            include_images=payload.include_images,
            include_charts=payload.include_charts,
            include_references=payload.include_references,
        )
        generated = await provider.generate_presentation(ai_params)

        presentation.title = generated.title
        presentation.outline_data = {"sections": generated.outline}
        presentation.ai_provider_used = generated.provider_name

        slides_payload: list[dict] = []
        for idx, s in enumerate(generated.slides, start=1):
            slide_model = Slide(
                presentation_id=presentation.id,
                slide_number=idx,
                layout_type=s.layout_type,
                title=s.title,
                content=s.content,
                bullet_points=s.bullet_points,
                speaker_notes=s.speaker_notes,
                image_prompt=s.image_prompt,
                chart_data=s.chart_data,
            )
            db.add(slide_model)
            slides_payload.append(
                {
                    "layout_type": s.layout_type,
                    "title": s.title,
                    "content": s.content,
                    "bullet_points": s.bullet_points,
                    "speaker_notes": s.speaker_notes,
                }
            )

        task.progress_percent = 75
        task.current_step = "PPTX fayl chizilmoqda"

        pptx_bytes = build_pptx_bytes(
            title=presentation.title,
            slides_data=slides_payload,
            palette=template.color_palette,
            fonts=template.font_family,
            aspect_ratio=presentation.slide_aspect_ratio,
        )
        storage = LocalStorageService()
        rel_path = f"presentations/{user.id}/{presentation.id}.pptx"
        storage.save_bytes(rel_path, pptx_bytes)

        presentation.pptx_file_path = rel_path
        presentation.status = "completed"
        presentation.slide_count = len(slides_payload)

        task.status = "completed"
        task.progress_percent = 100
        task.current_step = "Tayyor"
        task.completed_at = datetime.now(timezone.utc)

        await db.commit()
    except Exception as exc:
        presentation.status = "failed"
        task.status = "failed"
        task.error_message = str(exc)
        task.current_step = "Xatolik yuz berdi"
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Taqdimot yaratishda xatolik: {exc}",
        ) from exc

    stmt = (
        select(Presentation)
        .options(selectinload(Presentation.slides))
        .where(Presentation.id == presentation.id)
    )
    loaded = (await db.execute(stmt)).scalar_one()
    await db.refresh(task)
    return loaded, task


async def rebuild_presentation_pptx(
    presentation: Presentation,
    db: AsyncSession,
) -> Presentation:
    """Re-render PPTX binary after slide edits or template changes."""
    templates = await ensure_default_templates(db)
    template = next((t for t in templates if t.id == presentation.template_id), templates[0])

    slides_data = [
        {
            "layout_type": s.layout_type,
            "title": s.title,
            "content": s.content,
            "bullet_points": s.bullet_points,
            "speaker_notes": s.speaker_notes,
        }
        for s in sorted(presentation.slides, key=lambda x: x.slide_number)
    ]

    pptx_bytes = build_pptx_bytes(
        title=presentation.title,
        slides_data=slides_data,
        palette=template.color_palette,
        fonts=template.font_family,
        aspect_ratio=presentation.slide_aspect_ratio,
    )
    storage = LocalStorageService()
    rel_path = f"presentations/{presentation.user_id}/{presentation.id}.pptx"
    storage.save_bytes(rel_path, pptx_bytes)

    presentation.pptx_file_path = rel_path
    presentation.slide_count = len(slides_data)
    await db.commit()
    await db.refresh(presentation)
    return presentation
