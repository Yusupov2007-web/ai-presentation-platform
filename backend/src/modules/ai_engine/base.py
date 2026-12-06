from abc import ABC, abstractmethod
from typing import Any
from pydantic import BaseModel, Field


class PresentationGenerationParams(BaseModel):
    topic: str
    presentation_type: str = "business"
    language: str = "uz"
    slide_count: int = Field(default=10, ge=5, le=50)
    audience_type: str = "general"
    text_complexity: str = "medium"
    include_images: bool = True
    include_charts: bool = False
    include_references: bool = True


class GeneratedSlideSchema(BaseModel):
    slide_number: int
    layout_type: str = "content"  # title | outline | content | two_column | metrics | quote | conclusion | references
    title: str
    content: str = ""
    bullet_points: list[str] = Field(default_factory=list)
    speaker_notes: str = ""
    image_prompt: str | None = None
    chart_data: dict[str, Any] | None = None


class GeneratedPresentationSchema(BaseModel):
    title: str
    outline: list[str] = Field(default_factory=list)
    slides: list[GeneratedSlideSchema]
    provider_name: str = "gemini"


class BaseAIProvider(ABC):
    """Abstract interface for interchangeable AI providers."""

    provider_name: str = "base"

    @abstractmethod
    async def generate_presentation(
        self,
        params: PresentationGenerationParams,
    ) -> GeneratedPresentationSchema:
        """Generate structured presentation outline and slides."""
        raise NotImplementedError

    @abstractmethod
    async def rewrite_text(
        self,
        text: str,
        mode: str,
        language: str = "uz",
    ) -> str:
        """Rewrite or transform text (shorten, expand, academic, grammar)."""
        raise NotImplementedError
