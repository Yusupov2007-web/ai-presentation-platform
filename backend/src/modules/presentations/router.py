import asyncio
import json
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.core.database import get_db
from src.modules.auth.dependencies import get_current_user
from src.modules.presentations.models import GenerationTask, Presentation, Slide
from src.modules.presentations.schemas import (
    GeneratePresentationResponse,
    GenerationTaskResponse,
    PresentationDetailResponse,
    PresentationGenerateRequest,
    PresentationSummaryResponse,
    PresentationUpdateRequest,
    SlideCreateRequest,
    SlideResponse,
    SlideUpdateRequest,
)
from src.modules.presentations.service import (
    create_and_generate_presentation,
    rebuild_presentation_pptx,
)
from src.modules.storage.local import LocalStorageService
from src.modules.users.models import User

router = APIRouter(tags=["Presentations"])


async def _get_owned_presentation(
    presentation_id: uuid.UUID,
    user: User,
    db: AsyncSession,
    with_slides: bool = True,
) -> Presentation:
    stmt = select(Presentation).where(
        Presentation.id == presentation_id,
        Presentation.user_id == user.id,
    )
    if with_slides:
        stmt = stmt.options(selectinload(Presentation.slides))
    presentation = (await db.execute(stmt)).scalar_one_or_none()
    if presentation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Taqdimot topilmadi.",
        )
    return presentation


@router.post("/presentations/generate", response_model=GeneratePresentationResponse)
async def generate_presentation(
    payload: PresentationGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GeneratePresentationResponse:
    """Generate a new AI presentation and render its PPTX file."""
    presentation, task = await create_and_generate_presentation(current_user, payload, db)
    return GeneratePresentationResponse(presentation=presentation, task=task)


@router.get("/presentations", response_model=list[PresentationSummaryResponse])
async def list_my_presentations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[Presentation]:
    """List all presentations belonging to the current user."""
    stmt = (
        select(Presentation)
        .where(Presentation.user_id == current_user.id)
        .order_by(Presentation.created_at.desc())
    )
    return list((await db.execute(stmt)).scalars().all())


@router.get("/presentations/{presentation_id}", response_model=PresentationDetailResponse)
async def get_presentation_detail(
    presentation_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Presentation:
    """Get presentation details including all slides."""
    return await _get_owned_presentation(presentation_id, current_user, db, with_slides=True)


@router.patch("/presentations/{presentation_id}", response_model=PresentationDetailResponse)
async def update_presentation(
    presentation_id: uuid.UUID,
    payload: PresentationUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Presentation:
    """Update presentation title, template, or aspect ratio."""
    presentation = await _get_owned_presentation(presentation_id, current_user, db, with_slides=True)
    if payload.title is not None:
        presentation.title = payload.title
    if payload.template_id is not None:
        presentation.template_id = payload.template_id
    if payload.slide_aspect_ratio is not None:
        presentation.slide_aspect_ratio = payload.slide_aspect_ratio

    await db.commit()
    return await rebuild_presentation_pptx(presentation, db)


@router.delete("/presentations/{presentation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_presentation(
    presentation_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a presentation and its slides."""
    presentation = await _get_owned_presentation(presentation_id, current_user, db, with_slides=False)
    await db.delete(presentation)
    await db.commit()


@router.post("/presentations/{presentation_id}/slides", response_model=SlideResponse)
async def add_slide(
    presentation_id: uuid.UUID,
    payload: SlideCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Slide:
    """Add a new slide to an existing presentation."""
    presentation = await _get_owned_presentation(presentation_id, current_user, db, with_slides=True)
    next_number = payload.slide_number or (len(presentation.slides) + 1)

    slide = Slide(
        presentation_id=presentation.id,
        slide_number=next_number,
        layout_type=payload.layout_type,
        title=payload.title,
        content=payload.content,
        bullet_points=payload.bullet_points,
        speaker_notes=payload.speaker_notes,
    )
    db.add(slide)
    await db.commit()
    await db.refresh(slide)
    return slide


@router.patch("/presentations/{presentation_id}/slides/{slide_id}", response_model=SlideResponse)
async def update_slide(
    presentation_id: uuid.UUID,
    slide_id: uuid.UUID,
    payload: SlideUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Slide:
    """Edit a slide's content, bullets, layout, or order."""
    presentation = await _get_owned_presentation(presentation_id, current_user, db, with_slides=True)
    slide = next((s for s in presentation.slides if s.id == slide_id), None)
    if slide is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Slayd topilmadi.")

    if payload.slide_number is not None:
        slide.slide_number = payload.slide_number
    if payload.layout_type is not None:
        slide.layout_type = payload.layout_type
    if payload.title is not None:
        slide.title = payload.title
    if payload.content is not None:
        slide.content = payload.content
    if payload.bullet_points is not None:
        slide.bullet_points = payload.bullet_points
    if payload.speaker_notes is not None:
        slide.speaker_notes = payload.speaker_notes

    await db.commit()
    await db.refresh(slide)
    return slide


@router.delete("/presentations/{presentation_id}/slides/{slide_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_slide(
    presentation_id: uuid.UUID,
    slide_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Remove a slide from a presentation."""
    presentation = await _get_owned_presentation(presentation_id, current_user, db, with_slides=True)
    slide = next((s for s in presentation.slides if s.id == slide_id), None)
    if slide is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Slayd topilmadi.")

    await db.delete(slide)
    await db.commit()


@router.post("/presentations/{presentation_id}/export/pptx", response_model=PresentationSummaryResponse)
async def export_presentation_pptx(
    presentation_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Presentation:
    """Re-render and export the latest presentation slides to PPTX."""
    presentation = await _get_owned_presentation(presentation_id, current_user, db, with_slides=True)
    return await rebuild_presentation_pptx(presentation, db)


@router.get("/presentations/{presentation_id}/download/pptx")
async def download_presentation_pptx(
    presentation_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> FileResponse:
    """Download the generated PPTX file."""
    presentation = await _get_owned_presentation(presentation_id, current_user, db, with_slides=False)
    if not presentation.pptx_file_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PPTX fayl hali yaratilmagan.",
        )
    storage = LocalStorageService()
    if not storage.exists(presentation.pptx_file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Fayl xotiradan topilmadi.",
        )
    file_path = storage.get_absolute_path(presentation.pptx_file_path)
    return FileResponse(
        path=file_path,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        filename=f"{presentation.id}.pptx",
    )


@router.get("/tasks/{task_id}", response_model=GenerationTaskResponse)
async def get_task_status(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GenerationTask:
    """Fetch generation task progress for the current user."""
    stmt = select(GenerationTask).where(
        GenerationTask.id == task_id,
        GenerationTask.user_id == current_user.id,
    )
    task = (await db.execute(stmt)).scalar_one_or_none()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vazifa topilmadi.")
    return task


@router.get("/tasks/{task_id}/stream")
async def stream_task_progress(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> StreamingResponse:
    """Stream task progress updates via Server-Sent Events (SSE)."""
    stmt = select(GenerationTask).where(
        GenerationTask.id == task_id,
        GenerationTask.user_id == current_user.id,
    )
    task = (await db.execute(stmt)).scalar_one_or_none()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vazifa topilmadi.")

    async def event_generator():
        for _ in range(30):
            await db.refresh(task)
            payload = {
                "id": str(task.id),
                "status": task.status,
                "progress_percent": task.progress_percent,
                "current_step": task.current_step,
                "error_message": task.error_message,
            }
            yield f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"
            if task.status in {"completed", "failed"}:
                break
            await asyncio.sleep(1.0)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
