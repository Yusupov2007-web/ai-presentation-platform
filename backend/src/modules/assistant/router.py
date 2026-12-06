from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from src.modules.ai_engine.factory import get_ai_provider
from src.modules.auth.dependencies import get_current_user
from src.modules.users.models import User

router = APIRouter(prefix="/assistant", tags=["AI Assistant"])


class RewriteRequest(BaseModel):
    text: str = Field(..., min_length=3, max_length=8000)
    mode: str = Field(
        default="academic",
        pattern="^(shorten|expand|academic|grammar|intro|conclusion)$",
    )
    language: str = Field(default="uz", pattern="^(uz|ru|en)$")


class RewriteResponse(BaseModel):
    mode: str
    result_text: str
    provider_used: str


@router.post("/rewrite", response_model=RewriteResponse)
async def rewrite_text_endpoint(
    payload: RewriteRequest,
    current_user: User = Depends(get_current_user),
) -> RewriteResponse:
    """Transform, summarize, expand, or grammar-check text via AI."""
    provider = get_ai_provider()
    result = await provider.rewrite_text(payload.text, mode=payload.mode, language=payload.language)
    return RewriteResponse(
        mode=payload.mode,
        result_text=result,
        provider_used=provider.provider_name,
    )
