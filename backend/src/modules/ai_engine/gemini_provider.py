import json
import httpx

from src.core.config import get_settings
from src.modules.ai_engine.base import (
    BaseAIProvider,
    GeneratedPresentationSchema,
    GeneratedSlideSchema,
    PresentationGenerationParams,
)

LANGUAGE_LABELS = {
    "uz": "O'zbek tili (lotin yozuvida)",
    "ru": "Rus tili",
    "en": "Ingliz tili",
}


class GeminiAIProvider(BaseAIProvider):
    """Google Gemini API provider using structured JSON output."""

    provider_name = "gemini"

    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        settings = get_settings()
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.model = model or settings.GEMINI_MODEL
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models"

    async def _call_gemini(self, prompt: str, json_mode: bool = True) -> str:
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY sozlanmagan.")

        generation_config: dict = {"temperature": 0.6}
        if json_mode:
            generation_config["responseMimeType"] = "application/json"

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": generation_config,
        }
        headers = {"Content-Type": "application/json"}
        is_vertex_express = self.api_key.startswith("AQ.")
        if not is_vertex_express:
            headers["x-goog-api-key"] = self.api_key

        candidate_models = list(
            dict.fromkeys([self.model, "gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"])
        )

        last_error: Exception | None = None
        async with httpx.AsyncClient(timeout=60.0) as client:
            for model_name in candidate_models:
                if is_vertex_express:
                    url = f"https://aiplatform.googleapis.com/v1/publishers/google/models/{model_name}:generateContent?key={self.api_key}"
                else:
                    url = f"{self.base_url}/{model_name}:generateContent"
                try:
                    response = await client.post(url, json=payload, headers=headers)
                    if response.status_code == 404:
                        continue
                    response.raise_for_status()
                    data = response.json()
                    break
                except httpx.HTTPStatusError as exc:
                    last_error = RuntimeError(
                        f"Gemini API xatosi ({exc.response.status_code}): {exc.response.text[:200]}"
                    )
                    if exc.response.status_code == 404:
                        continue
                    raise last_error from exc
            else:
                raise last_error or RuntimeError(
                    "Mos Gemini modeli topilmadi (404). Google AI Studio'dan 'AIza...' kalitini tekshiring."
                )

        candidates = data.get("candidates", [])
        if not candidates:
            raise RuntimeError("Gemini javob qaytarmadi.")
        parts = candidates[0].get("content", {}).get("parts", [])
        if not parts or "text" not in parts[0]:
            raise RuntimeError("Gemini javob matni bo'sh.")
        return parts[0]["text"]

    async def generate_presentation(
        self,
        params: PresentationGenerationParams,
    ) -> GeneratedPresentationSchema:
        lang_name = LANGUAGE_LABELS.get(params.language, "O'zbek tili (lotin yozuvida)")
        prompt = f"""
Siz professional taqdimot muallifisiz. Quyidagi talablar asosida aynan {params.slide_count} ta slayddan iborat taqdimot kontentini JSON formatida yarating.

Mavzu: {params.topic}
Ish turi: {params.presentation_type}
Til: {lang_name}
Auditoriya: {params.audience_type}
Matn murakkabligi: {params.text_complexity}
Rasmlar uchun prompt kerakmi: {params.include_images}
Grafik ma'lumot kerakmi: {params.include_charts}
Manbalar slaydi kerakmi: {params.include_references}

Qat'iy JSON sxemasi:
{{
  "title": "Taqdimot sarlavhasi",
  "outline": ["1-bo'lim", "2-bo'lim", "..."],
  "slides": [
    {{
      "slide_number": 1,
      "layout_type": "title | outline | content | two_column | metrics | quote | conclusion | references",
      "title": "Slayd sarlavhasi",
      "content": "Qisqa asosiy izoh matni (1-2 gap)",
      "bullet_points": ["1-punkt", "2-punkt", "3-punkt"],
      "speaker_notes": "Ma'ruzachi uchun nutq matni",
      "image_prompt": "Ingliz tilida rasm tavsifi yoki null",
      "chart_data": null
    }}
  ]
}}

1-slayd albatta 'title', oxirgi slaydlar esa 'conclusion' va (agar kerak bo'lsa) 'references' bo'lsin.
"""
        raw_json = await self._call_gemini(prompt, json_mode=True)
        parsed = json.loads(raw_json)
        slides = [GeneratedSlideSchema(**s) for s in parsed.get("slides", [])]
        return GeneratedPresentationSchema(
            title=parsed.get("title", params.topic),
            outline=parsed.get("outline", []),
            slides=slides[: params.slide_count],
            provider_name=self.provider_name,
        )

    async def rewrite_text(self, text: str, mode: str, language: str = "uz") -> str:
        lang_name = LANGUAGE_LABELS.get(language, "O'zbek tili (lotin yozuvida)")
        prompt = (
            f"Til: {lang_name}. Amal turi: {mode}.\n"
            f"Quyidagi matnni '{mode}' talabiga ko'ra qayta ishlang va faqat natija matnini qaytaring:\n\n{text}"
        )
        return (await self._call_gemini(prompt, json_mode=False)).strip()
