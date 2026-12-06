from src.core.config import get_settings
from src.modules.ai_engine.base import BaseAIProvider
from src.modules.ai_engine.fallback_provider import StructuredFallbackProvider
from src.modules.ai_engine.gemini_provider import GeminiAIProvider


def get_ai_provider(preferred: str | None = None) -> BaseAIProvider:
    """Return configured AI provider, falling back to structured generator if no API key."""
    settings = get_settings()
    provider_key = preferred or settings.AI_DEFAULT_PROVIDER

    if provider_key == "gemini" and settings.GEMINI_API_KEY:
        return GeminiAIProvider()

    return StructuredFallbackProvider()
