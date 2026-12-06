from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message

from src.config import get_bot_settings
from src.keyboards.main_kb import get_main_inline_keyboard

router = Router(name="start_router")


def extract_referral_code(text: str | None) -> str | None:
    """Extract referral ID from '/start ref_12345' deep link."""
    if not text:
        return None
    parts = text.strip().split(maxsplit=1)
    if len(parts) == 2 and parts[1].startswith("ref_"):
        return parts[1][4:]
    return None


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    settings = get_bot_settings()
    ref_code = extract_referral_code(message.text)
    user_name = message.from_user.first_name if message.from_user else "Foydalanuvchi"

    greeting = (
        f"Assalomu alaykum, <b>{user_name}</b>! 👋\n\n"
        "<b>AI Taqdimot Platformasi</b>ga xush kelibsiz.\n"
        "Bu yerda sun'iy intellekt yordamida:\n"
        "• 5–50 slaydli PowerPoint (.pptx) taqdimotlar\n"
        "• Kurs ishi, diplom ishi va akademik slaydlar\n"
        "• Tayyor dizayn shablonlari va tahrirlash\n\n"
        "Boshlash uchun quyidagi tugma orqali Mini Appni oching:"
    )
    if ref_code:
        greeting += f"\n\n🎁 Referal taklif kodi qabul qilindi: <code>{ref_code}</code>"

    await message.answer(
        greeting,
        reply_markup=get_main_inline_keyboard(settings.TELEGRAM_WEBAPP_URL),
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    settings = get_bot_settings()
    await message.answer(
        "<b>Yordam:</b>\n"
        "1. Mini Appni oching va mavzu kiriting.\n"
        "2. Slaydlar soni va dizayn shablonini tanlang.\n"
        "3. Tayyor .pptx faylni yuklab oling yoki Dizayn Studioda tahrirlang.",
        reply_markup=get_main_inline_keyboard(settings.TELEGRAM_WEBAPP_URL),
    )


@router.callback_query(F.data == "menu:help")
async def cb_help(callback: CallbackQuery) -> None:
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "Savollar va qo‘llab-quvvatlash uchun Mini Appdagi <b>Yordam</b> bo‘limiga kiring."
        )


@router.callback_query(F.data == "menu:balance")
async def cb_balance(callback: CallbackQuery) -> None:
    await callback.answer()
    settings = get_bot_settings()
    if callback.message:
        await callback.message.answer(
            "Balansingiz va tranzaksiyalar tarixini Mini Appdagi <b>Balans</b> bo‘limida ko‘rishingiz mumkin.",
            reply_markup=get_main_inline_keyboard(settings.TELEGRAM_WEBAPP_URL),
        )
