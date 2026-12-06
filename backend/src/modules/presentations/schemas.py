import uuid
from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict, Field


class PresentationGenerateRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=512)
    presentation_type: str = Field(
        default="business",
        pattern="^(coursework|diploma|independent|scientific|business|marketing|lesson|other)$",
    )
    language: str = Field(default="uz", pattern="^(uz|ru|en)$")
    slide_count: int = Field(default=10, ge=5, le=50)
    template_id: uuid.UUID | None = None
    template_code: str | None = None
    slide_aspect_ratio: str = Field(default="16:9", pattern="^(16:9|4:3)$")
    audience_type: str = Field(default="general", max_length=64)
    text_complexity: str = Field(default="medium", pattern="^(simple|medium|academic)$")
    include_images: bool = True
    include_charts: bool = False
    include_references: bool = True


class PresentationUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=256)
    template_id: uuid.UUID | None = None
    slide_aspect_ratio: str | None = Field(default=None, pattern="^(16:9|4:3)$")


class SlideResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    presentation_id: uuid.UUID
    slide_number: int
    layout_type: str
    title: str
    content: str
    bullet_points: list[str]
    speaker_notes: str
    image_prompt: str | None = None
    image_url: str | None = None
    chart_data: dict[str, Any] | None = None


class SlideCreateRequest(BaseModel):
    slide_number: int | None = Field(default=None, ge=1)
    layout_type: str = Field(default="content", max_length=32)
    title: str = Field(..., min_length=1, max_length=256)
    content: str = ""
    bullet_points: list[str] = Field(default_factory=list)
    speaker_notes: str = ""


class SlideUpdateRequest(BaseModel):
    slide_number: int | None = Field(default=None, ge=1)
    layout_type: str | None = Field(default=None, max_length=32)
    title: str | None = Field(default=None, min_length=1, max_length=256)
    content: str | None = None
    bullet_points: list[str] | None = None
    speaker_notes: str | None = None


class PresentationSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    topic: str
    presentation_type: str
    language: str
    slide_count: int
    slide_aspect_ratio: str
    status: str
    pptx_file_path: str | None = None
    ai_provider_used: str | None = None
    created_at: datetime
    updated_at: datetime


class PresentationDetailResponse(PresentationSummaryResponse):
    template_id: uuid.UUID | None = None
    audience_type: str
    text_complexity: str
    include_images: bool
    include_charts: bool
    include_references: bool
    outline_data: dict[str, Any] | None = None
    slides: list[SlideResponse] = Field(default_factory=list)


class GenerationTaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    target_id: uuid.UUID
    task_type: str
    status: str
    progress_percent: int
    current_step: str
    error_message: str | None = None
    created_at: datetime
    completed_at: datetime | None = None


class GeneratePresentationResponse(BaseModel):
    presentation: PresentationDetailResponse
    task: GenerationTaskResponse
