import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text, Uuid
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.database import Base

if TYPE_CHECKING:
    from src.modules.templates.models import Template


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


JSONVariant = JSON().with_variant(JSONB(), "postgresql")


class Presentation(Base):
    """User presentation project and generation configuration."""

    __tablename__ = "presentations"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    template_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("templates.id", ondelete="SET NULL"),
        nullable=True,
    )
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    topic: Mapped[str] = mapped_column(String(512), nullable=False)
    presentation_type: Mapped[str] = mapped_column(String(64), default="business", nullable=False)
    language: Mapped[str] = mapped_column(String(10), default="uz", nullable=False)
    slide_count: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    slide_aspect_ratio: Mapped[str] = mapped_column(String(16), default="16:9", nullable=False)
    audience_type: Mapped[str] = mapped_column(String(64), default="general", nullable=False)
    text_complexity: Mapped[str] = mapped_column(String(32), default="medium", nullable=False)
    include_images: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    include_charts: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    include_references: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="draft", nullable=False)
    pptx_file_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    pdf_file_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    outline_data: Mapped[dict[str, Any] | None] = mapped_column(JSONVariant, nullable=True)
    ai_provider_used: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
        onupdate=utcnow,
        nullable=False,
    )

    template: Mapped["Template | None"] = relationship("Template")
    slides: Mapped[list["Slide"]] = relationship(
        "Slide",
        back_populates="presentation",
        order_by="Slide.slide_number",
        cascade="all, delete-orphan",
    )


class Slide(Base):
    """Individual slide inside a presentation."""

    __tablename__ = "slides"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    presentation_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("presentations.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    slide_number: Mapped[int] = mapped_column(Integer, nullable=False)
    layout_type: Mapped[str] = mapped_column(String(32), default="content", nullable=False)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    bullet_points: Mapped[list[str]] = mapped_column(JSONVariant, default=list, nullable=False)
    speaker_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    image_prompt: Mapped[str | None] = mapped_column(String(512), nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    chart_data: Mapped[dict[str, Any] | None] = mapped_column(JSONVariant, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
        onupdate=utcnow,
        nullable=False,
    )

    presentation: Mapped["Presentation"] = relationship("Presentation", back_populates="slides")


class GenerationTask(Base):
    """Tracks asynchronous AI and file rendering progress."""

    __tablename__ = "generation_tasks"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    target_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), index=True, nullable=False)
    task_type: Mapped[str] = mapped_column(String(32), default="presentation", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="queued", nullable=False)
    progress_percent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    current_step: Mapped[str] = mapped_column(String(128), default="Navbatda", nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
        nullable=False,
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
