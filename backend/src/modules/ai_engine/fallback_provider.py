from src.modules.ai_engine.base import (
    BaseAIProvider,
    GeneratedPresentationSchema,
    GeneratedSlideSchema,
    PresentationGenerationParams,
)


class StructuredFallbackProvider(BaseAIProvider):
    """
    Deterministic structured generator used when external AI API keys
    are not configured or unavailable during offline testing.
    """

    provider_name = "fallback_structured"

    async def generate_presentation(
        self,
        params: PresentationGenerationParams,
    ) -> GeneratedPresentationSchema:
        total = params.slide_count
        slides: list[GeneratedSlideSchema] = []
        outline: list[str] = []

        # Slide 1: Title
        slides.append(
            GeneratedSlideSchema(
                slide_number=1,
                layout_type="title",
                title=params.topic,
                content=f"{params.presentation_type.capitalize()} | Auditoriya: {params.audience_type}",
                bullet_points=[],
                speaker_notes=f"Assalomu alaykum! Bugungi taqdimotimiz mavzusi: {params.topic}.",
            )
        )

        # Slide 2: Outline
        section_count = max(1, total - (4 if params.include_references else 3))
        outline = [f"{i}-bo'lim: {params.topic} — asosiy jihat {i}" for i in range(1, section_count + 1)]
        slides.append(
            GeneratedSlideSchema(
                slide_number=2,
                layout_type="outline",
                title="Taqdimot rejasi (Mundarija)",
                content="Ushbu taqdimotda ko'rib chiqiladigan asosiy yo'nalishlar:",
                bullet_points=outline[:6],
                speaker_notes="Taqdimotning asosiy bo'limlari bilan tanishamiz.",
            )
        )

        # Middle content slides
        next_num = 3
        end_content_num = total - (2 if params.include_references else 1)
        for idx in range(next_num, end_content_num + 1):
            sec_idx = idx - 2
            layout = "two_column" if idx % 3 == 0 else "content"
            chart_data = None
            if params.include_charts and idx == 4:
                layout = "metrics"
                chart_data = {
                    "labels": ["2023", "2024", "2025", "2026"],
                    "values": [42, 58, 76, 91],
                    "unit": "%",
                }
            slides.append(
                GeneratedSlideSchema(
                    slide_number=idx,
                    layout_type=layout,
                    title=f"{sec_idx}. {params.topic}: tahlil va yondashuv",
                    content=f"{params.topic} bo'yicha {sec_idx}-yo'nalishning asosiy tahliliy ko'rsatkichlari.",
                    bullet_points=[
                        f"Asosiy nazariy va amaliy asos ({sec_idx}.1)",
                        f"Samaradorlik mezonlari va dolzarb ko'rsatkichlar ({sec_idx}.2)",
                        f"Amaliy tatbiq etish mexanizmlari ({sec_idx}.3)",
                    ],
                    speaker_notes=f"Ushbu slaydda {sec_idx}-bo'limning asosiy natijalari yoritilgan.",
                    image_prompt=f"Professional illustration about {params.topic}, modern clean style"
                    if params.include_images
                    else None,
                    chart_data=chart_data,
                )
            )

        # Conclusion slide
        conclusion_num = total - 1 if params.include_references else total
        slides.append(
            GeneratedSlideSchema(
                slide_number=conclusion_num,
                layout_type="conclusion",
                title="Xulosa va takliflar",
                content=f"'{params.topic}' mavzusi bo'yicha yakuniy xulosalar:",
                bullet_points=[
                    "Belgilangan maqsad va vazifalar to'liq tahlil qilindi.",
                    "Tizimli yondashuv samaradorlikni oshirishga xizmat qiladi.",
                    "Kelgusida amaliy joriy etish bo'yicha tavsiyalar ishlab chiqildi.",
                ],
                speaker_notes="E'tiboringiz uchun rahmat! Savollarga javob berishga tayyorman.",
            )
        )

        if params.include_references and len(slides) < total:
            slides.append(
                GeneratedSlideSchema(
                    slide_number=total,
                    layout_type="references",
                    title="Foydalanilgan adabiyotlar va manbalar",
                    content="Mavzu yuzasidan asosiy ilmiy va amaliy manbalar ro'yxati:",
                    bullet_points=[
                        f"1. O'zbekiston Respublikasi rasmiy ochiq ma'lumotlar portali — data.egov.uz",
                        f"2. '{params.topic}' bo'yicha zamonaviy ilmiy-amaliy tadqiqotlar to'plami (2024–2026).",
                        "3. Xalqaro tahliliy hisobotlar va metodik qo'llanmalar.",
                    ],
                    speaker_notes="Taqdimotda foydalanilgan asosiy manbalar.",
                )
            )

        return GeneratedPresentationSchema(
            title=params.topic,
            outline=outline,
            slides=slides[:total],
            provider_name=self.provider_name,
        )

    async def rewrite_text(self, text: str, mode: str, language: str = "uz") -> str:
        return f"[{mode} | {language}] {text.strip()}"
