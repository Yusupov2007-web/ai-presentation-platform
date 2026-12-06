import uuid
from typing import Any
from pydantic import BaseModel, ConfigDict


class TemplateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    code: str
    name_uz: str
    name_ru: str
    name_en: str
    category: str
    description_uz: str
    color_palette: dict[str, Any]
    font_family: dict[str, Any]
    preview_image_url: str | None
    is_active: bool
    is_premium: bool
