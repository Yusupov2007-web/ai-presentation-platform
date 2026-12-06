from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from src.modules.ai_engine.factory import get_ai_provider
from src.modules.auth.dependencies import get_current_user
from src.modules.users.models import User

router = APIRouter(prefix="/academic", tags=["Academic"])


class AcademicTopicRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=512)
    work_type: str = Field(default="diplom ishi", max_length=64)
    language: str = Field(default="uz", pattern="^(uz|ru|en)$")
    duration_minutes: int = Field(default=5, ge=2, le=20)


class DefenseSpeechResponse(BaseModel):
    topic: str
    speech_text: str
    provider_used: str


class DefenseQAResponse(BaseModel):
    topic: str
    questions_and_answers: list[dict[str, str]]
    provider_used: str


class LiteratureResponse(BaseModel):
    topic: str
    references: list[str]
    provider_used: str


@router.post("/defense-speech", response_model=DefenseSpeechResponse)
async def generate_defense_speech(
    payload: AcademicTopicRequest,
    current_user: User = Depends(get_current_user),
) -> DefenseSpeechResponse:
    """Generate a structured defense speech for coursework or diploma thesis."""
    provider = get_ai_provider()
    if provider.provider_name == "gemini":
        prompt_text = (
            f"Mavzu: {payload.topic}. Ish turi: {payload.work_type}. "
            f"Davomiyligi: {payload.duration_minutes} daqiqa. "
            f"Komissiya oldida o'qish uchun ilmiy himoya nutqi matnini tuzing."
        )
        speech = await provider.rewrite_text(prompt_text, mode="defense_speech", language=payload.language)
    else:
        speech = (
            f"Assalomu alaykum, hurmatli davlat attestatsiya komissiyasi raisi va a'zolari!\n\n"
            f"E'tiboringizga '{payload.topic}' mavzusidagi {payload.work_type} bo'yicha hisobotimni havola etaman.\n\n"
            f"Tadqiqotning maqsadi — ushbu yo'nalishdagi dolzarb muammolarni tahlil qilish va amaliy takliflar ishlab chiqishdan iborat. "
            f"Ish davomida tizimli tahlil, taqqoslash va modellashtirish metodlaridan foydalanildi.\n\n"
            f"Olingan asosiy natijalar shuni ko'rsatadiki, taklif etilgan yondashuv samaradorlikni sezilarli darajada oshiradi. "
            f"E'tiboringiz uchun rahmat! Savollaringizga javob berishga tayyorman."
        )
    return DefenseSpeechResponse(topic=payload.topic, speech_text=speech, provider_used=provider.provider_name)


@router.post("/defense-qa", response_model=DefenseQAResponse)
async def generate_defense_qa(
    payload: AcademicTopicRequest,
    current_user: User = Depends(get_current_user),
) -> DefenseQAResponse:
    """Generate likely committee questions and model answers."""
    provider = get_ai_provider()
    if provider.provider_name == "gemini":
        raw = await provider.rewrite_text(
            f"Mavzu: {payload.topic}. Himoya komissiyasi berishi mumkin bo'lgan 5 ta savol va qisqa javob yozing.",
            mode="defense_qa",
            language=payload.language,
        )
        qa = [{"question": "AI savol-javob", "answer": raw}]
    else:
        qa = [
            {
                "question": f"1. '{payload.topic}' mavzusini tanlashingizga nima sabab bo'ldi?",
                "answer": "Mavzu bugungi kunda amaliy va nazariy jihatdan o'ta dolzarb bo'lib, sohada tizimli yechimlar talab etadi.",
            },
            {
                "question": "2. Tadqiqotda qanday ilmiy metodlardan foydalandingiz?",
                "answer": "Tizimli tahlil, qiyosiy tahlil, statistik kuzatuv va amaliy modellashtirish metodlari qo'llanildi.",
            },
            {
                "question": "3. Ishingizning asosiy ilmiy yangiligi nimada?",
                "answer": "Mavjud yondashuvlar takomillashtirilib, amaliyotga tatbiq etish uchun optimallashtirilgan mexanizm ishlab chiqildi.",
            },
        ]
    return DefenseQAResponse(topic=payload.topic, questions_and_answers=qa, provider_used=provider.provider_name)


@router.post("/literature-list", response_model=LiteratureResponse)
async def generate_literature_list(
    payload: AcademicTopicRequest,
    current_user: User = Depends(get_current_user),
) -> LiteratureResponse:
    """Generate formatted academic references list."""
    provider = get_ai_provider()
    if provider.provider_name == "gemini":
        raw = await provider.rewrite_text(
            f"Mavzu: {payload.topic}. GOST/APA uslubida 7 ta ilmiy adabiyotlar ro'yxatini tuzing.",
            mode="literature_list",
            language=payload.language,
        )
        refs = [line.strip() for line in raw.splitlines() if line.strip()]
    else:
        refs = [
            f"1. O'zbekiston Respublikasi Prezidentining '{payload.topic}' yo'nalishini rivojlantirishga oid farmon va qarorlari.",
            f"2. Karimov A.A., Rasulov B.B. '{payload.topic}': nazariya va amaliyot. — Toshkent: Fan, 2024.",
            "3. Smith J., Johnson M. Modern Approaches and Digital Transformation. — Academic Press, 2025.",
            "4. O'zbekiston Milliy kutubxonasi elektron ilmiy maqolalar arxivi — natlib.uz",
            "5. O'zbekiston Respublikasi Ochiq ma'lumotlar portali — data.egov.uz",
        ]
    return LiteratureResponse(topic=payload.topic, references=refs, provider_used=provider.provider_name)
